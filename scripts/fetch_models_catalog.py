"""Fetch live multi-provider model metadata from models.dev and LiteLLM pricing/multimodal catalog."""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MODELS_DEV_URL = "https://models.dev/api.json"
LITELLM_URL = (
    "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
)

MODELS_DEV_OUT = Path("data/snapshots/models_dev_catalog.json")
LITELLM_OUT = Path("data/snapshots/litellm_pricing.json")

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

MAJOR_MODELS_DEV_PROVIDERS = [
    "openai",
    "anthropic",
    "google",
    "google-vertex",
    "amazon-bedrock",
    "azure",
    "deepseek",
    "xai",
    "mistral",
    "cohere",
    "groq",
    "cerebras",
    "fireworks-ai",
    "togetherai",
    "deepinfra",
    "alibaba",
    "zhipuai",
    "moonshotai",
    "minimax",
    "perplexity",
    "nvidia",
    "cloudflare-workers-ai",
    "github-models",
    "novita-ai",
    "nebius",
    "baseten",
    "siliconflow",
    "huggingface",
    "inception",
    "upstage",
    "stepfun",
    "openrouter",
]

MAJOR_LITELLM_PROVIDERS = (
    "openai",
    "anthropic",
    "gemini",
    "vertex_ai",
    "bedrock",
    "bedrock_converse",
    "azure",
    "azure_ai",
    "deepseek",
    "xai",
    "mistral",
    "cohere",
    "groq",
    "cerebras",
    "fireworks_ai",
    "together_ai",
    "deepinfra",
    "openrouter",
    "perplexity",
    "elevenlabs",
    "fal_ai",
    "voyage",
    "jina_ai",
)

MULTIMODAL_MODES = (
    "embedding",
    "image_generation",
    "video_generation",
    "audio_transcription",
    "audio_speech",
    "realtime",
    "rerank",
)


def _to_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        num = float(val)
    except (TypeError, ValueError):
        return None
    if num < 0:
        return None
    return num


def _per_million_token(val: Any) -> float | None:
    num = _to_float(val)
    if num is None:
        return None
    return round(num * 1_000_000, 4)


def _round_cost(val: Any) -> float | None:
    num = _to_float(val)
    if num is None:
        return None
    return round(num, 6)


