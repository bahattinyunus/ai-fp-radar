"""Validate all JSON datasets in data/ against AGENTS.md quality and schema rules."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

DATA_DIR = Path("data")
DOCS_DATA_DIR = Path("docs/data")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HTTP_URL_RE = re.compile(r"^https?://[^\s]+$")

REQUIRED_FILES = [
    "subscriptions.json",
    "aggregators.json",
    "coding_tools.json",
    "student_deals.json",
    "privacy_matrix.json",
    "free_apis.json",
    "startup_credits.json",
    "benchmarks.json",
    "gateways_and_hosts.json",
    "local_llms.json",
]

VALID_RISK_LEVELS = {"critical", "high", "medium", "low", "local"}
VALID_BILLING_PERIODS = {"monthly", "yearly"}
GREY_MARKET_TERMS = (
    "paylaşımlı",
    "gri pazar",
    "shared account",
    "cracked",
    "yetkisiz proxy",
)


def is_valid_iso_date(value: Any) -> bool:
    if not isinstance(value, str) or not ISO_DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def is_valid_url(value: Any) -> bool:
    return isinstance(value, str) and bool(HTTP_URL_RE.match(value))


def check_no_grey_market(
    filename: str,
    entries: list[dict[str, Any]],
    name_keys: tuple[str, ...] = ("name", "provider", "program"),
) -> list[str]:
    """AGENTS.md kural 6: gri pazar / paylaşımlı hesap / yetkisiz proxy satıcıları önerilmez."""
    errors: list[str] = []
    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            continue
        for key in name_keys:
            val = item.get(key)
            if not isinstance(val, str):
                continue
            low = val.lower()
            for term in GREY_MARKET_TERMS:
                if term in low:
                    errors.append(
                        f"{filename}[{idx}]: yasaklı gri pazar / paylaşımlı hesap ifadesi "
                        f"('{term}') tespit edildi -> '{val}'."
                    )
    return errors


def validate_entries(
    filename: str,
    entries: list[dict[str, Any]],
    *,
    require_source_url: bool = True,
    required_keys: tuple[str, ...] = (),
) -> list[str]:
    errors: list[str] = []
    if not isinstance(entries, list) or not entries:
        return [f"{filename}: kayıt listesi boş veya liste değil."]

    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            errors.append(f"{filename}[{idx}]: nesne (dict) olmalı.")
            continue
        if not is_valid_iso_date(item.get("checked_at")):
            errors.append(f"{filename}[{idx}]: geçerli 'checked_at' (YYYY-MM-DD) eksik.")
        if require_source_url and not is_valid_url(item.get("source_url")):
            errors.append(f"{filename}[{idx}]: geçerli 'source_url' (https://...) eksik.")
        for key in required_keys:
            if key not in item:
                errors.append(f"{filename}[{idx}]: zorunlu alan eksik -> '{key}'.")
    return errors


def validate_all(data_dir: Path = DATA_DIR) -> list[str]:
    errors: list[str] = []

    for filename in REQUIRED_FILES:
        path = data_dir / filename
        if not path.exists():
            errors.append(f"Eksik veri dosyası: {path}")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{filename}: geçersiz JSON ({exc})")
            continue

        if not is_valid_iso_date(payload.get("checked_at")):
            errors.append(f"{filename}: üst düzey 'checked_at' (YYYY-MM-DD) eksik.")

        if filename == "subscriptions.json":
            fx = payload.get("reference_fx") or {}
            if not isinstance(fx.get("rate"), (int, float)) or fx["rate"] <= 0:
                errors.append("subscriptions.json: 'reference_fx.rate' pozitif sayı olmalı.")
            if not is_valid_iso_date(fx.get("date")):
                errors.append("subscriptions.json: 'reference_fx.date' (YYYY-MM-DD) eksik.")
            subs = payload.get("subscriptions", [])
            errors.extend(
                validate_entries(
                    filename,
                    subs,
                    required_keys=(
                        "provider",
                        "plan",
                        "us_web_usd",
                        "tr_web_approx_try",
                        "tr_store_or_local_try",
                        "local_channel_name",
                        "billing_period",
                        "cheaper_channel",
                    ),
                )
            )
            for idx, item in enumerate(subs):
                if isinstance(item, dict) and item.get("billing_period") not in VALID_BILLING_PERIODS:
                    errors.append(
                        f"subscriptions.json[{idx}]: 'billing_period' {sorted(VALID_BILLING_PERIODS)} "
                        "değerlerinden biri olmalı."
                    )
            errors.extend(check_no_grey_market(filename, subs, ("provider", "plan")))

        elif filename == "aggregators.json":
            aggs = payload.get("aggregators", [])
            errors.extend(
                validate_entries(
                    filename,
                    aggs,
                    required_keys=("name", "pricing", "quota_unit"),
                )
            )
            errors.extend(check_no_grey_market(filename, aggs, ("name",)))

        elif filename == "coding_tools.json":
            globals_list = payload.get("global_coding_tools", [])
            china_list = payload.get("china_coding_plans", [])
            errors.extend(
                validate_entries(
                    f"{filename}#global_coding_tools",
                    globals_list,
                    required_keys=("name", "paid_plans", "quota_and_traps"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#china_coding_plans",
                    china_list,
                    required_keys=("name", "pricing", "jurisdiction_warning"),
                )
            )
            errors.extend(check_no_grey_market(f"{filename}#global_coding_tools", globals_list, ("name",)))
            errors.extend(check_no_grey_market(f"{filename}#china_coding_plans", china_list, ("name",)))

        elif filename == "student_deals.json":
            active = payload.get("active_deals", [])
            expired = payload.get("expired_or_trap_deals", [])
            events = payload.get("critical_price_events", [])
            errors.extend(
                validate_entries(
                    f"{filename}#active_deals",
                    active,
                    required_keys=("id", "program", "offer", "turkey_eligible"),
                )
            )
            # AGENTS.md kural 4: kapanmış kampanyalar silinmez, expired_or_trap_deals altında tutulur.
            errors.extend(
                validate_entries(
                    f"{filename}#expired_or_trap_deals",
                    expired,
                    require_source_url=False,
                    required_keys=("id", "program", "reason"),
                )
            )
            if events:
                errors.extend(
                    validate_entries(
                        f"{filename}#critical_price_events",
                        events,
                        require_source_url=True,
                        required_keys=("id", "event", "date"),
                    )
                )
                for idx, ev in enumerate(events):
                    if isinstance(ev, dict) and not is_valid_iso_date(ev.get("date")):
                        errors.append(
                            f"{filename}#critical_price_events[{idx}]: geçerli 'date' (YYYY-MM-DD) eksik."
                        )
            seen_ids: set[str] = set()
            for bucket_name, bucket in (("active_deals", active), ("expired_or_trap_deals", expired)):
                for idx, item in enumerate(bucket):
                    if not isinstance(item, dict):
                        continue
                    did = item.get("id")
                    if did in seen_ids:
                        errors.append(f"{filename}#{bucket_name}[{idx}]: tekrarlanan id -> '{did}'.")
                    elif did:
                        seen_ids.add(did)
            errors.extend(check_no_grey_market(f"{filename}#active_deals", active, ("program",)))

        elif filename == "privacy_matrix.json":
            # AGENTS.md kural 5: yargı bölgesi, disk KV cache, eğitim varsayılanı ve ZDR istisnaları ayrı alanlarda.
            services = payload.get("services", [])
            errors.extend(
                validate_entries(
                    filename,
                    services,
                    require_source_url=True,
                    required_keys=(
                        "service",
                        "jurisdiction",
                        "default_training_or_risk",
                        "disk_kv_cache",
                        "risk_level",
                        "mitigation",
                        "zdr_exceptions",
                    ),
                )
            )
            for idx, item in enumerate(services):
                if isinstance(item, dict) and item.get("risk_level") not in VALID_RISK_LEVELS:
                    errors.append(
                        f"privacy_matrix.json[{idx}]: 'risk_level' {sorted(VALID_RISK_LEVELS)} "
                        "değerlerinden biri olmalı."
                    )

        elif filename == "free_apis.json":
            apis = payload.get("free_apis", [])
            errors.extend(
                validate_entries(
                    filename,
                    apis,
                    required_keys=("provider", "limits", "trains_on_data"),
                )
            )
            errors.extend(check_no_grey_market(filename, apis, ("provider",)))

        elif filename == "startup_credits.json":
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("programs", []),
                    required_keys=("name", "summary"),
                )
            )

        elif filename == "benchmarks.json":
            # AGENTS.md kural 2: Kalite puanı ve görev başı maliyet birlikte tutulur.
            models = payload.get("models", [])
            errors.extend(
                validate_entries(
                    filename,
                    models,
                    required_keys=("model", "provider", "aa_index", "cost_per_task_usd"),
                )
            )
            seen_models: set[str] = set()
            for idx, m in enumerate(models):
                if not isinstance(m, dict):
                    continue
                mname = m.get("model")
                if mname in seen_models:
                    errors.append(f"benchmarks.json[{idx}]: tekrarlanan model adı -> '{mname}'.")
                elif mname:
                    seen_models.add(mname)
                if not isinstance(m.get("aa_index"), (int, float)) or m["aa_index"] <= 0:
                    errors.append(f"benchmarks.json[{idx}]: 'aa_index' pozitif sayı olmalı.")
                if (
                    not isinstance(m.get("cost_per_task_usd"), (int, float))
                    or m["cost_per_task_usd"] <= 0
                ):
                    errors.append(
                        f"benchmarks.json[{idx}]: 'cost_per_task_usd' pozitif sayı olmalı."
                    )

        elif filename == "gateways_and_hosts.json":
            gateways = payload.get("gateways", [])
            hosts = payload.get("open_weight_hosts", [])
            errors.extend(
                validate_entries(
                    f"{filename}#gateways",
                    gateways,
                    required_keys=("name", "credit_fee", "byok_fee", "zdr_support"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#open_weight_hosts",
                    hosts,
                    required_keys=("name", "pricing_highlights", "best_for"),
                )
            )
            errors.extend(check_no_grey_market(f"{filename}#gateways", gateways, ("name",)))
            errors.extend(check_no_grey_market(f"{filename}#open_weight_hosts", hosts, ("name",)))

        elif filename == "local_llms.json":
            errors.extend(
                validate_entries(
                    f"{filename}#engines",
                    payload.get("engines", []),
                    required_keys=("name", "best_for", "platforms"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#hardware_tiers",
                    payload.get("hardware_tiers", []),
                    required_keys=("tier_label", "min_memory_gb", "models"),
                )
            )

    return errors


def validate_bundle(
    data_dir: Path = DATA_DIR,
    docs_data_dir: Path = DOCS_DATA_DIR,
) -> list[str]:
    """Verify docs/data/radar-bundle.{json,js} exist, parse cleanly, and match data/."""
    errors: list[str] = []
    json_path = docs_data_dir / "radar-bundle.json"
    js_path = docs_data_dir / "radar-bundle.js"

    if not json_path.exists():
        return [f"Eksik bundle dosyası: {json_path}"]
    if not js_path.exists():
        return [f"Eksik bundle dosyası: {js_path}"]

    try:
        bundle = json.loads(json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{json_path}: geçersiz JSON ({exc})"]

    js_text = js_path.read_text(encoding="utf-8")
    if "window.RADAR_DATA =" not in js_text:
        errors.append(f"{js_path}: 'window.RADAR_DATA =' ataması bulunamadı.")

    datasets = bundle.get("datasets") or {}
    expected_keys = {Path(f).stem for f in REQUIRED_FILES}
    if set(datasets.keys()) != expected_keys:
        errors.append(
            f"Bundle veri seti anahtarları uyuşmuyor: "
            f"beklenen={sorted(expected_keys)}, bulunan={sorted(datasets.keys())}"
        )
        return errors

    bench_src = json.loads((data_dir / "benchmarks.json").read_text(encoding="utf-8"))
    subs_src = json.loads((data_dir / "subscriptions.json").read_text(encoding="utf-8"))
    if len(datasets["benchmarks"].get("models", [])) != len(bench_src.get("models", [])):
        errors.append("Bundle 'benchmarks.models' sayısı data/benchmarks.json ile uyuşmuyor.")
    if len(datasets["subscriptions"].get("subscriptions", [])) != len(subs_src.get("subscriptions", [])):
        errors.append("Bundle 'subscriptions' sayısı data/subscriptions.json ile uyuşmuyor.")

    for m in bundle.get("openrouter_models", []):
        if (m.get("input_per_1m_usd") is not None and m["input_per_1m_usd"] < 0) or (
            m.get("output_per_1m_usd") is not None and m["output_per_1m_usd"] < 0
        ):
            errors.append(f"Bundle openrouter_models negatif fiyat içeriyor: {m.get('id')}")
            break

    snap_dir = data_dir / "snapshots"
    if (snap_dir / "fx_rates.json").exists() and not bundle.get("fx_snapshot"):
        errors.append("Bundle 'fx_snapshot' eksik (data/snapshots/fx_rates.json mevcut).")
    if (snap_dir / "provider_jurisdictions.json").exists() and not bundle.get("provider_jurisdictions"):
        errors.append("Bundle 'provider_jurisdictions' eksik.")
    if (snap_dir / "zdr_endpoints.json").exists() and not bundle.get("zdr_endpoints"):
        errors.append("Bundle 'zdr_endpoints' eksik.")
    if (snap_dir / "litellm_pricing.json").exists() and not bundle.get("multimodal_catalog"):
        errors.append("Bundle 'multimodal_catalog' eksik.")
    if (snap_dir / "hf_local_models.json").exists() and not bundle.get("hf_local"):
        errors.append("Bundle 'hf_local' eksik.")

    return errors


def validate_snapshots(data_dir: Path = DATA_DIR) -> list[str]:
    """Validate live snapshot JSON files inside data/snapshots/."""
    errors: list[str] = []
    snap_dir = data_dir / "snapshots"
    if not snap_dir.exists():
        return [f"Snapshot dizini bulunamadı: {snap_dir}"]

    def _load(name: str) -> dict[str, Any] | None:
        p = snap_dir / name
        if not p.exists():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"snapshots/{name}: geçersiz JSON ({exc})")
            return None

    fx = _load("fx_rates.json")
    if fx is not None:
        if not isinstance(fx.get("usd_try"), (int, float)) or fx["usd_try"] <= 0:
            errors.append("snapshots/fx_rates.json: 'usd_try' pozitif sayı olmalı.")
        if not is_valid_iso_date(fx.get("date")):
            errors.append("snapshots/fx_rates.json: geçerli 'date' (YYYY-MM-DD) eksik.")

    latest = _load("latest_models.json")
    if latest is not None:
        models = latest.get("models")
        if not isinstance(models, list) or not models:
            errors.append("snapshots/latest_models.json: 'models' boş veya liste değil.")
        else:
            for m in models:
                if (m.get("input_per_1m_usd") is not None and m["input_per_1m_usd"] < 0) or (
                    m.get("output_per_1m_usd") is not None and m["output_per_1m_usd"] < 0
                ):
                    errors.append(f"snapshots/latest_models.json: negatif fiyat -> {m.get('id')}")
                    break

    zdr = _load("zdr_endpoints.json")
    if zdr is not None:
        eps = zdr.get("endpoints")
        if not isinstance(eps, list) or not eps:
            errors.append("snapshots/zdr_endpoints.json: 'endpoints' boş veya liste değil.")
        else:
            for ep in eps:
                if (ep.get("input_per_1m_usd") is not None and ep["input_per_1m_usd"] < 0) or (
                    ep.get("output_per_1m_usd") is not None and ep["output_per_1m_usd"] < 0
                ):
                    errors.append(f"snapshots/zdr_endpoints.json: negatif fiyat -> {ep.get('model_id')}")
                    break

    provs = _load("provider_jurisdictions.json")
    if provs is not None:
        plist = provs.get("providers")
        if not isinstance(plist, list) or not plist:
            errors.append("snapshots/provider_jurisdictions.json: 'providers' boş veya liste değil.")

    mdev = _load("models_dev_catalog.json")
    if mdev is not None:
        if not isinstance(mdev.get("providers_summary"), list) or not mdev["providers_summary"]:
            errors.append("snapshots/models_dev_catalog.json: 'providers_summary' boş.")

    ll = _load("litellm_pricing.json")
    if ll is not None:
        if not isinstance(ll.get("summary"), dict):
            errors.append("snapshots/litellm_pricing.json: 'summary' eksik.")

    hf = _load("hf_local_models.json")
    if hf is not None:
        if not isinstance(hf.get("gguf_top"), list) or not hf["gguf_top"]:
            errors.append("snapshots/hf_local_models.json: 'gguf_top' boş.")

    hist = _load("price_history.json")
    if hist is not None:
        if not isinstance(hist.get("history"), list):
            errors.append("snapshots/price_history.json: 'history' liste olmalı.")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate ai-fp-radar datasets and bundle.")
    parser.add_argument(
        "--check-bundle",
        action="store_true",
        help="docs/data/radar-bundle.{json,js} senkronizasyonunu da doğrula.",
    )
    parser.add_argument(
        "--check-snapshots",
        action="store_true",
        help="data/snapshots/*.json canlı veri dosyalarını da doğrula.",
    )
    args = parser.parse_args(argv)

    errors = validate_all()
    if args.check_snapshots:
        errors.extend(validate_snapshots())
    if args.check_bundle:
        errors.extend(validate_bundle())

    if errors:
        print(f"Doğrulama BAŞARISIZ ({len(errors)} hata):")
        for err in errors:
            print(f"  - {err}")
        return 1

    parts = [f"{len(REQUIRED_FILES)} veri dosyası"]
    if args.check_snapshots:
        parts.append("canlı snapshot'lar")
    if args.check_bundle:
        parts.append("dashboard bundle")
    print(f"Doğrulama BAŞARILI: {', '.join(parts)} AGENTS.md kurallarına uyuyor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
