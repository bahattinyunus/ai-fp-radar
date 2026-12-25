"""Bundle all data/*.json datasets and live snapshots into docs/data/ for GitHub Pages."""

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
        cache_r = m.get("cache_read_per_1m_usd")
        cache_w = m.get("cache_write_per_1m_usd")
        if cache_r is not None and cache_r < 0:
            cache_r = None
        if cache_w is not None and cache_w < 0:
            cache_w = None

        is_dynamic = bool(m.get("is_dynamic")) or in_p is None or out_p is None
        is_free = (not is_dynamic) and in_p == 0.0 and out_p == 0.0
        cleaned.append(
            {
                "id": m.get("id"),
                "name": m.get("name"),
                "provider_slug": m.get("provider_slug") or "",
                "context_length": m.get("context_length"),
                "max_completion_tokens": m.get("max_completion_tokens"),
                "input_per_1m_usd": in_p,
                "output_per_1m_usd": out_p,
                "cache_read_per_1m_usd": cache_r,
                "cache_write_per_1m_usd": cache_w,
                "is_free": is_free,
                "is_dynamic": is_dynamic,
                "is_open_weight": bool(m.get("is_open_weight")),
                "modality": m.get("modality"),
                "input_modalities": m.get("input_modalities") or [],
                "output_modalities": m.get("output_modalities") or [],
                "supports_tools": bool(m.get("supports_tools")),
                "supports_reasoning": bool(m.get("supports_reasoning")),
                "supports_structured_outputs": bool(m.get("supports_structured_outputs")),
                "zdr_endpoint_count": int(m.get("zdr_endpoint_count") or 0),
                "zdr_providers": m.get("zdr_providers") or [],
            }
        )
    return cleaned


