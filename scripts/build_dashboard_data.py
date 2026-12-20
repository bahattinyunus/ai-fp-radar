"""Bundle all data/*.json datasets into docs/data/ for the static GitHub Pages dashboard."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATA_DIR = Path("data")
ASSETS_DIR = Path("assets")
DOCS_DATA_DIR = Path("docs/data")
DOCS_ASSETS_DIR = Path("docs/assets")
BUNDLE_JSON_PATH = DOCS_DATA_DIR / "radar-bundle.json"
BUNDLE_JS_PATH = DOCS_DATA_DIR / "radar-bundle.js"

DATASETS = {
    "benchmarks": "benchmarks.json",
    "subscriptions": "subscriptions.json",
    "aggregators": "aggregators.json",
    "coding_tools": "coding_tools.json",
    "gateways_and_hosts": "gateways_and_hosts.json",
    "free_apis": "free_apis.json",
    "privacy_matrix": "privacy_matrix.json",
    "student_deals": "student_deals.json",
    "startup_credits": "startup_credits.json",
    "local_llms": "local_llms.json",
}


def compute_pareto_flags(models: list[dict[str, Any]]) -> None:
    """Annotate each benchmark model in-place with fp_score and is_pareto_optimal."""
    for a in models:
        aa_a = a.get("aa_index")
        cost_a = a.get("cost_per_task_usd")
        if aa_a and cost_a and cost_a > 0:
            a["fp_score"] = round(aa_a / cost_a, 2)
        else:
            a["fp_score"] = None

        if not (isinstance(aa_a, (int, float)) and isinstance(cost_a, (int, float)) and cost_a > 0):
            a["is_pareto_optimal"] = False
            continue

        dominated = False
        for b in models:
            if b is a:
                continue
            aa_b = b.get("aa_index")
            cost_b = b.get("cost_per_task_usd")
            if not (isinstance(aa_b, (int, float)) and isinstance(cost_b, (int, float)) and cost_b > 0):
                continue
            if aa_b >= aa_a and cost_b <= cost_a and (aa_b > aa_a or cost_b < cost_a):
                dominated = True
                break
        a["is_pareto_optimal"] = not dominated


def sanitize_openrouter_models(models: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for m in models:
        in_p = m.get("input_per_1m_usd")
        out_p = m.get("output_per_1m_usd")
        if in_p is not None and in_p < 0:
            in_p = None
        if out_p is not None and out_p < 0:
            out_p = None
        is_dynamic = bool(m.get("is_dynamic")) or in_p is None or out_p is None
        is_free = (not is_dynamic) and in_p == 0.0 and out_p == 0.0
        cleaned.append(
            {
                "id": m.get("id"),
                "name": m.get("name"),
                "context_length": m.get("context_length"),
                "input_per_1m_usd": in_p,
                "output_per_1m_usd": out_p,
                "is_free": is_free,
                "is_dynamic": is_dynamic,
            }
        )
    return cleaned


def build_bundle(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    bundle: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "datasets": {},
        "snapshot_summary": None,
        "openrouter_models": [],
    }

    for key, filename in DATASETS.items():
        path = data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Veri dosyası bulunamadı: {path}")
        bundle["datasets"][key] = json.loads(path.read_text(encoding="utf-8"))

    # Compute F/P scores and Pareto frontier flags so frontend and CLI share identical math
    compute_pareto_flags(bundle["datasets"]["benchmarks"].get("models", []))

    # Compute break-even FX rates for subscriptions (with VAT)
    subs_ds = bundle["datasets"]["subscriptions"]
    vat = subs_ds.get("reference_fx", {}).get("tr_vat_rate", 0.20)
    for sub in subs_ds.get("subscriptions", []):
        us_usd = sub.get("us_web_usd")
        local_try = sub.get("tr_store_or_local_try")
        if (
            isinstance(us_usd, (int, float))
            and us_usd > 0
            and isinstance(local_try, (int, float))
            and local_try > 0
        ):
            sub["break_even_fx_with_vat"] = round(local_try / (us_usd * (1 + vat)), 2)
        else:
            sub["break_even_fx_with_vat"] = None

    snapshot_path = data_dir / "snapshots" / "latest_models.json"
    if snapshot_path.exists():
        snap = json.loads(snapshot_path.read_text(encoding="utf-8"))
        sanitized = sanitize_openrouter_models(snap.get("models", []))
        bundle["openrouter_models"] = sanitized
        bundle["snapshot_summary"] = {
            "updated_at": snap.get("updated_at"),
            "total_models": len(sanitized),
            "free_models_count": sum(1 for m in sanitized if m["is_free"]),
            "dynamic_models_count": sum(1 for m in sanitized if m["is_dynamic"]),
        }

    return bundle


def main() -> None:
    bundle = build_bundle()
    DOCS_DATA_DIR.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(bundle, ensure_ascii=False, indent=2) + "\n"
    BUNDLE_JSON_PATH.write_text(serialized, encoding="utf-8")
    BUNDLE_JS_PATH.write_text(
        "// Auto-generated by scripts/build_dashboard_data.py\n"
        f"window.RADAR_DATA = {serialized.rstrip()};\n",
        encoding="utf-8",
    )
    if ASSETS_DIR.exists():
        DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        for asset in ASSETS_DIR.glob("*.svg"):
            shutil.copy2(asset, DOCS_ASSETS_DIR / asset.name)
    print(
        f"Dashboard paketi oluşturuldu: {BUNDLE_JSON_PATH} ve {BUNDLE_JS_PATH} "
        f"({len(bundle['datasets'])} veri seti, {len(bundle['openrouter_models'])} OpenRouter modeli)."
    )


if __name__ == "__main__":
    main()
