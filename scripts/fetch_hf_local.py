"""Fetch live popular GGUF and trending open-weight LLM/VLM models from Hugging Face Hub."""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HF_GGUF_URL = "https://huggingface.co/api/models?filter=gguf&sort=downloads&direction=-1&limit=60"
HF_LLM_URL = "https://huggingface.co/api/models?pipeline_tag=text-generation&sort=trendingScore&direction=-1&limit=50"
HF_VLM_URL = "https://huggingface.co/api/models?pipeline_tag=image-text-to-text&sort=trendingScore&direction=-1&limit=40"

OUT_PATH = Path("data/snapshots/hf_local_models.json")

QUANT_BPW = {
    "q4_k_m": 4.85,
    "q4_0": 4.5,
    "q5_k_m": 5.65,
    "q6_k": 6.6,
    "q8_0": 8.5,
    "fp16": 16.0,
}

KV_BYTES_PER_ELEM = {
    "fp16": 2.0,
    "q8_0": 1.0,
    "q4_0": 0.5,
}

PARAM_RE = re.compile(r"(?<![a-z0-9])(\d+(?:\.\d+)?)\s*b(?![a-z])", re.IGNORECASE)
MOE_RE = re.compile(r"(?i)(?:a(\d+(?:\.\d+)?)b|moe|\d+x\d+b)")


def estimate_params_billions(model_id: str) -> float | None:
    """Heuristically extract total parameter count in billions from a HF model id."""
    if not model_id:
        return None
    name = model_id.split("/")[-1]
    moe_x = re.search(r"(\d+)\s*[xX]\s*(\d+(?:\.\d+)?)\s*[bB]", name)
    if moe_x:
        return round(float(moe_x.group(1)) * float(moe_x.group(2)), 2)
    matches = [float(m.group(1)) for m in PARAM_RE.finditer(name)]
    # Exclude active-parameter tokens like -A3B when a larger total size is present
    active_m = re.search(r"[-_][aA](\d+(?:\.\d+)?)[bB](?![a-z])", name)
    active_val = float(active_m.group(1)) if active_m else None
    candidates = [v for v in matches if v >= 0.4 and v <= 2000]
    if active_val is not None and len(candidates) > 1:
        candidates = [v for v in candidates if v != active_val] or candidates
    return max(candidates) if candidates else None


def estimate_vram_gb(
    params_b: float,
    quant: str = "q4_k_m",
    context_len: int = 8192,
    kv_quant: str = "q8_0",
    n_layers: int | None = None,
    n_kv_heads: int | None = None,
    head_dim: int = 128,
) -> dict[str, Any]:
    """Estimate GGUF weight VRAM, KV cache VRAM, runtime overhead, and total GB."""
    q_key = quant.lower()
    bpw = QUANT_BPW.get(q_key, QUANT_BPW["q4_k_m"])
    kv_key = kv_quant.lower()
    kv_bytes = KV_BYTES_PER_ELEM.get(kv_key, KV_BYTES_PER_ELEM["q8_0"])

    weight_gb = (params_b * bpw) / 8.0

    # Reasonable architecture defaults scaled by model size when exact config is omitted
    if n_layers is None:
        if params_b <= 5:
            n_layers = 28
        elif params_b <= 10:
            n_layers = 32
        elif params_b <= 20:
            n_layers = 40
        elif params_b <= 40:
            n_layers = 64
        else:
            n_layers = 80
    if n_kv_heads is None:
        if params_b <= 5:
            n_kv_heads = 4
        elif params_b <= 40:
            n_kv_heads = 8
        else:
            n_kv_heads = 8

    kv_cache_bytes = 2 * n_layers * n_kv_heads * head_dim * context_len * kv_bytes
    kv_cache_gb = kv_cache_bytes / (1024 ** 3)
    runtime_gb = 0.8 if params_b <= 16 else 1.5
    total_gb = weight_gb + kv_cache_gb + runtime_gb

    if total_gb <= 8:
        fit_label = "8 GB VRAM"
    elif total_gb <= 12:
        fit_label = "12 GB VRAM"
    elif total_gb <= 16:
        fit_label = "16 GB RAM/VRAM"
    elif total_gb <= 24:
        fit_label = "24 GB VRAM"
    elif total_gb <= 32:
        fit_label = "32 GB RAM / Mac"
    elif total_gb <= 48:
        fit_label = "48 GB Birleşik Bellek"
    elif total_gb <= 64:
        fit_label = "64 GB Birleşik Bellek"
    else:
        fit_label = "128 GB+ / Çift GPU"

    return {
        "params_b": params_b,
        "quant": q_key.upper(),
        "bpw": bpw,
        "context_length": context_len,
        "kv_quant": kv_key.upper(),
        "n_layers": n_layers,
        "n_kv_heads": n_kv_heads,
        "head_dim": head_dim,
        "weight_vram_gb": round(weight_gb, 2),
        "kv_cache_vram_gb": round(kv_cache_gb, 2),
        "runtime_buffer_gb": round(runtime_gb, 2),
        "total_vram_gb": round(total_gb, 2),
        "recommended_tier": fit_label,
    }


def _extract_tag_value(tags: list[str], prefix: str) -> str | None:
    for t in tags:
        if isinstance(t, str) and t.startswith(prefix):
            return t[len(prefix):]
    return None


def normalize_hf_models(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize Hugging Face Hub API model list into radar entries."""
    out: list[dict[str, Any]] = []
    for item in items:
        mid = item.get("id") or ""
        if not mid:
            continue
        tags = item.get("tags") or []
        author = mid.split("/")[0] if "/" in mid else ""
        params_b = estimate_params_billions(mid)
        is_moe = bool(MOE_RE.search(mid)) or any("moe" in str(t).lower() for t in tags)
        q4_est = estimate_vram_gb(params_b, "q4_k_m", 8192, "q8_0")["total_vram_gb"] if params_b else None
        base_model = _extract_tag_value(tags, "base_model:")
        if base_model and base_model.startswith("quantized:"):
            base_model = base_model[len("quantized:"):]
        out.append(
            {
                "id": mid,
                "author": author,
                "downloads": int(item.get("downloads") or 0),
                "likes": int(item.get("likes") or 0),
                "pipeline_tag": item.get("pipeline_tag"),
                "license": _extract_tag_value(tags, "license:"),
                "base_model": base_model,
                "params_billions_est": params_b,
                "is_moe": is_moe,
                "q4_vram_gb_est": q4_est,
                "source_url": f"https://huggingface.co/{mid}",
            }
        )
    return out


def _fetch_list(url: str) -> list[dict[str, Any]]:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data if isinstance(data, list) else []


def main() -> int:
    gguf_top = normalize_hf_models(_fetch_list(HF_GGUF_URL))
    trending_llm = normalize_hf_models(_fetch_list(HF_LLM_URL))
    trending_vlm = normalize_hf_models(_fetch_list(HF_VLM_URL))

    snapshot = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source_url": "https://huggingface.co/models",
        "counts": {
            "gguf_top": len(gguf_top),
            "trending_llm": len(trending_llm),
            "trending_vlm": len(trending_vlm),
        },
        "gguf_top": gguf_top,
        "trending_llm": trending_llm,
        "trending_vlm": trending_vlm,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"HuggingFace yerel katalog güncellendi: "
        f"{len(gguf_top)} GGUF | {len(trending_llm)} trend LLM | {len(trending_vlm)} trend VLM"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
