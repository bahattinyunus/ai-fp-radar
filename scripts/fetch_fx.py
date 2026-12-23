"""Fetch official TCMB FX rates (USD/EUR/GBP -> TRY) with Frankfurter and open.er-api fallbacks."""

from __future__ import annotations

import argparse
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TCMB_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"
FRANKFURTER_URL = "https://api.frankfurter.app/latest?from=USD&to=TRY,EUR,GBP"
ER_API_URL = "https://open.er-api.com/v6/latest/USD"

OUT_PATH = Path("data/snapshots/fx_rates.json")
SUBS_PATH = Path("data/subscriptions.json")
TARGET_CODES = ("USD", "EUR", "GBP")
MAX_HISTORY_DAYS = 90


def _to_float(val: Any) -> float | None:
    if val is None:
        return None
    text = str(val).strip().replace(",", ".")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_tcmb_xml(xml_bytes: bytes) -> dict[str, Any]:
    """Parse official TCMB today.xml into normalized FX snapshot dictionary."""
    root = ET.fromstring(xml_bytes)
    date_attr = root.attrib.get("Date") or ""
    tarih_attr = root.attrib.get("Tarih") or ""
    bulletin_no = root.attrib.get("Bulten_No") or ""

    iso_date = None
    if "/" in date_attr:
        parts = date_attr.split("/")
        if len(parts) == 3:
            mm, dd, yyyy = parts
            iso_date = f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
    elif "." in tarih_attr:
        parts = tarih_attr.split(".")
        if len(parts) == 3:
            dd, mm, yyyy = parts
            iso_date = f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
    if not iso_date:
        iso_date = datetime.now(timezone.utc).date().isoformat()

    rates: dict[str, dict[str, float | None]] = {}
    for cur in root.findall("Currency"):
        code = (cur.attrib.get("CurrencyCode") or "").upper()
        if code not in TARGET_CODES:
            continue
        unit = _to_float(cur.findtext("Unit")) or 1.0
        buying = _to_float(cur.findtext("ForexBuying"))
        selling = _to_float(cur.findtext("ForexSelling"))
        banknote_selling = _to_float(cur.findtext("BanknoteSelling"))
        rates[code] = {
            "forex_buying": round(buying / unit, 4) if buying is not None else None,
            "forex_selling": round(selling / unit, 4) if selling is not None else None,
            "banknote_selling": round(banknote_selling / unit, 4) if banknote_selling is not None else None,
        }

    usd_selling = (rates.get("USD") or {}).get("forex_selling")
    if not usd_selling or usd_selling <= 0:
        raise ValueError("TCMB XML içinde geçerli USD ForexSelling kuru bulunamadı.")

    return {
        "source": "TCMB (Türkiye Cumhuriyet Merkez Bankası)",
        "source_url": TCMB_URL,
        "date": iso_date,
        "bulletin_no": bulletin_no or None,
        "base": "TRY",
        "usd_try": usd_selling,
        "eur_try": (rates.get("EUR") or {}).get("forex_selling"),
        "gbp_try": (rates.get("GBP") or {}).get("forex_selling"),
        "rates": rates,
    }


def parse_frankfurter_json(payload: dict[str, Any]) -> dict[str, Any]:
    """Parse Frankfurter latest USD->TRY,EUR,GBP JSON as fallback."""
    r = payload.get("rates") or {}
    usd_try = _to_float(r.get("TRY"))
    if not usd_try or usd_try <= 0:
        raise ValueError("Frankfurter yanıtında geçerli TRY kuru yok.")
    usd_eur = _to_float(r.get("EUR"))
    usd_gbp = _to_float(r.get("GBP"))
    eur_try = round(usd_try / usd_eur, 4) if usd_eur and usd_eur > 0 else None
    gbp_try = round(usd_try / usd_gbp, 4) if usd_gbp and usd_gbp > 0 else None
    iso_date = payload.get("date") or datetime.now(timezone.utc).date().isoformat()
    return {
        "source": "Frankfurter (ECB reference)",
        "source_url": FRANKFURTER_URL,
        "date": iso_date,
        "bulletin_no": None,
        "base": "TRY",
        "usd_try": round(usd_try, 4),
        "eur_try": eur_try,
        "gbp_try": gbp_try,
        "rates": {
            "USD": {"forex_buying": None, "forex_selling": round(usd_try, 4), "banknote_selling": None},
            "EUR": {"forex_buying": None, "forex_selling": eur_try, "banknote_selling": None},
            "GBP": {"forex_buying": None, "forex_selling": gbp_try, "banknote_selling": None},
        },
    }


