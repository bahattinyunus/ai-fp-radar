"""Fetch public LLM pricing from OpenRouter and generate enriched snapshot, history, and diff."""

from __future__ import annotations

import json
import statistics
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

API_URL = "https://openrouter.ai/api/v1/models"
OUT_PATH = Path("data/snapshots/latest_models.json")
DIFF_PATH = Path("data/snapshots/last_diff.md")
HISTORY_PATH = Path("data/snapshots/price_history.json")
ZDR_PATH = Path("data/snapshots/zdr_endpoints.json")
MAX_HISTORY_POINTS = 120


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
    """Normalize OpenRouter /models response payload into sorted enriched radar entries."""
    models: list[dict[str, Any]] = []
    for item in payload.get("data", []):
        mid = item.get("id") or ""
        p = item.get("pricing") or {}
        arch = item.get("architecture") or {}
        top_p = item.get("top_provider") or {}
        supported = set(item.get("supported_parameters") or [])

        in_pm = per_million(p.get("prompt"))
        out_pm = per_million(p.get("completion"))
        is_dynamic = in_pm is None or out_pm is None
        is_free = (not is_dynamic) and in_pm == 0.0 and out_pm == 0.0
        provider_slug = mid.split("/")[0] if "/" in mid else ""

        models.append(
            {
                "id": item.get("id"),
                "name": item.get("name"),
                "provider_slug": provider_slug,
                "context_length": item.get("context_length"),
                "max_completion_tokens": top_p.get("max_completion_tokens"),
                "is_moderated": top_p.get("is_moderated"),
                "input_per_1m_usd": in_pm,
                "output_per_1m_usd": out_pm,
                "cache_read_per_1m_usd": per_million(p.get("input_cache_read")),
                "cache_write_per_1m_usd": per_million(p.get("input_cache_write")),
                "is_free": is_free,
                "is_dynamic": is_dynamic,
                "is_open_weight": bool(item.get("is_open_weight")),
                "hugging_face_id": item.get("hugging_face_id"),
                "created": item.get("created"),
                "modality": arch.get("modality"),
                "input_modalities": arch.get("input_modalities") or [],
                "output_modalities": arch.get("output_modalities") or [],
                "supports_tools": "tools" in supported,
                "supports_reasoning": bool({"reasoning", "include_reasoning"} & supported),
                "supports_structured_outputs": "structured_outputs" in supported,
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


def annotate_zdr_coverage(models: list[dict[str, Any]], zdr_path: Path = ZDR_PATH) -> int:
    """Attach zdr_endpoint_count and zdr_providers to each OpenRouter model using zdr_endpoints.json."""
    if not zdr_path.exists():
        return 0
    try:
        zdr_data = json.loads(zdr_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return 0

    by_model: dict[str, list[str]] = {}
    for ep in zdr_data.get("endpoints", []):
        mid = ep.get("model_id")
        if not mid:
            continue
        by_model.setdefault(mid, []).append(ep.get("provider_name") or "Unknown")

    covered = 0
    for m in models:
        provs = by_model.get(m.get("id") or "", [])
        m["zdr_endpoint_count"] = len(provs)
        m["zdr_providers"] = sorted(set(provs))
        if provs:
            covered += 1
    return covered


def append_price_history(
    models: list[dict[str, Any]],
    changes_count: int,
    zdr_covered_count: int,
    today_iso: str,
    history_path: Path = HISTORY_PATH,
) -> list[dict[str, Any]]:
    prev: list[dict[str, Any]] = []
    if history_path.exists():
        try:
            prev = json.loads(history_path.read_text(encoding="utf-8")).get("history") or []
        except json.JSONDecodeError:
            prev = []

    paid_in = [
        m["input_per_1m_usd"]
        for m in models
        if not m["is_free"] and not m["is_dynamic"] and m["input_per_1m_usd"] is not None
    ]
    paid_out = [
        m["output_per_1m_usd"]
        for m in models
        if not m["is_free"] and not m["is_dynamic"] and m["output_per_1m_usd"] is not None
    ]

    entry = {
        "date": today_iso,
        "total_models": len(models),
        "free_models_count": sum(1 for m in models if m["is_free"]),
        "open_weight_count": sum(1 for m in models if m.get("is_open_weight")),
        "zdr_covered_models_count": zdr_covered_count,
        "changes_count": changes_count,
        "median_input_per_1m_usd": round(statistics.median(paid_in), 4) if paid_in else None,
        "median_output_per_1m_usd": round(statistics.median(paid_out), 4) if paid_out else None,
    }

    by_date = {h["date"]: h for h in prev if isinstance(h, dict) and h.get("date")}
    by_date[today_iso] = entry
    ordered = sorted(by_date.values(), key=lambda x: x["date"])[-MAX_HISTORY_POINTS:]

    history_path.parent.mkdir(parents=True, exist_ok=True)
    history_path.write_text(
        json.dumps(
            {
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "points_count": len(ordered),
                "history": ordered,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return ordered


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
    zdr_covered_count = annotate_zdr_coverage(models, ZDR_PATH)
    changes = compute_diff(prev, models)

    free_count = sum(1 for m in models if m["is_free"])
    dynamic_count = sum(1 for m in models if m["is_dynamic"])
    open_weight_count = sum(1 for m in models if m.get("is_open_weight"))
    cache_pricing_count = sum(1 for m in models if m.get("cache_read_per_1m_usd") is not None)
    reasoning_models_count = sum(1 for m in models if m.get("supports_reasoning"))
    today_iso = datetime.now(timezone.utc).date().isoformat()

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(
            {
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "source_url": API_URL,
                "total_models": len(models),
                "free_models_count": free_count,
                "dynamic_models_count": dynamic_count,
                "open_weight_count": open_weight_count,
                "cache_pricing_count": cache_pricing_count,
                "reasoning_models_count": reasoning_models_count,
                "zdr_covered_models_count": zdr_covered_count,
                "models": models,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    append_price_history(models, len(changes), zdr_covered_count, today_iso, HISTORY_PATH)
    DIFF_PATH.write_text(
        f"# Fiyat Değişiklikleri ({today_iso})\n\n"
        + ("\n".join(changes[:120]) + "\n" if changes else "Değişiklik yok.\n"),
        encoding="utf-8",
    )
    print(
        f"Güncellendi: {len(models)} model "
        f"({free_count} ücretsiz, {open_weight_count} açık ağırlık, "
        f"{zdr_covered_count} ZDR kapsamlı, {cache_pricing_count} cache fiyatlı, "
        f"{dynamic_count} dinamik) | {len(changes)} değişiklik"
    )


if __name__ == "__main__":
    main()
