"""Comprehensive unit tests for ai-fp-radar datasets, validation, automation, bundling, and CLI."""

from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

from scripts import (
    build_dashboard_data,
    check_deadlines,
    fetch_fx,
    fetch_hf_local,
    fetch_models_catalog,
    fetch_prices,
    fetch_zdr_providers,
    fp_cli,
    validate_data,
)


class RadarTests(unittest.TestCase):
    def _copy_data_dir(self, tmp: str) -> Path:
        dest = Path(tmp) / "data"
        shutil.copytree(Path("data"), dest)
        return dest

    def test_all_datasets_pass_agents_rules(self) -> None:
        errors = validate_data.validate_all(Path("data"))
        self.assertEqual(errors, [], f"Veri doğrulama hataları: {errors}")

    def test_invalid_calendar_date_rejected(self) -> None:
        self.assertFalse(validate_data.is_valid_iso_date("2026-02-30"))
        self.assertFalse(validate_data.is_valid_iso_date("2026-13-01"))
        self.assertTrue(validate_data.is_valid_iso_date("2026-12-20"))

    def test_privacy_matrix_requires_source_disk_cache_and_risk_level(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = self._copy_data_dir(tmp)
            p = data_dir / "privacy_matrix.json"
            payload = json.loads(p.read_text(encoding="utf-8"))
            del payload["services"][0]["source_url"]
            del payload["services"][0]["disk_kv_cache"]
            payload["services"][0]["risk_level"] = "extreme"
            p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            errors = validate_data.validate_all(data_dir)
            joined = "\n".join(errors)
            self.assertIn("source_url", joined)
            self.assertIn("disk_kv_cache", joined)
            self.assertIn("risk_level", joined)

    def test_benchmarks_rejects_negative_cost_and_duplicate_models(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = self._copy_data_dir(tmp)
            p = data_dir / "benchmarks.json"
            payload = json.loads(p.read_text(encoding="utf-8"))
            payload["models"][0]["cost_per_task_usd"] = -1.0
            payload["models"].append(dict(payload["models"][1]))
            p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            errors = validate_data.validate_all(data_dir)
            joined = "\n".join(errors)
            self.assertIn("cost_per_task_usd", joined)
            self.assertIn("tekrarlanan model adı", joined)

    def test_student_deals_rejects_duplicate_ids_across_buckets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = self._copy_data_dir(tmp)
            p = data_dir / "student_deals.json"
            payload = json.loads(p.read_text(encoding="utf-8"))
            payload["expired_or_trap_deals"][0]["id"] = payload["active_deals"][0]["id"]
            p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            errors = validate_data.validate_all(data_dir)
            self.assertTrue(any("tekrarlanan id" in e for e in errors), errors)

    def test_grey_market_check_blocks_shared_accounts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = self._copy_data_dir(tmp)
            p = data_dir / "aggregators.json"
            payload = json.loads(p.read_text(encoding="utf-8"))
            payload["aggregators"].append(
                {
                    "name": "Ucuz Paylaşımlı Hesap Market",
                    "pricing": "$3",
                    "quota_unit": "Bilinmiyor",
                    "source_url": "https://example.com",
                    "checked_at": "2026-12-20",
                }
            )
            p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            errors = validate_data.validate_all(data_dir)
            self.assertTrue(any("yasaklı gri pazar" in e for e in errors), errors)

    def test_fetch_prices_handles_dynamic_negative_and_diffs(self) -> None:
        self.assertIsNone(fetch_prices.per_million("-1"))
        self.assertIsNone(fetch_prices.per_million(None))
        self.assertEqual(fetch_prices.per_million("0.000002"), 2.0)

        payload = {
            "data": [
                {
                    "id": "router/auto",
                    "name": "Auto Router",
                    "context_length": 1000000,
                    "pricing": {"prompt": "-1", "completion": "-1"},
                },
                {
                    "id": "org/paid",
                    "name": "Paid Model",
                    "context_length": 128000,
                    "pricing": {"prompt": "0.000001", "completion": "0.000003"},
                },
                {
                    "id": "org/free:free",
                    "name": "Free Model",
                    "context_length": 64000,
                    "pricing": {"prompt": "0", "completion": "0"},
                },
            ]
        }
        models = fetch_prices.normalize_models(payload)
        self.assertEqual([m["id"] for m in models], ["org/free:free", "org/paid", "router/auto"])
        self.assertTrue(models[0]["is_free"])
        self.assertTrue(models[2]["is_dynamic"])
        self.assertIsNone(models[2]["input_per_1m_usd"])

        prev = {
            "org/paid": {"input_per_1m_usd": 2.0, "output_per_1m_usd": 3.0},
            "org/removed": {"input_per_1m_usd": 0.5, "output_per_1m_usd": 1.0},
        }
        diff = "\n".join(fetch_prices.compute_diff(prev, models))
        self.assertIn("YENI `org/free:free`", diff)
        self.assertIn("YENI `router/auto`: Dinamik/Dinamik", diff)
        self.assertIn("`org/paid`: $2.0/$3.0 -> $1.0/$3.0", diff)
        self.assertIn("KALDIRILDI `org/removed`", diff)

    def test_analyze_deadlines_classifies_buckets(self) -> None:
        sample = {
            "active_deals": [
                {"program": "Expired Deal", "deadline": "2026-12-01"},
                {"program": "Urgent Deal", "deadline": "2026-12-31"},
                {"program": "Future Deal", "deadline": "2027-03-15"},
            ],
            "critical_price_events": [
                {"event": "Price Hike", "date": "2027-01-01"},
            ],
        }
        res = check_deadlines.analyze_deadlines(sample, date(2026, 12, 20), urgent_days=30)
        self.assertEqual(len(res["expired"]), 1)
        self.assertEqual(len(res["urgent"]), 2)
        self.assertEqual(len(res["upcoming"]), 1)

    def test_build_bundle_contains_pareto_breakeven_and_clean_openrouter(self) -> None:
        bundle = build_dashboard_data.build_bundle(Path("data"))
        self.assertIn("datasets", bundle)
        for key in build_dashboard_data.DATASETS:
            self.assertIn(key, bundle["datasets"])

        models = {m["model"]: m for m in bundle["datasets"]["benchmarks"]["models"]}
        self.assertGreater(len(models), 0)
        for m in models.values():
            self.assertIsNotNone(m["fp_score"])
            self.assertGreater(m["fp_score"], 0)
        self.assertTrue(models["GPT-6.2 Sol Max"]["is_pareto_optimal"])
        self.assertFalse(models["Claude Sonnet 5.5 Max"]["is_pareto_optimal"])

        subs = {s["plan"]: s for s in bundle["datasets"]["subscriptions"]["subscriptions"]}
        self.assertAlmostEqual(subs["Claude Pro (Aylık)"]["break_even_fx_with_vat"], 41.67, places=2)

        self.assertGreater(len(bundle["openrouter_models"]), 0)
        for om in bundle["openrouter_models"]:
            if om["input_per_1m_usd"] is not None:
                self.assertGreaterEqual(om["input_per_1m_usd"], 0)
            if om["output_per_1m_usd"] is not None:
                self.assertGreaterEqual(om["output_per_1m_usd"], 0)

    def test_bundle_files_in_sync(self) -> None:
        errors = validate_data.validate_bundle(Path("data"), Path("docs/data"))
        self.assertEqual(errors, [], f"Bundle senkronizasyon hataları: {errors}")

    def test_cli_benchmarks_filters_and_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = fp_cli.main(["benchmarks", "--sort", "fp", "--min-aa", "50", "--limit", "5"])
        self.assertEqual(rc, 0)
        output = buf.getvalue()
        self.assertIn("F/P Skor", output)
        self.assertIn("GPT-6.2 Sol Max", output)
        self.assertIn("★", output)

        jbuf = io.StringIO()
        with redirect_stdout(jbuf):
            rcj = fp_cli.main(["benchmarks", "--min-aa", "55", "--json"])
        self.assertEqual(rcj, 0)
        parsed = json.loads(jbuf.getvalue())
        self.assertTrue(all(r["aa_index"] >= 55 for r in parsed))
        self.assertTrue(all("is_pareto_optimal" in r for r in parsed))

    def test_cli_arbitrage_channels_and_no_vat(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = fp_cli.main(["arbitrage", "--fx", "52.0"])
        self.assertEqual(rc, 0)
        output = buf.getvalue()
        self.assertIn("52.00 TL", output)
        self.assertIn("Başabaş Kur", output)
        self.assertIn("Google One", output)
        self.assertNotIn("Google AI Pro (5 TB / 10 TB)", "\n".join(l for l in output.splitlines() if "App Store" in l))

        jbuf = io.StringIO()
        with redirect_stdout(jbuf):
            rcj = fp_cli.main(["arbitrage", "--fx", "51.42", "--no-vat", "--json"])
        self.assertEqual(rcj, 0)
        parsed = json.loads(jbuf.getvalue())
        self.assertEqual(parsed["vat_rate"], 0.0)
        claude = next(s for s in parsed["subscriptions"] if s["plan"] == "Claude Pro (Aylık)")
        self.assertEqual(claude["web_try"], round(20.0 * 51.42))

    def test_cli_estimate_playbook_openrouter_and_deals(self) -> None:
        ebuf = io.StringIO()
        with redirect_stdout(ebuf):
            rc = fp_cli.main(["estimate", "--requests", "1000", "--cache-hit", "0.7", "--json"])
        self.assertEqual(rc, 0)
        est = json.loads(ebuf.getvalue())
        self.assertGreater(len(est["estimates"]), 0)
        ds_row = next(r for r in est["estimates"] if "DeepSeek" in r["model"])
        self.assertTrue(ds_row["uses_official_cache_price"])
        self.assertLess(ds_row["cached_usd"], ds_row["uncached_usd"])

        pbuf = io.StringIO()
        with redirect_stdout(pbuf):
            rcp = fp_cli.main(["playbook", "--budget", "30", "--profile", "startup", "--strict-privacy"])
        self.assertEqual(rcp, 0)
        self.assertIn("Startup", pbuf.getvalue())
        self.assertIn("Sıkı Gizlilik", pbuf.getvalue())

        obuf = io.StringIO()
        with redirect_stdout(obuf):
            rco = fp_cli.main(["openrouter", "--free", "--limit", "5", "--json"])
        self.assertEqual(rco, 0)
        or_data = json.loads(obuf.getvalue())
        self.assertGreater(len(or_data["models"]), 0)
        self.assertTrue(all(m["is_free"] for m in or_data["models"]))

        dbuf = io.StringIO()
        with redirect_stdout(dbuf):
            rcd = fp_cli.main(["deals", "--tr-only", "--include-traps", "--json"])
        self.assertEqual(rcd, 0)
        deals_data = json.loads(dbuf.getvalue())
        self.assertTrue(all(d["turkey_eligible"] is True for d in deals_data["active_deals"]))
        self.assertGreater(len(deals_data["expired_or_trap_deals"]), 0)

    def test_cli_local_and_privacy_and_deadlines(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = fp_cli.main(["local", "--vram", "16"])
        self.assertEqual(rc, 0)
        self.assertIn("qwen3.5:9b", buf.getvalue())

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = fp_cli.main(["privacy", "--query", "deepseek"])
        self.assertEqual(rc2, 0)
        out2 = buf2.getvalue()
        self.assertIn("DeepSeek", out2)
        self.assertIn("Disk KV Cache", out2)

        buf3 = io.StringIO()
        with redirect_stdout(buf3):
            rc3 = fp_cli.main(["deadlines"])
        self.assertEqual(rc3, 0)
        self.assertIn("2026-12-31", buf3.getvalue())

    def test_fetch_fx_parsers_and_history(self) -> None:
        xml_bytes = b"""<?xml version="1.0" encoding="UTF-8"?>
        <Tarih_Date Tarih="22.12.2026" Date="12/22/2026" Bulten_No="2026/241">
          <Currency CurrencyCode="USD">
            <Unit>1</Unit>
            <ForexBuying>51.3744</ForexBuying>
            <ForexSelling>51.4670</ForexSelling>
            <BanknoteSelling>51.5442</BanknoteSelling>
          </Currency>
          <Currency CurrencyCode="EUR">
            <Unit>1</Unit>
            <ForexBuying>54.9634</ForexBuying>
            <ForexSelling>55.0624</ForexSelling>
            <BanknoteSelling>55.1450</BanknoteSelling>
          </Currency>
        </Tarih_Date>"""
        parsed = fetch_fx.parse_tcmb_xml(xml_bytes)
        self.assertEqual(parsed["date"], "2026-12-22")
        self.assertEqual(parsed["bulletin_no"], "2026/241")
        self.assertAlmostEqual(parsed["usd_try"], 51.467, places=3)
        self.assertAlmostEqual(parsed["eur_try"], 55.0624, places=4)

        ff = fetch_fx.parse_frankfurter_json(
            {"date": "2026-12-22", "rates": {"TRY": 51.4, "EUR": 0.93, "GBP": 0.78}}
        )
        self.assertAlmostEqual(ff["usd_try"], 51.4, places=2)
        self.assertIsNotNone(ff["eur_try"])

        hist = fetch_fx.update_history([{"date": "2026-12-20", "usd_try": 51.1}], parsed)
        self.assertEqual(len(hist), 2)
        self.assertEqual(hist[-1]["date"], "2026-12-22")

    def test_fetch_zdr_providers_join_and_jurisdiction(self) -> None:
        prov_payload = {
            "data": [
                {
                    "name": "Acme EU",
                    "slug": "acme-eu",
                    "headquarters": "DE",
                    "datacenters": ["DE", "FR"],
                    "privacy_policy_url": "https://example.eu/privacy",
                },
                {
                    "name": "Beta CN",
                    "slug": "beta-cn",
                    "headquarters": "CN",
                    "datacenters": ["CN"],
                    "privacy_policy_url": "https://example.cn/privacy",
                },
            ]
        }
        zdr_payload = {
            "data": [
                {
                    "model_id": "org/model-a",
                    "model_name": "Model A",
                    "provider_name": "Acme EU",
                    "tag": "acme-eu/fp8",
                    "context_length": 128000,
                    "quantization": "fp8",
                    "pricing": {"prompt": "0.000001", "completion": "0.000002", "input_cache_read": "0.0000001"},
                    "supported_parameters": ["reasoning", "tools"],
                }
            ]
        }
        providers = fetch_zdr_providers.normalize_providers(prov_payload)
        idx = fetch_zdr_providers.build_provider_index(providers)
        eps = fetch_zdr_providers.normalize_zdr_endpoints(zdr_payload, idx)
        fetch_zdr_providers.compute_provider_zdr_counts(providers, eps)

        self.assertEqual(len(eps), 1)
        self.assertEqual(eps[0]["jurisdiction_group"], "EU/EEA")
        self.assertEqual(eps[0]["input_per_1m_usd"], 1.0)
        self.assertEqual(eps[0]["cache_read_per_1m_usd"], 0.1)
        self.assertTrue(eps[0]["supports_reasoning"])
        self.assertTrue(eps[0]["supports_tools"])
        self.assertEqual(providers[0]["zdr_endpoint_count"], 1)
        self.assertEqual(providers[1]["jurisdiction_group"], "CN")

    def test_fetch_models_catalog_normalizers(self) -> None:
        mdev_payload = {
            "openai": {
                "name": "OpenAI",
                "doc": "https://platform.openai.com/docs",
                "models": {
                    "gpt-test": {
                        "name": "GPT Test",
                        "open_weights": False,
                        "reasoning": True,
                        "tool_call": True,
                        "limit": {"context": 128000, "output": 16000},
                        "cost": {"input": 1.0, "output": 5.0, "cache_read": 0.1},
                    }
                },
            }
        }
        mdev = fetch_models_catalog.normalize_models_dev(mdev_payload)
        self.assertEqual(mdev["total_providers"], 1)
        self.assertEqual(mdev["extracted_models_count"], 1)
        self.assertEqual(mdev["models"][0]["cache_read_per_1m_usd"], 0.1)

        ll_payload = {
            "sample_spec": {},
            "openai/gpt-test": {
                "mode": "chat",
                "litellm_provider": "openai",
                "input_cost_per_token": 0.000002,
                "output_cost_per_token": 0.000008,
                "cache_read_input_token_cost": 0.0000002,
                "input_cost_per_token_batches": 0.000001,
                "deprecation_date": "2027-02-01",
                "successor_model": "openai/gpt-next",
            },
            "openai/text-embedding-test": {
                "mode": "embedding",
                "litellm_provider": "openai",
                "input_cost_per_token": 0.00000002,
                "output_vector_size": 1536,
            },
        }
        ll = fetch_models_catalog.normalize_litellm_pricing(ll_payload)
        self.assertEqual(ll["summary"]["cache_read_count"], 1)
        self.assertEqual(ll["summary"]["batch_pricing_count"], 1)
        self.assertEqual(ll["summary"]["deprecation_count"], 1)
        self.assertEqual(ll["cache_and_batch_models"][0]["cache_discount_pct"], 90.0)
        self.assertEqual(ll["cache_and_batch_models"][0]["batch_discount_pct"], 50.0)
        self.assertEqual(len(ll["multimodal_models"]["embedding"]), 1)

    def test_fetch_hf_local_param_and_vram_estimation(self) -> None:
        self.assertEqual(fetch_hf_local.estimate_params_billions("unsloth/Qwen4-35B-A3B-GGUF"), 35.0)
        self.assertEqual(fetch_hf_local.estimate_params_billions("org/Mixtral-8x7B-Instruct"), 56.0)
        v_fp16 = fetch_hf_local.estimate_vram_gb(8, "q4_k_m", 32768, "fp16")
        v_q8 = fetch_hf_local.estimate_vram_gb(8, "q4_k_m", 32768, "q8_0")
        self.assertLess(v_q8["kv_cache_vram_gb"], v_fp16["kv_cache_vram_gb"])
        self.assertAlmostEqual(v_q8["kv_cache_vram_gb"] * 2, v_fp16["kv_cache_vram_gb"], places=2)

    def test_snapshots_pass_validation(self) -> None:
        errors = validate_data.validate_snapshots(Path("data"))
        self.assertEqual(errors, [], f"Snapshot doğrulama hataları: {errors}")

    def test_check_deadlines_model_deprecations(self) -> None:
        ll = {
            "deprecations": [
                {"model": "old-a", "provider": "openai", "deprecation_date": "2027-01-15", "successor_model": "new-a"},
                {"model": "far-b", "provider": "openai", "deprecation_date": "2028-06-01", "successor_model": None},
            ]
        }
        lines = check_deadlines.analyze_model_deprecations(ll, date(2026, 12, 23), window_days=90)
        self.assertEqual(len(lines), 1)
        self.assertIn("old-a", lines[0])

    def test_cli_new_commands_and_flags(self) -> None:
        for argv, must_contain in (
            (["fx", "--json"], "usd_try"),
            (["zdr", "--hq", "US", "--limit", "3", "--json"], "endpoints"),
            (["catalog", "--mode", "cache_batch", "--limit", "3", "--json"], "cache_and_batch_models"[0:6]),
            (["catalog", "--mode", "providers", "--limit", "3", "--json"], "providers"),
            (["hf", "--category", "gguf_top", "--limit", "3", "--json"], "gguf_top"),
            (["vram", "--params", "14", "--context", "32768", "--json"], "total_vram_gb"),
            (["stats", "--json"], "live_snapshots"),
            (["arbitrage", "--fx", "51.47", "--spread", "2.5", "--json"], "effective_fx"),
            (["estimate", "--batch", "--limit", "3", "--json"], "batch_applied"),
            (["openrouter", "--zdr-only", "--limit", "3", "--json"], "zdr_endpoint_count"),
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = fp_cli.main(argv)
            self.assertEqual(rc, 0, f"CLI failed for {argv}")
            self.assertIn(must_contain, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
