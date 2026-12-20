"""Fetch public LLM pricing from OpenRouter and generate snapshot + diff."""

from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

API_URL = "https://openrouter.ai/api/v1/models"
OUT_PATH = Path("data/snapshots/latest_models.json")
DIFF_PATH = Path("data/snapshots/last_diff.md")


def per_million(val: Any) -> float | None:
    """Convert OpenRouter per-token price string to $/1M, returning None for dynamic/negative values."""
    if val is None or val == "":
        return None
    try:
        num = float(val)
    except (ValueError, TypeError):
        return None
    if num < 0:
        return None
    return round(num * 1_000_000, 4)


def fmt_price(in_pm: float | None, out_pm: float | None) -> str:
    if in_pm is None or out_pm is None:
        return "Dinamik/Dinamik"
    return f"${in_pm}/${out_pm}"


def normalize_models(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalize OpenRouter /models response payload into sorted radar entries."""
    models: list[dict[str, Any]] = []
    for item in payload.get("data", []):
        p = item.get("pricing") or {}
        in_pm = per_million(p.get("prompt"))
        out_pm = per_million(p.get("completion"))
        is_dynamic = in_pm is None or out_pm is None
        is_free = (not is_dynamic) and in_pm == 0.0 and out_pm == 0.0
        models.append(
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "context_length": item.get("context_length"),
                "input_per_1m_usd": in_pm,
                "output_per_1m_usd": out_pm,
                "is_free": is_free,
                "is_dynamic": is_dynamic,
            }
        )

    models.sort(
        key=lambda m: (
            not m["is_free"],
            m["is_dynamic"],
            (m["input_per_1m_usd"] or 0.0) + (m["output_per_1m_usd"] or 0.0),
            m["id"] or "",
        )
    )
    return models


def compute_diff(prev: dict[str, dict[str, Any]], models: list[dict[str, Any]]) -> list[str]:
    """Compute human-readable markdown diff lines between previous and current model lists."""
    changes: list[str] = []
    current_ids: set[str] = set()
    for m in models:
        mid = m.get("id")
        if not mid:
            continue
        current_ids.add(mid)
        in_pm = m.get("input_per_1m_usd")
        out_pm = m.get("output_per_1m_usd")
        if mid in prev:
            old = prev[mid]
            old_in = old.get("input_per_1m_usd")
            old_out = old.get("output_per_1m_usd")
            if old_in != in_pm or old_out != out_pm:
                changes.append(
                    f"- `{mid}`: {fmt_price(old_in, old_out)} -> {fmt_price(in_pm, out_pm)}"
                )
        else:
            changes.append(f"- YENI `{mid}`: {fmt_price(in_pm, out_pm)}")

    for mid in sorted(prev):
        if mid not in current_ids:
            old = prev[mid]
            changes.append(
                f"- KALDIRILDI `{mid}`: {fmt_price(old.get('input_per_1m_usd'), old.get('output_per_1m_usd'))}"
            )
    return changes


def main() -> None:
    prev: dict[str, dict[str, Any]] = {}
    if OUT_PATH.exists():
        old_data = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        prev = {m["id"]: m for m in old_data.get("models", []) if m.get("id")}

    req = urllib.request.Request(API_URL, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    models = normalize_models(payload)
    changes = compute_diff(prev, models)

    free_count = sum(1 for m in models if m["is_free"])
    dynamic_count = sum(1 for m in models if m["is_dynamic"])

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(
            {
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "total_models": len(models),
                "free_models_count": free_count,
                "dynamic_models_count": dynamic_count,
                "models": models,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    DIFF_PATH.write_text(
        f"# Fiyat Değişiklikleri ({datetime.now(timezone.utc).date()})\n\n"
        + ("\n".join(changes[:100]) + "\n" if changes else "Değişiklik yok.\n"),
        encoding="utf-8",
    )
    print(
        f"Güncellendi: {len(models)} model "
        f"({free_count} ücretsiz, {dynamic_count} dinamik) | {len(changes)} değişiklik"
    )


if __name__ == "__main__":
    main()
