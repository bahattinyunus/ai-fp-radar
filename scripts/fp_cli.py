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
except ModuleNotFoundError:  # pragma: no cover - direct `python scripts/fp_cli.py` invocation
    from build_dashboard_data import compute_pareto_flags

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

        web_try = round(web_usd * fx) if web_usd is not None else None
        local_try = s.get("tr_store_or_local_try")
        local_name = s.get("local_channel_name") or "TR Mağaza"

        break_even_fx = None
        if (
            isinstance(s.get("us_web_usd"), (int, float))
            and s["us_web_usd"] > 0
            and isinstance(local_try, (int, float))
            and local_try > 0
        ):
            break_even_fx = round(local_try / (s["us_web_usd"] * vat_mult), 2)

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
        return emit_json({"fx": fx, "vat_rate": vat, "subscriptions": items})

    print(f"Türkiye Kanal Arbitrajı (Kur: 1 USD = {fx:.2f} TL | KDV: %{int(vat * 100)})")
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
        cached_usd = total_in_m * eff_in_p + total_out_m * out_p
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
                "fx": fx,
                "estimates": rows,
            }
        )

    print(
        f"Aylık API Maliyet Simülasyonu: {args.requests:,} istek · "
        f"{args.in_tokens:,} in / {args.out_tokens:,} out · "
        f"%{int(args.cache_hit * 100)} cache hit · 1 USD = {fx:.2f} TL"
    )
    print(f"{'Model':<28} {'AA':>4} {'Cache\'siz':>11} {'Cache\'li':>11} {'TL':>11} {'Tasarruf':>9}")
    print("-" * 80)
    for r in rows:
        tag = "*" if r["uses_official_cache_price"] else ""
        print(
            f"{r['model'] + tag:<28} {r['aa_index']:>4} "
            f"${r['uncached_usd']:>10.2f} ${r['cached_usd']:>10.2f} "
            f"₺{r['cached_try']:>10.2f} %{r['savings_pct']:>7.1f}"
        )
    print(f"\n* Resmî cache hit fiyatı (DeepSeek: $0,003/M). Diğerleri %{int(args.cache_discount * 100)} cache indirimi varsayımı.")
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fp_cli",
        description="ai-fp-radar: Yapay zekâ F/P, Türkiye arbitrajı, maliyet simülasyonu ve gizlilik sorgu aracı.",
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

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
