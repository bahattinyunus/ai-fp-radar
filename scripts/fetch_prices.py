"""Fetch public LLM pricing from OpenRouter and generate snapshot + diff."""

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://openrouter.ai/api/v1/models"
OUT_PATH = Path("data/snapshots/latest_models.json")
DIFF_PATH = Path("data/snapshots/last_diff.md")


def per_million(val: str | None) -> float:
    try:
        return round(float(val or 0) * 1_000_000, 4)
    except (ValueError, TypeError):
        return 0.0


def main() -> None:
    prev: dict[str, dict] = {}
    if OUT_PATH.exists():
        old_data = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        prev = {m["id"]: m for m in old_data.get("models", [])}

    req = urllib.request.Request(API_URL, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    models = []
    changes = []
    for item in payload.get("data", []):
        p = item.get("pricing") or {}
        mid = item.get("id")
        in_pm = per_million(p.get("prompt"))
        out_pm = per_million(p.get("completion"))
        entry = {
            "id": mid,
            "name": item.get("name"),
            "context_length": item.get("context_length"),
            "input_per_1m_usd": in_pm,
            "output_per_1m_usd": out_pm,
            "is_free": in_pm == 0.0 and out_pm == 0.0,
        }
        models.append(entry)
        if mid in prev:
            old = prev[mid]
            if old["input_per_1m_usd"] != in_pm or old["output_per_1m_usd"] != out_pm:
                changes.append(
                    f"- `{mid}`: ${old['input_per_1m_usd']}/${old['output_per_1m_usd']} -> ${in_pm}/${out_pm}"
                )
        else:
            changes.append(f"- YENI `{mid}`: ${in_pm}/${out_pm}")

    models.sort(
        key=lambda m: (
            not m["is_free"],
            m["input_per_1m_usd"] + m["output_per_1m_usd"],
            m["id"] or "",
        )
    )
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(
            {
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "total_models": len(models),
                "free_models_count": sum(1 for m in models if m["is_free"]),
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
        f"({sum(1 for m in models if m['is_free'])} ücretsiz) | {len(changes)} değişiklik"
    )


if __name__ == "__main__":
    main()