def _load_optional_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def build_bundle(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    bundle: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "datasets": {},
        "snapshot_summary": None,
        "openrouter_models": [],
        "fx_snapshot": None,
        "zdr_summary": None,
        "provider_jurisdictions": [],
        "zdr_endpoints": [],
        "multimodal_catalog": None,
        "hf_local": None,
        "price_history": [],
    }

    for key, filename in DATASETS.items():
        path = data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Veri dosyası bulunamadı: {path}")
        bundle["datasets"][key] = json.loads(path.read_text(encoding="utf-8"))

    compute_pareto_flags(bundle["datasets"]["benchmarks"].get("models", []))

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

    snap_dir = data_dir / "snapshots"

    # OpenRouter models
    snap = _load_optional_json(snap_dir / "latest_models.json")
    if snap:
        sanitized = sanitize_openrouter_models(snap.get("models", []))
        bundle["openrouter_models"] = sanitized
        bundle["snapshot_summary"] = {
            "updated_at": snap.get("updated_at"),
            "total_models": len(sanitized),
            "free_models_count": sum(1 for m in sanitized if m["is_free"]),
            "dynamic_models_count": sum(1 for m in sanitized if m["is_dynamic"]),
            "open_weight_count": sum(1 for m in sanitized if m["is_open_weight"]),
            "cache_pricing_count": sum(1 for m in sanitized if m["cache_read_per_1m_usd"] is not None),
            "reasoning_models_count": sum(1 for m in sanitized if m["supports_reasoning"]),
            "zdr_covered_models_count": sum(1 for m in sanitized if m["zdr_endpoint_count"] > 0),
        }

    # FX snapshot
    fx = _load_optional_json(snap_dir / "fx_rates.json")
    if fx:
        bundle["fx_snapshot"] = {
            "source": fx.get("source"),
            "source_url": fx.get("source_url"),
            "date": fx.get("date"),
            "bulletin_no": fx.get("bulletin_no"),
            "usd_try": fx.get("usd_try"),
            "eur_try": fx.get("eur_try"),
            "gbp_try": fx.get("gbp_try"),
            "rates": fx.get("rates") or {},
            "history": (fx.get("history") or [])[-30:],
        }

    # ZDR endpoints & provider jurisdictions
    prov_snap = _load_optional_json(snap_dir / "provider_jurisdictions.json")
    if prov_snap:
        bundle["provider_jurisdictions"] = prov_snap.get("providers") or []

    zdr_snap = _load_optional_json(snap_dir / "zdr_endpoints.json")
    if zdr_snap:
        compact_eps = [
            {
                "m": ep.get("model_id"),
                "n": ep.get("model_name"),
                "p": ep.get("provider_name"),
                "t": ep.get("tag"),
                "c": ep.get("context_length"),
                "q": ep.get("quantization"),
                "in": ep.get("input_per_1m_usd"),
                "out": ep.get("output_per_1m_usd"),
                "cr": ep.get("cache_read_per_1m_usd"),
                "r": 1 if ep.get("supports_reasoning") else 0,
                "tl": 1 if ep.get("supports_tools") else 0,
                "hq": ep.get("headquarters"),
                "jg": ep.get("jurisdiction_group"),
                "pp": ep.get("privacy_policy_url"),
            }
            for ep in (zdr_snap.get("endpoints") or [])
        ]
        bundle["zdr_endpoints"] = compact_eps
        bundle["zdr_summary"] = {
            "updated_at": zdr_snap.get("updated_at"),
            "total_endpoints": zdr_snap.get("total_endpoints", len(compact_eps)),
            "unique_models": zdr_snap.get("unique_models", 0),
            "zdr_capable_providers": zdr_snap.get("zdr_capable_providers", 0),
            "total_providers": prov_snap.get("total_providers", len(bundle["provider_jurisdictions"])) if prov_snap else 0,
            "by_jurisdiction_group": prov_snap.get("by_jurisdiction_group", {}) if prov_snap else {},
        }

    # LiteLLM cache/batch/multimodal/deprecations + models.dev summary
    ll_snap = _load_optional_json(snap_dir / "litellm_pricing.json")
    mdev_snap = _load_optional_json(snap_dir / "models_dev_catalog.json")
    if ll_snap or mdev_snap:
        mm_compact: dict[str, list[dict[str, Any]]] = {}
        if ll_snap:
            for mode, items in (ll_snap.get("multimodal_models") or {}).items():
                mm_compact[mode] = (items or [])[:50]
        bundle["multimodal_catalog"] = {
            "litellm_summary": ll_snap.get("summary") if ll_snap else None,
            "cache_and_batch_models": (ll_snap.get("cache_and_batch_models") or [])[:150] if ll_snap else [],
            "multimodal_models": mm_compact,
            "deprecations": (ll_snap.get("deprecations") or [])[:250] if ll_snap else [],
            "models_dev_summary": {
                "total_providers": mdev_snap.get("total_providers", 0),
                "total_models": mdev_snap.get("total_models", 0),
                "top_providers": (mdev_snap.get("providers_summary") or [])[:50],
            }
            if mdev_snap
            else None,
        }

    # HuggingFace local GGUF & trending models
    hf_snap = _load_optional_json(snap_dir / "hf_local_models.json")
    if hf_snap:
        bundle["hf_local"] = {
            "updated_at": hf_snap.get("updated_at"),
            "counts": hf_snap.get("counts") or {},
            "gguf_top": (hf_snap.get("gguf_top") or [])[:40],
            "trending_llm": (hf_snap.get("trending_llm") or [])[:40],
            "trending_vlm": (hf_snap.get("trending_vlm") or [])[:30],
        }

    # Price history
    hist_snap = _load_optional_json(snap_dir / "price_history.json")
    if hist_snap:
        bundle["price_history"] = hist_snap.get("history") or []

    return bundle


def main() -> None:
    bundle = build_bundle()
    DOCS_DATA_DIR.mkdir(parents=True, exist_ok=True)
    compact = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    BUNDLE_JSON_PATH.write_text(compact + "\n", encoding="utf-8")
    BUNDLE_JS_PATH.write_text(
        "// Auto-generated by scripts/build_dashboard_data.py\n"
        f"window.RADAR_DATA = {compact};\n",
        encoding="utf-8",
    )
    if ASSETS_DIR.exists():
        DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        for pattern in ("*.svg", "*.png", "*.webp", "*.jpg"):
            for asset in ASSETS_DIR.glob(pattern):
                shutil.copy2(asset, DOCS_ASSETS_DIR / asset.name)
    size_kb = BUNDLE_JS_PATH.stat().st_size / 1024
    print(
        f"Dashboard paketi oluşturuldu: {BUNDLE_JSON_PATH} ve {BUNDLE_JS_PATH} "
        f"({size_kb:.1f} KB | {len(bundle['datasets'])} veri seti, "
        f"{len(bundle['openrouter_models'])} OpenRouter, "
        f"{len(bundle['zdr_endpoints'])} ZDR endpoint, "
        f"{len(bundle['provider_jurisdictions'])} sağlayıcı)."
    )


if __name__ == "__main__":
    main()