def normalize_models_dev(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize models.dev/api.json into full provider summaries and major provider models."""
    providers_summary: list[dict[str, Any]] = []
    models_out: list[dict[str, Any]] = []
    major_set = set(MAJOR_MODELS_DEV_PROVIDERS)
    total_models = 0

    for pid, pinfo in payload.items():
        if not isinstance(pinfo, dict):
            continue
        raw_models = pinfo.get("models") or {}
        if not isinstance(raw_models, dict):
            continue
        count = len(raw_models)
        total_models += count
        ow_count = 0
        reason_count = 0
        cache_count = 0
        for mid, m in raw_models.items():
            if not isinstance(m, dict):
                continue
            cost = m.get("cost") or {}
            is_ow = bool(m.get("open_weights"))
            is_reas = bool(m.get("reasoning"))
            has_cache = _to_float(cost.get("cache_read")) is not None
            if is_ow:
                ow_count += 1
            if is_reas:
                reason_count += 1
            if has_cache:
                cache_count += 1

            if pid in major_set:
                limit = m.get("limit") or {}
                mods = m.get("modalities") or {}
                models_out.append(
                    {
                        "provider_id": pid,
                        "provider_name": pinfo.get("name") or pid,
                        "id": mid,
                        "name": m.get("name") or mid,
                        "family": m.get("family"),
                        "type": m.get("type") or "chat",
                        "release_date": m.get("release_date"),
                        "knowledge": m.get("knowledge"),
                        "open_weights": is_ow,
                        "reasoning": is_reas,
                        "tool_call": bool(m.get("tool_call")),
                        "structured_output": bool(m.get("structured_output")),
                        "input_modalities": mods.get("input") or [],
                        "output_modalities": mods.get("output") or [],
                        "context_limit": limit.get("context"),
                        "output_limit": limit.get("output"),
                        "input_per_1m_usd": _round_cost(cost.get("input")),
                        "output_per_1m_usd": _round_cost(cost.get("output")),
                        "cache_read_per_1m_usd": _round_cost(cost.get("cache_read")),
                        "cache_write_per_1m_usd": _round_cost(cost.get("cache_write")),
                        "source_url": pinfo.get("doc") or "https://models.dev",
                    }
                )

        providers_summary.append(
            {
                "id": pid,
                "name": pinfo.get("name") or pid,
                "doc": pinfo.get("doc"),
                "model_count": count,
                "open_weight_count": ow_count,
                "reasoning_count": reason_count,
                "cache_pricing_count": cache_count,
            }
        )

    providers_summary.sort(key=lambda x: (-x["model_count"], x["id"]))
    models_out.sort(
        key=lambda x: (
            x["provider_id"],
            -(x["context_limit"] or 0),
            x["id"],
        )
    )

    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source_url": MODELS_DEV_URL,
        "total_providers": len(providers_summary),
        "total_models": total_models,
        "extracted_models_count": len(models_out),
        "providers_summary": providers_summary,
        "models": models_out,
    }


def _provider_priority(prov: str) -> int:
    try:
        return MAJOR_LITELLM_PROVIDERS.index(prov)
    except ValueError:
        return 999


def normalize_litellm_pricing(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize LiteLLM model_prices_and_context_window.json into focused indexes."""
    by_mode: dict[str, int] = {}
    by_provider: dict[str, int] = {}
    cache_read_count = 0
    batch_pricing_count = 0
    deprecations: list[dict[str, Any]] = []
    cache_and_batch_candidates: list[dict[str, Any]] = []
    multimodal_candidates: dict[str, list[dict[str, Any]]] = {m: [] for m in MULTIMODAL_MODES}

    total_entries = 0
    for model_key, spec in payload.items():
        if model_key == "sample_spec" or not isinstance(spec, dict):
            continue
        total_entries += 1
        mode = spec.get("mode") or "unknown"
        prov = spec.get("litellm_provider") or "unknown"
        by_mode[mode] = by_mode.get(mode, 0) + 1
        by_provider[prov] = by_provider.get(prov, 0) + 1

        in_pm = _per_million_token(spec.get("input_cost_per_token"))
        out_pm = _per_million_token(spec.get("output_cost_per_token"))
        cache_r_pm = _per_million_token(spec.get("cache_read_input_token_cost"))
        cache_w_pm = _per_million_token(spec.get("cache_creation_input_token_cost"))
        batch_in_pm = _per_million_token(spec.get("input_cost_per_token_batches"))
        batch_out_pm = _per_million_token(spec.get("output_cost_per_token_batches"))

        has_cache = cache_r_pm is not None
        has_batch = batch_in_pm is not None or batch_out_pm is not None
        if has_cache:
            cache_read_count += 1
        if has_batch:
            batch_pricing_count += 1

        dep_date = spec.get("deprecation_date")
        if isinstance(dep_date, str) and ISO_DATE_RE.match(dep_date):
            deprecations.append(
                {
                    "model": model_key,
                    "provider": prov,
                    "mode": mode,
                    "deprecation_date": dep_date,
                    "successor_model": spec.get("successor_model"),
                    "source_url": spec.get("deprecation_source") or spec.get("source") or "https://models.litellm.ai/",
                }
            )

        if mode in ("chat", "responses") and (has_cache or has_batch) and in_pm is not None:
            cache_disc = None
            if cache_r_pm is not None and in_pm > 0:
                cache_disc = round((1.0 - cache_r_pm / in_pm) * 100.0, 1)
            batch_disc = None
            if batch_in_pm is not None and in_pm > 0:
                batch_disc = round((1.0 - batch_in_pm / in_pm) * 100.0, 1)
            cache_and_batch_candidates.append(
                {
                    "model": model_key,
                    "provider": prov,
                    "input_per_1m_usd": in_pm,
                    "output_per_1m_usd": out_pm,
                    "cache_read_per_1m_usd": cache_r_pm,
                    "cache_write_per_1m_usd": cache_w_pm,
                    "batch_input_per_1m_usd": batch_in_pm,
                    "batch_output_per_1m_usd": batch_out_pm,
                    "cache_discount_pct": cache_disc,
                    "batch_discount_pct": batch_disc,
                    "max_input_tokens": spec.get("max_input_tokens"),
                    "max_output_tokens": spec.get("max_output_tokens"),
                    "supports_reasoning": bool(spec.get("supports_reasoning")),
                    "supports_function_calling": bool(spec.get("supports_function_calling")),
                    "source_url": spec.get("source") or "https://models.litellm.ai/",
                }
            )

        if mode in multimodal_candidates:
            cost_per_image = _round_cost(spec.get("output_cost_per_image"))
            cost_per_sec = _round_cost(
                spec.get("output_cost_per_second")
                or spec.get("input_cost_per_second")
                or spec.get("input_cost_per_audio_per_second")
            )
            has_price = any(v is not None for v in (in_pm, out_pm, cost_per_image, cost_per_sec))
            if has_price:
                multimodal_candidates[mode].append(
                    {
                        "model": model_key,
                        "provider": prov,
                        "input_per_1m_usd": in_pm,
                        "output_per_1m_usd": out_pm,
                        "cost_per_image_usd": cost_per_image,
                        "cost_per_second_usd": cost_per_sec,
                        "output_vector_size": spec.get("output_vector_size"),
                        "max_input_tokens": spec.get("max_input_tokens"),
                        "source_url": spec.get("source") or "https://models.litellm.ai/",
                    }
                )

    cache_and_batch_candidates.sort(
        key=lambda x: (
            _provider_priority(x["provider"]),
            not (x["cache_read_per_1m_usd"] is not None and x["batch_input_per_1m_usd"] is not None),
            x["input_per_1m_usd"] if x["input_per_1m_usd"] is not None else 9999.0,
            x["model"],
        )
    )
    cache_and_batch_models = cache_and_batch_candidates[:400]

    multimodal_models: dict[str, list[dict[str, Any]]] = {}
    for mode, items in multimodal_candidates.items():
        items.sort(key=lambda x: (_provider_priority(x["provider"]), x["model"]))
        multimodal_models[mode] = items[:80]

    deprecations.sort(key=lambda x: (x["deprecation_date"], x["provider"], x["model"]))
    top_providers = dict(sorted(by_provider.items(), key=lambda kv: -kv[1])[:30])

    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source_url": "https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json",
        "summary": {
            "total_entries": total_entries,
            "by_mode": dict(sorted(by_mode.items(), key=lambda kv: -kv[1])),
            "by_provider": top_providers,
            "cache_read_count": cache_read_count,
            "batch_pricing_count": batch_pricing_count,
            "deprecation_count": len(deprecations),
        },
        "cache_and_batch_models": cache_and_batch_models,
        "multimodal_models": multimodal_models,
        "deprecations": deprecations,
    }


def _fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    mdev_raw = _fetch_json(MODELS_DEV_URL)
    mdev_norm = normalize_models_dev(mdev_raw)
    MODELS_DEV_OUT.parent.mkdir(parents=True, exist_ok=True)
    MODELS_DEV_OUT.write_text(
        json.dumps(mdev_norm, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    litellm_raw = _fetch_json(LITELLM_URL)
    litellm_norm = normalize_litellm_pricing(litellm_raw)
    LITELLM_OUT.write_text(
        json.dumps(litellm_norm, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    s = litellm_norm["summary"]
    print(
        f"models.dev: {mdev_norm['total_providers']} sağlayıcı, {mdev_norm['total_models']} model "
        f"({mdev_norm['extracted_models_count']} çıkarıldı) | "
        f"LiteLLM: {s['total_entries']} kayıt ({s['cache_read_count']} cache, "
        f"{s['batch_pricing_count']} batch, {s['deprecation_count']} deprecation)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