def parse_er_api_json(payload: dict[str, Any]) -> dict[str, Any]:
    """Parse open.er-api.com latest USD JSON as secondary fallback."""
    r = payload.get("rates") or {}
    usd_try = _to_float(r.get("TRY"))
    if not usd_try or usd_try <= 0:
        raise ValueError("open.er-api.com yanıtında geçerli TRY kuru yok.")
    usd_eur = _to_float(r.get("EUR"))
    usd_gbp = _to_float(r.get("GBP"))
    eur_try = round(usd_try / usd_eur, 4) if usd_eur and usd_eur > 0 else None
    gbp_try = round(usd_try / usd_gbp, 4) if usd_gbp and usd_gbp > 0 else None
    iso_date = datetime.now(timezone.utc).date().isoformat()
    return {
        "source": "ExchangeRate-API (open.er-api.com)",
        "source_url": ER_API_URL,
        "date": iso_date,
        "bulletin_no": None,
        "base": "TRY",
        "usd_try": round(usd_try, 4),
        "eur_try": eur_try,
        "gbp_try": gbp_try,
        "rates": {
            "USD": {"forex_buying": None, "forex_selling": round(usd_try, 4), "banknote_selling": None},
            "EUR": {"forex_buying": None, "forex_selling": eur_try, "banknote_selling": None},
            "GBP": {"forex_buying": None, "forex_selling": gbp_try, "banknote_selling": None},
        },
    }


def _http_get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_latest_fx() -> dict[str, Any]:
    errors: list[str] = []
    for label, fn in (
        ("TCMB", lambda: parse_tcmb_xml(_http_get(TCMB_URL))),
        ("Frankfurter", lambda: parse_frankfurter_json(json.loads(_http_get(FRANKFURTER_URL).decode("utf-8")))),
        ("ER-API", lambda: parse_er_api_json(json.loads(_http_get(ER_API_URL).decode("utf-8")))),
    ):
        try:
            return fn()
        except Exception as exc:  # pragma: no cover - network fallback
            errors.append(f"{label}: {exc}")
    raise RuntimeError("Hiçbir kur kaynağına ulaşılamadı -> " + " | ".join(errors))


def update_history(prev_history: list[dict[str, Any]], latest: dict[str, Any]) -> list[dict[str, Any]]:
    by_date: dict[str, dict[str, Any]] = {}
    for entry in prev_history:
        d = entry.get("date")
        if d:
            by_date[d] = entry
    by_date[latest["date"]] = {
        "date": latest["date"],
        "usd_try": latest["usd_try"],
        "eur_try": latest.get("eur_try"),
        "gbp_try": latest.get("gbp_try"),
        "source": latest["source"],
    }
    ordered = sorted(by_date.values(), key=lambda x: x["date"])
    return ordered[-MAX_HISTORY_DAYS:]


def update_subscriptions_fx(subs_path: Path, fx_snapshot: dict[str, Any]) -> None:
    """Update reference_fx and tr_web_approx_try inside data/subscriptions.json."""
    if not subs_path.exists():
        return
    data = json.loads(subs_path.read_text(encoding="utf-8"))
    rate = round(float(fx_snapshot["usd_try"]), 2)
    fx_date = fx_snapshot["date"]
    vat_rate = float((data.get("reference_fx") or {}).get("tr_vat_rate", 0.20))

    ref = data.setdefault("reference_fx", {})
    ref["pair"] = "USD/TRY"
    ref["rate"] = rate
    ref["date"] = fx_date
    ref["source"] = fx_snapshot["source"]
    ref["source_url"] = fx_snapshot["source_url"]
    if fx_snapshot.get("bulletin_no"):
        ref["bulletin_no"] = fx_snapshot["bulletin_no"]
    ref["tr_vat_rate"] = vat_rate

    today_iso = datetime.now(timezone.utc).date().isoformat()
    data["checked_at"] = today_iso

    for sub in data.get("subscriptions", []):
        if sub.get("plan") == "ChatGPT Go" and sub.get("tr_web_with_vat_usd") is not None:
            sub["tr_web_approx_try"] = round(float(sub["tr_web_with_vat_usd"]) * rate)
        elif sub.get("tr_web_with_vat_usd") is not None:
            sub["tr_web_approx_try"] = round(float(sub["tr_web_with_vat_usd"]) * rate)
        elif sub.get("us_web_usd") is not None and sub.get("tr_web_approx_try") is not None:
            sub["tr_web_approx_try"] = round(float(sub["us_web_usd"]) * (1.0 + vat_rate) * rate)

    subs_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch live USD/EUR/GBP -> TRY FX rates.")
    parser.add_argument(
        "--update-subscriptions",
        action="store_true",
        help="data/subscriptions.json içindeki reference_fx ve tr_web_approx_try alanlarını güncelle.",
    )
    args = parser.parse_args(argv)

    prev_history: list[dict[str, Any]] = []
    if OUT_PATH.exists():
        try:
            old = json.loads(OUT_PATH.read_text(encoding="utf-8"))
            prev_history = old.get("history") or []
        except json.JSONDecodeError:
            prev_history = []

    latest = fetch_latest_fx()
    history = update_history(prev_history, latest)

    snapshot = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source": latest["source"],
        "source_url": latest["source_url"],
        "date": latest["date"],
        "bulletin_no": latest.get("bulletin_no"),
        "base": latest["base"],
        "usd_try": latest["usd_try"],
        "eur_try": latest.get("eur_try"),
        "gbp_try": latest.get("gbp_try"),
        "rates": latest["rates"],
        "history": history,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.update_subscriptions:
        update_subscriptions_fx(SUBS_PATH, snapshot)

    print(
        f"Kur güncellendi ({snapshot['source']}, {snapshot['date']}): "
        f"USD={snapshot['usd_try']:.4f} | EUR={snapshot['eur_try']} | GBP={snapshot['gbp_try']} "
        f"| Geçmiş: {len(history)} gün"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
