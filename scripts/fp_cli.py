"""Command-line interface for querying ai-fp-radar datasets."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

try:
    from scripts.build_dashboard_data import compute_pareto_flags
    from scripts.fetch_hf_local import estimate_vram_gb
except ModuleNotFoundError:  # pragma: no cover - direct `python scripts/fp_cli.py` invocation
    from build_dashboard_data import compute_pareto_flags
    from fetch_hf_local import estimate_vram_gb

DATA_DIR = Path("data")


def load_json(name: str, data_dir: Path = DATA_DIR) -> dict[str, Any]:
    return json.loads((data_dir / name).read_text(encoding="utf-8"))


def emit_json(payload: Any) -> int:
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_benchmarks(args: argparse.Namespace) -> int:
    data = load_json("benchmarks.json")
    rows = [dict(m) for m in data["models"]]
    compute_pareto_flags(rows)

    provider_q = (args.provider or "").strip().lower()
    rows = [
        r
        for r in rows
        if r["aa_index"] >= args.min_aa
        and (not provider_q or provider_q in r["provider"].lower())
    ]

    if args.sort == "quality":
        rows.sort(key=lambda r: r["aa_index"], reverse=True)
    elif args.sort == "cost":
        rows.sort(key=lambda r: r["cost_per_task_usd"])
    else:
        rows.sort(key=lambda r: r["fp_score"] or 0, reverse=True)

    rows = rows[: args.limit]
    if args.json:
        return emit_json(rows)

    print(f"{'':1} {'Model':<28} {'AA':>4} {'$/Task':>8} {'F/P Skor':>9} {'Girdi/Çıktı ($/1M)':>20}")
    print("-" * 76)
    for r in rows:
        star = "★" if r.get("is_pareto_optimal") else " "
        if r.get("input_per_1m_usd") is not None:
            io = f"${r['input_per_1m_usd']:.2f} / ${r['output_per_1m_usd']:.2f}"
        else:
            io = "Açık / Özel"
        print(
            f"{star} {r['model']:<28} {r['aa_index']:>4} ${r['cost_per_task_usd']:>7.4f} "
            f"{r['fp_score']:>9.2f} {io:>20}"
        )
    print("\n★ = Pareto-optimal (aynı veya daha düşük maliyetle daha yüksek AA kalitesi yok)")
    return 0


def cmd_arbitrage(args: argparse.Namespace) -> int:
    data = load_json("subscriptions.json")
    fx = args.fx if args.fx is not None else data["reference_fx"]["rate"]
    spread = float(getattr(args, "spread", 0.0) or 0.0)
    spread_mult = 1.0 + (spread / 100.0)
    effective_fx = fx * spread_mult
    vat = 0.0 if args.no_vat else data["reference_fx"]["tr_vat_rate"]
    vat_mult = 1.0 + vat

    items: list[dict[str, Any]] = []
    for s in data["subscriptions"]:
        if s["plan"] == "ChatGPT Go" and s.get("tr_web_with_vat_usd") is not None:
            web_usd = (
                s["tr_web_with_vat_usd"]
                if not args.no_vat
                else s["tr_web_with_vat_usd"] / (1.0 + data["reference_fx"]["tr_vat_rate"])
            )
        elif s.get("tr_web_with_vat_usd") is not None and not args.no_vat:
            web_usd = s["tr_web_with_vat_usd"]
        elif s.get("us_web_usd") is not None:
            web_usd = s["us_web_usd"] * vat_mult
        else:
            web_usd = None

        web_try = round(web_usd * effective_fx) if web_usd is not None else None
        local_try = s.get("tr_store_or_local_try")
        local_name = s.get("local_channel_name") or "TR Mağaza"

        break_even_fx = None
        if (
            isinstance(s.get("us_web_usd"), (int, float))
            and s["us_web_usd"] > 0
            and isinstance(local_try, (int, float))
            and local_try > 0
        ):
            break_even_fx = round(local_try / (s["us_web_usd"] * vat_mult * spread_mult), 2)

        if web_try is not None and local_try is not None:
            diff = web_try - local_try
            if diff > 0:
                adv = f"{local_name} ~₺{diff:,.0f} ucuz"
            elif diff < 0:
                adv = f"Web ~₺{abs(diff):,.0f} ucuz"
            else:
                adv = "Eşit"
        else:
            adv = s.get("cheaper_channel", "")

        items.append(
            {
                "provider": s["provider"],
                "plan": s["plan"],
                "billing_period": s.get("billing_period"),
                "web_try": web_try,
                "local_try": local_try,
                "local_channel_name": s.get("local_channel_name"),
                "break_even_fx": break_even_fx,
                "advantage": adv,
            }
        )

    if args.json:
        return emit_json(
            {"fx": fx, "spread_pct": spread, "effective_fx": round(effective_fx, 4), "vat_rate": vat, "subscriptions": items}
        )

    spread_txt = f" | Makas: +%{spread:.1f} (efektif {effective_fx:.2f})" if spread > 0 else ""
    print(f"Türkiye Kanal Arbitrajı (Kur: 1 USD = {fx:.2f} TL{spread_txt} | KDV: %{int(vat * 100)})")
    print(f"{'Plan':<32} {'Web TR (TL)':>12} {'TR Mağaza':>12} {'Başabaş Kur':>12}  {'Fark / Avantaj'}")
    print("-" * 98)

    for it in items:
        web_str = f"₺{it['web_try']:,.0f}" if it["web_try"] is not None else "—"
        local_str = f"₺{it['local_try']:,.2f}" if it["local_try"] is not None else "—"
        be_str = f"₺{it['break_even_fx']:.2f}" if it["break_even_fx"] is not None else "—"
        print(f"{it['plan']:<32} {web_str:>12} {local_str:>12} {be_str:>12}  {it['advantage']}")
    return 0


def cmd_deadlines(args: argparse.Namespace) -> int:
    data = load_json("student_deals.json")
    today = datetime.now(timezone.utc).date()
    entries: list[dict[str, Any]] = []

    for deal in data.get("active_deals", []):
        dl_raw = deal.get("deadline")
        if not dl_raw:
            continue
        dl = date.fromisoformat(dl_raw)
        delta = (dl - today).days
        entries.append(
            {
                "type": "student_deal",
                "title": deal["program"],
                "date": dl_raw,
                "days_left": delta,
                "source_url": deal.get("source_url"),
            }
        )

    for ev in data.get("critical_price_events", []):
        ev_date = date.fromisoformat(ev["date"])
        delta = (ev_date - today).days
        entries.append(
            {
                "type": "price_event",
                "title": ev["event"],
                "date": ev["date"],
                "days_left": delta,
                "source_url": ev.get("source_url"),
            }
        )

    if args.json:
        return emit_json({"today": today.isoformat(), "deadlines": entries})

    print(f"Tarih: {today.isoformat()} — Yaklaşan Öğrenci & Fiyat Tarihleri\n")
    if not entries:
        print("Kayıtlı son tarih bulunamadı.")
        return 0
    for e in entries:
        delta = e["days_left"]
        if e["type"] == "student_deal":
            status = f"{delta} gün kaldı" if delta >= 0 else f"SÜRESİ DOLDU ({abs(delta)} gün önce)"
            print(f"- [ÖĞRENCİ] {e['title']}: {e['date']} ({status})")
        else:
            status = f"{delta} gün kaldı" if delta >= 0 else f"GEÇTİ ({abs(delta)} gün önce)"
            print(f"- [FİYAT]   {e['title']}: {e['date']} ({status})")
    return 0


def cmd_privacy(args: argparse.Namespace) -> int:
    data = load_json("privacy_matrix.json")
    query = (args.query or "").lower()
    matched = [item for item in data["services"] if not query or query in item["service"].lower()]
    if args.json:
        return emit_json({"golden_rule": data["golden_rule"], "services": matched})

    print(f"Altın Kural: {data['golden_rule']}\n")
    for item in matched:
        print(f"• {item['service']} [{item['jurisdiction']}] (risk: {item.get('risk_level', '—')})")
        print(f"  Risk/Eğitim:   {item['default_training_or_risk']}")
        print(f"  Disk KV Cache: {item.get('disk_kv_cache', '—')}")
        print(f"  ZDR İstisna:   {item['zdr_exceptions']}")
        print(f"  Önlem:         {item['mitigation']}\n")
    return 0


def cmd_local(args: argparse.Namespace) -> int:
    data = load_json("local_llms.json")
    vram = args.vram
    matched = [t for t in data["hardware_tiers"] if t["min_memory_gb"] <= vram]
    if args.json:
        return emit_json({"vram_gb": vram, "tiers": matched})

    print(f"Yerel LLM Önerileri (Hedef Bellek: ≤{vram} GB)\n")
    if not matched:
        print("Bu bellek düzeyi için kayıtlı tier yok (en düşük: 8 GB).")
        return 0
    for tier in matched:
        print(f"[{tier['tier_label']}]")
        for m in tier["models"]:
            print(f"  - ollama run {m['ollama_tag']:<24} ({m['size_gb']} GB) — {m['use_case']}")
    return 0


def cmd_estimate(args: argparse.Namespace) -> int:
    bench = load_json("benchmarks.json")
    subs = load_json("subscriptions.json")
    fx = args.fx if args.fx is not None else subs["reference_fx"]["rate"]
    use_batch = bool(getattr(args, "batch", False))
    batch_mult = 0.5 if use_batch else 1.0

    total_in_m = (args.requests * args.in_tokens) / 1_000_000
    total_out_m = (args.requests * args.out_tokens) / 1_000_000

    rows: list[dict[str, Any]] = []
    for m in bench["models"]:
        in_p = m.get("input_per_1m_usd")
        out_p = m.get("output_per_1m_usd")
        if in_p is None or out_p is None:
            continue
        uncached_usd = total_in_m * in_p + total_out_m * out_p
        explicit_cache = m.get("cache_input_per_1m_usd")
        cache_p = explicit_cache if explicit_cache is not None else in_p * (1.0 - args.cache_discount)
        eff_in_p = (1.0 - args.cache_hit) * in_p + args.cache_hit * cache_p
        cached_usd = (total_in_m * eff_in_p + total_out_m * out_p) * batch_mult
        savings_pct = ((uncached_usd - cached_usd) / uncached_usd * 100.0) if uncached_usd > 0 else 0.0
        rows.append(
            {
                "model": m["model"],
                "provider": m["provider"],
                "aa_index": m["aa_index"],
                "uncached_usd": round(uncached_usd, 4),
                "cached_usd": round(cached_usd, 4),
                "cached_try": round(cached_usd * fx, 2),
                "savings_pct": round(savings_pct, 1),
                "batch_applied": use_batch,
                "uses_official_cache_price": explicit_cache is not None,
            }
        )

    rows.sort(key=lambda r: r["cached_usd"])
    rows = rows[: args.limit]
    if args.json:
        return emit_json(
            {
                "requests": args.requests,
                "in_tokens": args.in_tokens,
                "out_tokens": args.out_tokens,
                "cache_hit": args.cache_hit,
                "cache_discount": args.cache_discount,
                "batch": use_batch,
                "fx": fx,
                "estimates": rows,
            }
        )

    batch_lbl = " · Batch %50" if use_batch else ""
    print(
        f"Aylık API Maliyet Simülasyonu: {args.requests:,} istek · "
        f"{args.in_tokens:,} in / {args.out_tokens:,} out · "
        f"%{int(args.cache_hit * 100)} cache hit{batch_lbl} · 1 USD = {fx:.2f} TL"
    )
    print(f"{'Model':<28} {'AA':>4} {'Cache\'siz':>11} {'Optimize':>11} {'TL':>11} {'Tasarruf':>9}")
    print("-" * 80)
    for r in rows:
        tag = "*" if r["uses_official_cache_price"] else ""
        print(
            f"{r['model'] + tag:<28} {r['aa_index']:>4} "
            f"${r['uncached_usd']:>10.2f} ${r['cached_usd']:>10.2f} "
            f"₺{r['cached_try']:>10.2f} %{r['savings_pct']:>7.1f}"
        )
    print(f"\n* Resmî/canlı doğrulanmış cache hit fiyatı. Diğerleri %{int(args.cache_discount * 100)} cache indirimi varsayımı.")
    return 0


def build_playbook(budget: str, profile: str, strict_privacy: bool) -> dict[str, Any]:
    titles = {
        "0": "0 TL — Maksimum Ücretsiz & Öğrenci Stack",
        "1000": "~₺870–₺1.000/ay — Türkiye Kanal Arbitrajı Optimumu",
        "30": "$20–$40/ay — Görev Başı Maliyet Odaklı Geliştirici Stack",
        "100": "$100+/ay — Ağır Ajanik Geliştirme & Kurumsal İzolasyon",
    }
    base_items = {
        "0": [
            "31 Aralık 2026 bitmeden Türkiye öğrencileri için 12 ay ücretsiz Google AI Plus (SheerID).",
            "GitHub Copilot Student (sınırsız tamamlama + 200 AI kredisi/ay; eğitimden muaf) + JetBrains Öğrenci Paketi.",
            "Hafif prototip API için Groq (30 RPM) ve Cerebras (1M tok/gün).",
        ],
        "1000": [
            "App Store üzerinden Claude Pro (₺999,99 — Web'e göre ~₺234/ay avantaj) VEYA Google AI Pro (₺869,99, 5 TB + Antigravity).",
            "Günlük hafif işlerde Groq / OpenRouter :free katmanı ile abonelik 5 saatlik penceresini koruyun.",
        ],
        "30": [
            "GitHub Copilot Pro ($10 — $15 kredi + Claude Code & Codex ajanları; ayarlardan eğitim opt-out yapın).",
            "OpenRouter'a tek seferlik $10 yükleme (günlük 1.000 ücretsiz istek) + yüksek F/P API modelleri: GPT-6.2 Sol ($1,14/görev), Gemini Helium ($3,80/görev).",
        ],
        "100": [
            "Web kanalından Claude Max ($100 + KDV ≈ ~₺6.170 — App Store'a göre ~₺830/ay daha ucuz) veya ChatGPT Pro 100.",
            "Kendi sunucunuzda LiteLLM gateway (%0 komisyon) ile ekip bütçe limiti, failover ve tam denetim.",
        ],
    }
    items = list(base_items[budget])

    if profile == "student":
        items.append("Öğrenci profili: Azure for Students ($100/yıl, kartsız) + Notion for Education + JetBrains ücretsiz ekleyin.")
    elif profile == "startup":
        items.append("Startup profili: Google for Startups Cloud ($350K AI track), Cloudflare ($250K), AWS Activate veya Founders Hub kredilerine başvurun.")
    else:
        items.append("Bireysel geliştirici: Uzun bağlamlı sprint'lerde prompt caching ile girdi faturasını ciddi ölçüde düşürün.")

    if strict_privacy:
        items.append(
            "Sıkı Gizlilik / ZDR: Hassas kaynak kodları yalnızca yerel Ollama/vLLM veya OpenAI Private Safety Processing / AWS Bedrock / Vertex AI üzerinden işleyin; ücretsiz Google AI Studio ve resmî Çin API uçlarından kaçının."
        )
    else:
        items.append("Toplu açık ağırlık çağrıları için DeepInfra Flex (0,8x) veya Fireworks Batch (%50 indirim) kullanabilirsiniz.")

    return {
        "budget": budget,
        "profile": profile,
        "strict_privacy": strict_privacy,
        "title": titles[budget],
        "recommendations": items,
    }


def cmd_playbook(args: argparse.Namespace) -> int:
    pb = build_playbook(args.budget, args.profile, args.strict_privacy)
    if args.json:
        return emit_json(pb)
    tag = " [Sıkı Gizlilik]" if pb["strict_privacy"] else ""
    print(f"{pb['title']} — Profil: {pb['profile']}{tag}\n")
    for idx, rec in enumerate(pb["recommendations"], 1):
        print(f"{idx}. {rec}")
    return 0


def cmd_openrouter(args: argparse.Namespace) -> int:
    snap_path = DATA_DIR / "snapshots" / "latest_models.json"
    if not snap_path.exists():
        print("Snapshot bulunamadı: data/snapshots/latest_models.json", file=sys.stderr)
        return 1
    snap = json.loads(snap_path.read_text(encoding="utf-8"))
    q = (args.query or "").strip().lower()
    rows = []
    for m in snap.get("models", []):
        if args.free and not m.get("is_free"):
            continue
        if getattr(args, "zdr_only", False) and not (m.get("zdr_endpoint_count", 0) > 0):
            continue
        if getattr(args, "open_weight", False) and not m.get("is_open_weight"):
            continue
        if getattr(args, "reasoning", False) and not m.get("supports_reasoning"):
            continue
        if getattr(args, "tools", False) and not m.get("supports_tools"):
            continue
        if q and q not in (m.get("id") or "").lower() and q not in (m.get("name") or "").lower():
            continue
        ctx = m.get("context_length") or 0
        if args.min_context and ctx < args.min_context:
            continue
        out_p = m.get("output_per_1m_usd")
        if args.max_out is not None and (out_p is None or out_p > args.max_out):
            continue
        rows.append(m)

    rows = rows[: args.limit]
    if args.json:
        return emit_json({"updated_at": snap.get("updated_at"), "models": rows})

    print(f"OpenRouter Snapshot ({snap.get('updated_at', '')[:10]}) — {len(rows)} sonuç")
    print(f"{'Model ID':<48} {'Bağlam':>9} {'In/Out ($/1M)':>18}")
    print("-" * 78)
    for m in rows:
        ctx = m.get("context_length") or 0
        ctx_str = f"{ctx // 1000}K" if ctx >= 1000 else str(ctx)
        if m.get("is_dynamic"):
            price_str = "Dinamik"
        elif m.get("is_free"):
            price_str = "ÜCRETSİZ"
        else:
            price_str = f"${m['input_per_1m_usd']:.3f}/${m['output_per_1m_usd']:.3f}"
        print(f"{m['id']:<48} {ctx_str:>9} {price_str:>18}")
    return 0


def cmd_deals(args: argparse.Namespace) -> int:
    data = load_json("student_deals.json")
    active = data.get("active_deals", [])
    if args.tr_only:
        active = [d for d in active if d.get("turkey_eligible") is True]
    traps = data.get("expired_or_trap_deals", []) if args.include_traps else []

    if args.json:
        return emit_json({"active_deals": active, "expired_or_trap_deals": traps})

    print(f"Aktif Öğrenci Fırsatları ({len(active)})")
    for d in active:
        tr = "TR ✓" if d.get("turkey_eligible") is True else "Bölge ?"
        dl = f" · Son: {d['deadline']}" if d.get("deadline") else ""
        print(f"- [{tr}] {d['program']} — {d['offer']}{dl}")
    if traps:
        print(f"\nKapanmış / Tuzak Kampanyalar ({len(traps)})")
        for t in traps:
            print(f"- [KAPALI] {t['program']}: {t['reason']}")
    return 0


def cmd_fx(args: argparse.Namespace) -> int:
    fx_path = DATA_DIR / "snapshots" / "fx_rates.json"
    if not fx_path.exists():
        print("Kur snapshot'ı bulunamadı: data/snapshots/fx_rates.json", file=sys.stderr)
        return 1
    data = json.loads(fx_path.read_text(encoding="utf-8"))
    if args.json:
        return emit_json(data)
    print(f"Resmî Döviz Kurları — {data.get('source')} ({data.get('date')}, Bülten: {data.get('bulletin_no') or '—'})")
    for code in ("USD", "EUR", "GBP"):
        r = (data.get("rates") or {}).get(code) or {}
        buy = f"₺{r['forex_buying']:.4f}" if r.get("forex_buying") else "—"
        sell = f"₺{r['forex_selling']:.4f}" if r.get("forex_selling") else "—"
        bn = f"₺{r['banknote_selling']:.4f}" if r.get("banknote_selling") else "—"
        print(f"  {code}/TRY | Döviz Alış: {buy:>10} | Döviz Satış: {sell:>10} | Efektif Satış: {bn:>10}")
    print(f"\nKaynak: {data.get('source_url')} | Kayıtlı geçmiş: {len(data.get('history') or [])} gün")
    return 0


def cmd_zdr(args: argparse.Namespace) -> int:
    zdr_path = DATA_DIR / "snapshots" / "zdr_endpoints.json"
    if not zdr_path.exists():
        print("ZDR snapshot'ı bulunamadı: data/snapshots/zdr_endpoints.json", file=sys.stderr)
        return 1
    data = json.loads(zdr_path.read_text(encoding="utf-8"))
    hq_q = (args.hq or "").strip().upper()
    prov_q = (args.provider or "").strip().lower()
    model_q = (args.model or "").strip().lower()
    rows = []
    for ep in data.get("endpoints", []):
        if hq_q:
            if hq_q in {"US", "EU/EEA", "CN", "OTHER/UNKNOWN"}:
                if (ep.get("jurisdiction_group") or "").upper() != hq_q:
                    continue
            elif (ep.get("headquarters") or "").upper() != hq_q:
                continue
        if prov_q and prov_q not in (ep.get("provider_name") or "").lower():
            continue
        if model_q and model_q not in (ep.get("model_id") or "").lower() and model_q not in (ep.get("model_name") or "").lower():
            continue
        if args.max_out is not None and (ep.get("output_per_1m_usd") is None or ep["output_per_1m_usd"] > args.max_out):
            continue
        rows.append(ep)
    rows = rows[: args.limit]
    if args.json:
        return emit_json({"updated_at": data.get("updated_at"), "total_matches": len(rows), "endpoints": rows})
    print(f"Canlı OpenRouter ZDR Endpoints ({data.get('total_endpoints')} toplam, {len(rows)} gösteriliyor)")
    print(f"{'Model ID':<40} {'Sağlayıcı':<18} {'HQ/Bölge':<12} {'In/Out ($/1M)':>16} {'Cache':>8}")
    print("-" * 100)
    for ep in rows:
        hq = f"{ep.get('headquarters') or '?'}/{ep.get('jurisdiction_group') or '?'}"
        io = (
            f"${ep['input_per_1m_usd']:.3f}/${ep['output_per_1m_usd']:.3f}"
            if ep.get("input_per_1m_usd") is not None and ep.get("output_per_1m_usd") is not None
            else "—"
        )
        cr = f"${ep['cache_read_per_1m_usd']:.3f}" if ep.get("cache_read_per_1m_usd") is not None else "—"
        print(f"{(ep.get('model_id') or '')[:39]:<40} {(ep.get('provider_name') or '')[:17]:<18} {hq[:11]:<12} {io:>16} {cr:>8}")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    ll_path = DATA_DIR / "snapshots" / "litellm_pricing.json"
    mdev_path = DATA_DIR / "snapshots" / "models_dev_catalog.json"
    mode = args.mode
    prov_q = (args.provider or "").strip().lower()
    q = (args.query or "").strip().lower()

    if mode == "providers":
        if not mdev_path.exists():
            print("models.dev snapshot bulunamadı.", file=sys.stderr)
            return 1
        mdev = json.loads(mdev_path.read_text(encoding="utf-8"))
        rows = [
            p for p in mdev.get("providers_summary", [])
            if (not q or q in p["id"].lower() or q in p["name"].lower())
        ][: args.limit]
        if args.json:
            return emit_json({"total_providers": mdev.get("total_providers"), "total_models": mdev.get("total_models"), "providers": rows})
        print(f"models.dev Sağlayıcı Özeti ({mdev.get('total_providers')} sağlayıcı, {mdev.get('total_models')} model)")
        print(f"{'ID':<24} {'Ad':<26} {'Model':>6} {'OSS':>5} {'Reas':>5} {'Cache':>6}")
        print("-" * 78)
        for p in rows:
            print(f"{p['id'][:23]:<24} {p['name'][:25]:<26} {p['model_count']:>6} {p['open_weight_count']:>5} {p['reasoning_count']:>5} {p['cache_pricing_count']:>6}")
        return 0

    if not ll_path.exists():
        print("LiteLLM snapshot bulunamadı.", file=sys.stderr)
        return 1
    ll = json.loads(ll_path.read_text(encoding="utf-8"))

    if mode == "cache_batch":
        rows = [
            r for r in ll.get("cache_and_batch_models", [])
            if (not prov_q or prov_q in r.get("provider", "").lower())
            and (not q or q in r.get("model", "").lower())
        ][: args.limit]
        if args.json:
            return emit_json({"mode": mode, "models": rows})
        print(f"LiteLLM Cache & Batch Modelleri ({len(rows)} sonuç)")
        print(f"{'Model':<42} {'Sağlayıcı':<16} {'In':>7} {'CacheR':>7} {'BatchIn':>8}")
        print("-" * 86)
        for r in rows:
            cr = f"${r['cache_read_per_1m_usd']:.3f}" if r.get("cache_read_per_1m_usd") is not None else "—"
            bi = f"${r['batch_input_per_1m_usd']:.3f}" if r.get("batch_input_per_1m_usd") is not None else "—"
            print(f"{r['model'][:41]:<42} {r['provider'][:15]:<16} ${r['input_per_1m_usd']:>6.3f} {cr:>7} {bi:>8}")
        return 0

    if mode == "deprecations":
        rows = [
            r for r in ll.get("deprecations", [])
            if (not prov_q or prov_q in r.get("provider", "").lower())
            and (not q or q in r.get("model", "").lower())
        ][: args.limit]
        if args.json:
            return emit_json({"mode": mode, "deprecations": rows})
        print(f"Model Emeklilik Tarihleri ({len(rows)} sonuç)")
        for r in rows:
            succ = f" -> {r['successor_model']}" if r.get("successor_model") else ""
            print(f"- [{r['deprecation_date']}] {r['model']} ({r['provider']}){succ}")
        return 0

    rows = [
        r for r in (ll.get("multimodal_models") or {}).get(mode, [])
        if (not prov_q or prov_q in r.get("provider", "").lower())
        and (not q or q in r.get("model", "").lower())
    ][: args.limit]
    if args.json:
        return emit_json({"mode": mode, "models": rows})
    print(f"LiteLLM Multimodal [{mode}] ({len(rows)} sonuç)")
    for r in rows:
        parts = []
        if r.get("input_per_1m_usd") is not None:
            parts.append(f"in=${r['input_per_1m_usd']}/M")
        if r.get("cost_per_image_usd") is not None:
            parts.append(f"${r['cost_per_image_usd']}/img")
        if r.get("cost_per_second_usd") is not None:
            parts.append(f"${r['cost_per_second_usd']}/s")
        print(f"- {r['model']} ({r['provider']}): {' · '.join(parts) or '—'}")
    return 0


def cmd_hf(args: argparse.Namespace) -> int:
    hf_path = DATA_DIR / "snapshots" / "hf_local_models.json"
    if not hf_path.exists():
        print("HF snapshot bulunamadı: data/snapshots/hf_local_models.json", file=sys.stderr)
        return 1
    hf = json.loads(hf_path.read_text(encoding="utf-8"))
    q = (args.query or "").strip().lower()
    rows = []
    for m in hf.get(args.category, []):
        if q and q not in (m.get("id") or "").lower():
            continue
        if args.max_vram is not None:
            est = m.get("q4_vram_gb_est")
            if est is None or est > args.max_vram:
                continue
        rows.append(m)
    rows = rows[: args.limit]
    if args.json:
        return emit_json({"category": args.category, "models": rows})
    print(f"Hugging Face [{args.category}] ({len(rows)} sonuç)")
    print(f"{'Model ID':<50} {'İndirme':>11} {'Beğeni':>7} {'Q4 VRAM':>9}")
    print("-" * 82)
    for m in rows:
        vr = f"~{m['q4_vram_gb_est']} GB" if m.get("q4_vram_gb_est") else "—"
        print(f"{m['id'][:49]:<50} {m['downloads']:>11,} {m['likes']:>7,} {vr:>9}")
    return 0


def cmd_vram(args: argparse.Namespace) -> int:
    res = estimate_vram_gb(
        params_b=args.params,
        quant=args.quant,
        context_len=args.context,
        kv_quant=args.kv_quant,
        n_layers=args.layers,
        n_kv_heads=args.kv_heads,
        head_dim=args.head_dim,
    )
    llama_cmd = (
        f"llama-server -m model-{res['quant']}.gguf -c {res['context_length']} "
        f"--cache-type-k {args.kv_quant.lower()} --cache-type-v {args.kv_quant.lower()}"
    )
    res["llama_server_command"] = llama_cmd
    if args.json:
        return emit_json(res)
    print(f"Local LLM VRAM Tahmini ({res['params_b']}B | {res['quant']} | {res['context_length']:,} ctx | KV: {res['kv_quant']})")
    print(f"  Ağırlık VRAM:   {res['weight_vram_gb']:.2f} GB ({res['bpw']} bpw)")
    print(f"  KV Cache VRAM:  {res['kv_cache_vram_gb']:.2f} GB ({res['n_layers']} katman, {res['n_kv_heads']} KV head, {res['head_dim']} dim)")
    print(f"  Runtime Buffer: {res['runtime_buffer_gb']:.2f} GB")
    print(f"  TOPLAM:         {res['total_vram_gb']:.2f} GB  -> Önerilen sınıf: {res['recommended_tier']}")
    print(f"\nÖrnek komut:\n  {llama_cmd}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    snap_dir = DATA_DIR / "snapshots"

    def _safe_load(p: Path) -> dict[str, Any]:
        if not p.exists():
            return {}
        return json.loads(p.read_text(encoding="utf-8"))

    bench = _safe_load(DATA_DIR / "benchmarks.json")
    subs = _safe_load(DATA_DIR / "subscriptions.json")
    priv = _safe_load(DATA_DIR / "privacy_matrix.json")
    aggs = _safe_load(DATA_DIR / "aggregators.json")
    coding = _safe_load(DATA_DIR / "coding_tools.json")
    gw = _safe_load(DATA_DIR / "gateways_and_hosts.json")
    fapi = _safe_load(DATA_DIR / "free_apis.json")
    deals = _safe_load(DATA_DIR / "student_deals.json")
    stups = _safe_load(DATA_DIR / "startup_credits.json")
    loc = _safe_load(DATA_DIR / "local_llms.json")

    fx = _safe_load(snap_dir / "fx_rates.json")
    orm = _safe_load(snap_dir / "latest_models.json")
    zdr = _safe_load(snap_dir / "zdr_endpoints.json")
    provs = _safe_load(snap_dir / "provider_jurisdictions.json")
    mdev = _safe_load(snap_dir / "models_dev_catalog.json")
    ll = _safe_load(snap_dir / "litellm_pricing.json")
    hf = _safe_load(snap_dir / "hf_local_models.json")

    summary = {
        "curated": {
            "benchmarks": len(bench.get("models", [])),
            "subscriptions": len(subs.get("subscriptions", [])),
            "privacy_services": len(priv.get("services", [])),
            "aggregators": len(aggs.get("aggregators", [])),
            "coding_tools_global": len(coding.get("global_coding_tools", [])),
            "coding_plans_china": len(coding.get("china_coding_plans", [])),
            "gateways": len(gw.get("gateways", [])),
            "open_weight_hosts": len(gw.get("open_weight_hosts", [])),
            "free_apis": len(fapi.get("free_apis", [])),
            "student_deals_active": len(deals.get("active_deals", [])),
            "student_deals_expired_or_trap": len(deals.get("expired_or_trap_deals", [])),
            "startup_credits": len(stups.get("programs", [])),
            "local_engines": len(loc.get("engines", [])),
            "local_hardware_tiers": len(loc.get("hardware_tiers", [])),
        },
        "live_snapshots": {
            "fx_date": fx.get("date"),
            "fx_usd_try": fx.get("usd_try"),
            "openrouter_models": orm.get("total_models", 0),
            "openrouter_free": orm.get("free_models_count", 0),
            "openrouter_open_weight": orm.get("open_weight_count", 0),
            "openrouter_zdr_covered": orm.get("zdr_covered_models_count", 0),
            "zdr_endpoints": zdr.get("total_endpoints", 0),
            "zdr_capable_providers": provs.get("zdr_capable_providers", 0),
            "providers_total": provs.get("total_providers", 0),
            "models_dev_providers": mdev.get("total_providers", 0),
            "models_dev_models": mdev.get("total_models", 0),
            "litellm_entries": (ll.get("summary") or {}).get("total_entries", 0),
            "litellm_cache_models": (ll.get("summary") or {}).get("cache_read_count", 0),
            "litellm_batch_models": (ll.get("summary") or {}).get("batch_pricing_count", 0),
            "litellm_deprecations": (ll.get("summary") or {}).get("deprecation_count", 0),
            "hf_gguf_top": len(hf.get("gguf_top", [])),
            "hf_trending_llm": len(hf.get("trending_llm", [])),
            "hf_trending_vlm": len(hf.get("trending_vlm", [])),
        },
    }
    if args.json:
        return emit_json(summary)
    print("ai-fp-radar Veri Envanteri")
    print("\n[Küratörlü Veri Setleri (data/*.json)]")
    for k, v in summary["curated"].items():
        print(f"  {k:<30}: {v}")
    print("\n[Canlı Snapshot Kaynakları (data/snapshots/*.json)]")
    for k, v in summary["live_snapshots"].items():
        print(f"  {k:<30}: {v}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fp_cli",
        description="ai-fp-radar: Yapay zekâ F/P, Türkiye arbitrajı, maliyet simülasyonu, ZDR, multimodal ve yerel LLM sorgu aracı.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_bench = sub.add_parser("benchmarks", help="Görev başı maliyet, Pareto ve F/P skor tablosu")
    p_bench.add_argument("--sort", choices=["fp", "quality", "cost"], default="fp")
    p_bench.add_argument("--limit", type=int, default=15)
    p_bench.add_argument("--min-aa", type=float, default=0.0, help="Minimum AA kalite puanı")
    p_bench.add_argument("--provider", type=str, default="", help="Sağlayıcı filtresi")
    p_bench.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_bench.set_defaults(func=cmd_benchmarks)

    p_arb = sub.add_parser("arbitrage", help="Türkiye Web (+%20 KDV) vs TR mağaza TL arbitrajı")
    p_arb.add_argument("--fx", type=float, default=None, help="Özel USD/TRY kuru")
    p_arb.add_argument("--spread", type=float, default=0.0, help="Kredi kartı döviz makası (%)")
    p_arb.add_argument("--no-vat", action="store_true", help="Web fiyatına %20 KDV ekleme")
    p_arb.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_arb.set_defaults(func=cmd_arbitrage)

    p_dl = sub.add_parser("deadlines", help="Yaklaşan öğrenci kampanyası ve fiyat değişiklikleri")
    p_dl.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_dl.set_defaults(func=cmd_deadlines)

    p_priv = sub.add_parser("privacy", help="Gizlilik, yargı bölgesi, disk KV cache ve ZDR matrisi")
    p_priv.add_argument("--query", type=str, default="", help="Sağlayıcı adına göre filtrele")
    p_priv.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_priv.set_defaults(func=cmd_privacy)

    p_loc = sub.add_parser("local", help="VRAM/RAM kapasitesine göre yerel Ollama model önerisi")
    p_loc.add_argument("--vram", type=int, default=16, help="Kullanılabilir VRAM/RAM (GB)")
    p_loc.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_loc.set_defaults(func=cmd_local)

    p_est = sub.add_parser("estimate", help="Aylık API token maliyeti ve prompt cache simülasyonu")
    p_est.add_argument("--requests", type=int, default=1000)
    p_est.add_argument("--in-tokens", type=int, default=4000)
    p_est.add_argument("--out-tokens", type=int, default=1000)
    p_est.add_argument("--cache-hit", type=float, default=0.7)
    p_est.add_argument("--cache-discount", type=float, default=0.9)
    p_est.add_argument("--batch", action="store_true", help="%50 Batch API indirimi uygula")
    p_est.add_argument("--fx", type=float, default=None)
    p_est.add_argument("--limit", type=int, default=10)
    p_est.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_est.set_defaults(func=cmd_estimate)

    p_pb = sub.add_parser("playbook", help="Bütçe, profil ve gizlilik ihtiyacına göre stack önerisi")
    p_pb.add_argument("--budget", choices=["0", "1000", "30", "100"], default="0")
    p_pb.add_argument("--profile", choices=["student", "indie", "startup"], default="indie")
    p_pb.add_argument("--strict-privacy", action="store_true")
    p_pb.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_pb.set_defaults(func=cmd_playbook)

    p_or = sub.add_parser("openrouter", help="Canlı OpenRouter model snapshot'ında arama yap")
    p_or.add_argument("--free", action="store_true")
    p_or.add_argument("--zdr-only", action="store_true")
    p_or.add_argument("--open-weight", action="store_true")
    p_or.add_argument("--reasoning", action="store_true")
    p_or.add_argument("--tools", action="store_true")
    p_or.add_argument("--query", type=str, default="")
    p_or.add_argument("--max-out", type=float, default=None)
    p_or.add_argument("--min-context", type=int, default=0)
    p_or.add_argument("--limit", type=int, default=15)
    p_or.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_or.set_defaults(func=cmd_openrouter)

    p_deals = sub.add_parser("deals", help="Aktif öğrenci fırsatlarını ve tuzakları listele")
    p_deals.add_argument("--tr-only", action="store_true")
    p_deals.add_argument("--include-traps", action="store_true")
    p_deals.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_deals.set_defaults(func=cmd_deals)

    p_fx = sub.add_parser("fx", help="Resmî TCMB döviz kurlarını görüntüle")
    p_fx.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_fx.set_defaults(func=cmd_fx)

    p_zdr = sub.add_parser("zdr", help="Canlı ZDR endpoint ve yargı bölgesi sorgusu")
    p_zdr.add_argument("--hq", type=str, default="", help="US, EU/EEA, CN veya ülke kodu")
    p_zdr.add_argument("--provider", type=str, default="")
    p_zdr.add_argument("--model", type=str, default="")
    p_zdr.add_argument("--max-out", type=float, default=None)
    p_zdr.add_argument("--limit", type=int, default=20)
    p_zdr.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_zdr.set_defaults(func=cmd_zdr)

    p_cat = sub.add_parser("catalog", help="LiteLLM cache/batch/multimodal ve models.dev indeksi")
    p_cat.add_argument(
        "--mode",
        choices=[
            "cache_batch",
            "embedding",
            "image_generation",
            "video_generation",
            "audio_transcription",
            "audio_speech",
            "realtime",
            "rerank",
            "deprecations",
            "providers",
        ],
        default="cache_batch",
    )
    p_cat.add_argument("--provider", type=str, default="")
    p_cat.add_argument("--query", type=str, default="")
    p_cat.add_argument("--limit", type=int, default=20)
    p_cat.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_cat.set_defaults(func=cmd_catalog)

    p_hf = sub.add_parser("hf", help="Hugging Face popüler GGUF ve trend açık LLM/VLM listesi")
    p_hf.add_argument("--category", choices=["gguf_top", "trending_llm", "trending_vlm"], default="gguf_top")
    p_hf.add_argument("--max-vram", type=float, default=None)
    p_hf.add_argument("--query", type=str, default="")
    p_hf.add_argument("--limit", type=int, default=20)
    p_hf.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_hf.set_defaults(func=cmd_hf)

    p_vram = sub.add_parser("vram", help="GGUF ağırlık + KV cache VRAM hesaplayıcısı")
    p_vram.add_argument("--params", type=float, required=True, help="Parametre sayısı (milyar)")
    p_vram.add_argument("--quant", choices=["q4_k_m", "q4_0", "q5_k_m", "q6_k", "q8_0", "fp16"], default="q4_k_m")
    p_vram.add_argument("--context", type=int, default=8192)
    p_vram.add_argument("--kv-quant", choices=["fp16", "q8_0", "q4_0"], default="q8_0")
    p_vram.add_argument("--layers", type=int, default=None)
    p_vram.add_argument("--kv-heads", type=int, default=None)
    p_vram.add_argument("--head-dim", type=int, default=128)
    p_vram.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_vram.set_defaults(func=cmd_vram)

    p_stats = sub.add_parser("stats", help="Tüm küratörlü ve canlı veri setlerinin özet sayımları")
    p_stats.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_stats.set_defaults(func=cmd_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
