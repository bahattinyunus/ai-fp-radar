"""Command-line interface for querying ai-fp-radar datasets."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

DATA_DIR = Path("data")


def load_json(name: str, data_dir: Path = DATA_DIR) -> dict[str, Any]:
    return json.loads((data_dir / name).read_text(encoding="utf-8"))


def cmd_benchmarks(args: argparse.Namespace) -> int:
    data = load_json("benchmarks.json")
    rows = []
    for m in data["models"]:
        fp = round(m["aa_index"] / m["cost_per_task_usd"], 2)
        rows.append({**m, "fp_score": fp})

    if args.sort == "quality":
        rows.sort(key=lambda r: r["aa_index"], reverse=True)
    elif args.sort == "cost":
        rows.sort(key=lambda r: r["cost_per_task_usd"])
    else:
        rows.sort(key=lambda r: r["fp_score"], reverse=True)

    print(f"{'Model':<28} {'AA':>4} {'$/Task':>8} {'F/P Skor':>9} {'Girdi/Çıktı ($/1M)':>20}")
    print("-" * 74)
    for r in rows[: args.limit]:
        if r.get("input_per_1m_usd") is not None:
            io = f"${r['input_per_1m_usd']:.2f} / ${r['output_per_1m_usd']:.2f}"
        else:
            io = "Açık / Özel"
        print(
            f"{r['model']:<28} {r['aa_index']:>4} ${r['cost_per_task_usd']:>7.4f} "
            f"{r['fp_score']:>9.2f} {io:>20}"
        )
    return 0


def cmd_arbitrage(args: argparse.Namespace) -> int:
    data = load_json("subscriptions.json")
    fx = args.fx if args.fx is not None else data["reference_fx"]["rate"]
    vat = data["reference_fx"]["tr_vat_rate"]

    print(f"Türkiye Kanal Arbitrajı (Kur: 1 USD = {fx:.2f} TL | KDV: %{int(vat * 100)})")
    print(f"{'Plan':<32} {'Web TR (TL)':>12} {'TR Mağaza':>12} {'Fark / Avantaj'}")
    print("-" * 82)

    for s in data["subscriptions"]:
        web_usd = s.get("tr_web_with_vat_usd")
        if web_usd is None and s.get("us_web_usd") is not None:
            web_usd = s["us_web_usd"] * (1 + vat)
        web_try = round(web_usd * fx) if web_usd is not None else None
        local_try = s.get("tr_store_or_local_try")

        web_str = f"₺{web_try:,.0f}" if web_try is not None else "—"
        local_str = f"₺{local_try:,.2f}" if local_try is not None else "—"

        if web_try is not None and local_try is not None:
            diff = web_try - local_try
            if diff > 0:
                adv = f"App Store ~₺{diff:,.0f} ucuz"
            elif diff < 0:
                adv = f"Web ~₺{abs(diff):,.0f} ucuz"
            else:
                adv = "Eşit"
        else:
            adv = s.get("cheaper_channel", "")

        print(f"{s['plan']:<32} {web_str:>12} {local_str:>12} {adv}")
    return 0


def cmd_deadlines(_args: argparse.Namespace) -> int:
    data = load_json("student_deals.json")
    today = datetime.now(timezone.utc).date()
    print(f"Tarih: {today.isoformat()} — Yaklaşan Öğrenci & Fiyat Tarihleri\n")
    found = False
    for deal in data.get("active_deals", []):
        dl_raw = deal.get("deadline")
        if not dl_raw:
            continue
        found = True
        dl = date.fromisoformat(dl_raw)
        delta = (dl - today).days
        status = f"{delta} gün kaldı" if delta >= 0 else f"SÜRESİ DOLDU ({abs(delta)} gün önce)"
        print(f"- [ÖĞRENCİ] {deal['program']}: {dl_raw} ({status})")

    for ev in data.get("critical_price_events", []):
        ev_date = date.fromisoformat(ev["date"])
        delta = (ev_date - today).days
        found = True
        status = f"{delta} gün kaldı" if delta >= 0 else f"GEÇTİ ({abs(delta)} gün önce)"
        print(f"- [FİYAT]   {ev['event']}: {ev['date']} ({status})")

    if not found:
        print("Kayıtlı son tarih bulunamadı.")
    return 0


def cmd_privacy(args: argparse.Namespace) -> int:
    data = load_json("privacy_matrix.json")
    query = (args.query or "").lower()
    print(f"Altın Kural: {data['golden_rule']}\n")
    for item in data["services"]:
        if query and query not in item["service"].lower():
            continue
        print(f"• {item['service']} [{item['jurisdiction']}]")
        print(f"  Risk/Eğitim: {item['default_training_or_risk']}")
        print(f"  ZDR İstisna: {item['zdr_exceptions']}")
        print(f"  Önlem:       {item['mitigation']}\n")
    return 0


def cmd_local(args: argparse.Namespace) -> int:
    data = load_json("local_llms.json")
    vram = args.vram
    print(f"Yerel LLM Önerileri (Hedef Bellek: ≤{vram} GB)\n")
    matched = [t for t in data["hardware_tiers"] if t["min_memory_gb"] <= vram]
    if not matched:
        print("Bu bellek düzeyi için kayıtlı tier yok (en düşük: 8 GB).")
        return 0
    for tier in matched:
        print(f"[{tier['tier_label']}]")
        for m in tier["models"]:
            print(f"  - ollama run {m['ollama_tag']:<24} ({m['size_gb']} GB) — {m['use_case']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fp_cli",
        description="ai-fp-radar: Yapay zekâ F/P, Türkiye arbitrajı, gizlilik ve yerel LLM sorgu aracı.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_bench = sub.add_parser("benchmarks", help="Görev başı maliyet ve F/P skor tablosu")
    p_bench.add_argument("--sort", choices=["fp", "quality", "cost"], default="fp")
    p_bench.add_argument("--limit", type=int, default=15)
    p_bench.set_defaults(func=cmd_benchmarks)

    p_arb = sub.add_parser("arbitrage", help="Türkiye Web (+%20 KDV) vs App Store TL arbitrajı")
    p_arb.add_argument("--fx", type=float, default=None, help="Özel USD/TRY kuru (varsayılan: veri dosyası)")
    p_arb.set_defaults(func=cmd_arbitrage)

    p_dl = sub.add_parser("deadlines", help="Yaklaşan öğrenci kampanyası ve fiyat değişiklikleri")
    p_dl.set_defaults(func=cmd_deadlines)

    p_priv = sub.add_parser("privacy", help="Gizlilik, yargı bölgesi ve ZDR istisna matrisi")
    p_priv.add_argument("--query", type=str, default="", help="Sağlayıcı adına göre filtrele")
    p_priv.set_defaults(func=cmd_privacy)

    p_loc = sub.add_parser("local", help="VRAM/RAM kapasitesine göre yerel Ollama model önerisi")
    p_loc.add_argument("--vram", type=int, default=16, help="Kullanılabilir VRAM/RAM (GB)")
    p_loc.set_defaults(func=cmd_local)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
