"""Check upcoming and expired campaign deadlines in data/student_deals.json."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

DEALS_PATH = Path("data/student_deals.json")
LITELLM_PATH = Path("data/snapshots/litellm_pricing.json")
REPORT_PATH = Path("data/snapshots/deadlines_report.md")
URGENT_DAYS = 30
DEPRECATION_WINDOW_DAYS = 90


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def analyze_deadlines(
    data: dict[str, Any],
    today: date,
    urgent_days: int = URGENT_DAYS,
) -> dict[str, list[str]]:
    """Classify active student deals and price events into expired, urgent, and upcoming."""
    expired: list[str] = []
    urgent: list[str] = []
    upcoming: list[str] = []

    for deal in data.get("active_deals", []):
        dl = parse_iso_date(deal.get("deadline"))
        if not dl:
            continue
        delta = (dl - today).days
        name = deal.get("program", deal.get("id", "Bilinmeyen"))
        if delta < 0:
            expired.append(
                f"- **SÜRESİ DOLDU ({abs(delta)} gün önce):** {name} (`{dl.isoformat()}`) "
                "-> `expired_or_trap_deals` listesine taşıyın."
            )
        elif delta <= urgent_days:
            urgent.append(
                f"- **ACİL ({delta} gün kaldı):** {name} (Son tarih: `{dl.isoformat()}`)"
            )
        else:
            upcoming.append(
                f"- **YAKLAŞAN ({delta} gün kaldı):** {name} (Son tarih: `{dl.isoformat()}`)"
            )

    for event in data.get("critical_price_events", []):
        ev_date = parse_iso_date(event.get("date"))
        if not ev_date:
            continue
        delta = (ev_date - today).days
        title = event.get("event", event.get("id", "Etkinlik"))
        if delta < 0:
            expired.append(f"- **GEÇTİ ({abs(delta)} gün önce):** {title} (`{ev_date.isoformat()}`)")
        elif delta <= urgent_days:
            urgent.append(
                f"- **KRİTİK FİYAT DEĞİŞİKLİĞİ ({delta} gün kaldı):** {title} (`{ev_date.isoformat()}`)"
            )
        else:
            upcoming.append(
                f"- **PLANLI ({delta} gün kaldı):** {title} (`{ev_date.isoformat()}`)"
            )

    return {"expired": expired, "urgent": urgent, "upcoming": upcoming}


def analyze_model_deprecations(
    litellm_data: dict[str, Any],
    today: date,
    window_days: int = DEPRECATION_WINDOW_DAYS,
) -> list[str]:
    """Return markdown lines for upcoming LiteLLM model deprecations within window_days."""
    lines: list[str] = []
    for dep in litellm_data.get("deprecations", []):
        dep_date = parse_iso_date(dep.get("deprecation_date"))
        if not dep_date:
            continue
        delta = (dep_date - today).days
        if 0 <= delta <= window_days:
            succ = f" → Halef: `{dep['successor_model']}`" if dep.get("successor_model") else ""
            lines.append(
                f"- **EMEKLİLİK ({delta} gün kaldı):** `{dep['model']}` "
                f"({dep.get('provider', '—')}, `{dep_date.isoformat()}`){succ}"
            )
    return lines


def main() -> None:
    if not DEALS_PATH.exists():
        raise FileNotFoundError(f"Bulunamadı: {DEALS_PATH}")

    data = json.loads(DEALS_PATH.read_text(encoding="utf-8"))
    today = datetime.now(timezone.utc).date()
    result = analyze_deadlines(data, today, URGENT_DAYS)
    expired, urgent, upcoming = result["expired"], result["urgent"], result["upcoming"]

    dep_lines: list[str] = []
    if LITELLM_PATH.exists():
        try:
            litellm_data = json.loads(LITELLM_PATH.read_text(encoding="utf-8"))
            dep_lines = analyze_model_deprecations(litellm_data, today, DEPRECATION_WINDOW_DAYS)
        except json.JSONDecodeError:
            dep_lines = []

    lines = [
        f"# Kampanya & Fiyat Son Tarih Raporu ({today.isoformat()})",
        "",
        "## Süresi Dolmuş (Taşınması Gerekenler)",
        *(expired if expired else ["- Yok."]),
        "",
        f"## Acil (≤{URGENT_DAYS} Gün)",
        *(urgent if urgent else ["- Yok."]),
        "",
        "## Diğer Planlı Tarihler",
        *(upcoming if upcoming else ["- Yok."]),
        "",
        f"## Yaklaşan Model Emeklilikleri (LiteLLM Deprecations, ≤{DEPRECATION_WINDOW_DAYS} Gün)",
        *(dep_lines[:40] if dep_lines else ["- Yok."]),
        "",
    ]

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Son tarih kontrolü tamamlandı ({today.isoformat()}): "
        f"{len(expired)} geçmiş, {len(urgent)} acil, {len(upcoming)} planlı, "
        f"{len(dep_lines)} yaklaşan model emekliliği."
    )


if __name__ == "__main__":
    main()
