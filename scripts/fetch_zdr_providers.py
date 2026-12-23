"""Fetch live OpenRouter ZDR endpoints and provider jurisdiction/privacy metadata."""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROVIDERS_URL = "https://openrouter.ai/api/v1/providers"
ZDR_URL = "https://openrouter.ai/api/v1/endpoints/zdr"

ZDR_OUT_PATH = Path("data/snapshots/zdr_endpoints.json")
PROVIDERS_OUT_PATH = Path("data/snapshots/provider_jurisdictions.json")

EU_EEA_COUNTRIES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
    "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK",
    "SI", "ES", "SE", "IS", "LI", "NO", "CH", "GB", "UK", "EU", "EEA",
}
CN_COUNTRIES = {"CN", "HK", "MO"}


def per_million(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        num = float(val)
    except (ValueError, TypeError):
        return None
    if num < 0:
        return None
    return round(num * 1_000_000, 4)


def _norm_key(name: str | None) -> str:
    if not name:
        return ""
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def classify_jurisdiction(hq: str | None) -> str:
    if not hq:
        return "Other/Unknown"
    code = hq.strip().upper()
    if code in {"US", "USA", "UNITED STATES"}:
        return "US"
    if code in EU_EEA_COUNTRIES:
        return "EU/EEA"
    if code in CN_COUNTRIES or "CHINA" in code:
        return "CN"
    return "Other/Unknown"


def normalize_providers(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalize OpenRouter /api/v1/providers response."""
    items: list[dict[str, Any]] = []
    for p in payload.get("data", []):
        hq = p.get("headquarters")
        dcs = p.get("datacenters") or []
        if not isinstance(dcs, list):
            dcs = []
        items.append(
            {
                "name": p.get("name"),
                "slug": p.get("slug"),
                "headquarters": hq,
                "jurisdiction_group": classify_jurisdiction(hq),
                "datacenters": dcs,
                "privacy_policy_url": p.get("privacy_policy_url"),
                "terms_of_service_url": p.get("terms_of_service_url"),
                "status_page_url": p.get("status_page_url"),
                "zdr_endpoint_count": 0,
                "zdr_models_count": 0,
            }
        )
    items.sort(key=lambda x: (x.get("name") or "").lower())
    return items


def build_provider_index(providers: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    for p in providers:
        for key in (_norm_key(p.get("name")), _norm_key(p.get("slug"))):
            if key:
                index[key] = p
    return index


def normalize_zdr_endpoints(
    payload: dict[str, Any],
    provider_index: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Normalize OpenRouter /api/v1/endpoints/zdr and cross-join provider HQ/privacy metadata."""
    endpoints: list[dict[str, Any]] = []
    for item in payload.get("data", []):
        p = item.get("pricing") or {}
        prov_name = item.get("provider_name") or ""
        tag = item.get("tag") or ""
        base_tag = tag.split("/")[0] if "/" in tag else tag

        prov_meta = (
            provider_index.get(_norm_key(prov_name))
            or provider_index.get(_norm_key(base_tag))
            or {}
        )
        supported = set(item.get("supported_parameters") or [])
        hq = prov_meta.get("headquarters")
        endpoints.append(
            {
                "model_id": item.get("model_id"),
                "model_name": item.get("model_name"),
                "provider_name": prov_name,
                "tag": tag,
                "context_length": item.get("context_length"),
                "max_completion_tokens": item.get("max_completion_tokens"),
                "quantization": item.get("quantization"),
                "service_tier": item.get("service_tier"),
                "input_per_1m_usd": per_million(p.get("prompt")),
                "output_per_1m_usd": per_million(p.get("completion")),
                "cache_read_per_1m_usd": per_million(p.get("input_cache_read")),
                "supports_reasoning": bool({"reasoning", "include_reasoning"} & supported),
                "supports_tools": "tools" in supported,
                "headquarters": hq,
                "jurisdiction_group": prov_meta.get("jurisdiction_group") or classify_jurisdiction(hq),
                "datacenters": prov_meta.get("datacenters") or [],
                "privacy_policy_url": prov_meta.get("privacy_policy_url"),
            }
        )

    endpoints.sort(
        key=lambda e: (
            e.get("output_per_1m_usd") is None,
            (e.get("input_per_1m_usd") or 0.0) + (e.get("output_per_1m_usd") or 0.0),
            e.get("model_id") or "",
            e.get("provider_name") or "",
        )
    )
    return endpoints


def compute_provider_zdr_counts(
    providers: list[dict[str, Any]],
    endpoints: list[dict[str, Any]],
) -> None:
    """Populate zdr_endpoint_count and zdr_models_count on each provider in-place."""
    by_key = build_provider_index(providers)
    models_by_prov: dict[str, set[str]] = {}
    counts_by_prov: dict[str, int] = {}

    for ep in endpoints:
        prov_name = ep.get("provider_name") or ""
        tag = ep.get("tag") or ""
        base_tag = tag.split("/")[0] if "/" in tag else tag
        target = by_key.get(_norm_key(prov_name)) or by_key.get(_norm_key(base_tag))
        if not target:
            continue
        slug = target.get("slug") or target.get("name") or ""
        counts_by_prov[slug] = counts_by_prov.get(slug, 0) + 1
        if ep.get("model_id"):
            models_by_prov.setdefault(slug, set()).add(ep["model_id"])

    for p in providers:
        slug = p.get("slug") or p.get("name") or ""
        p["zdr_endpoint_count"] = counts_by_prov.get(slug, 0)
        p["zdr_models_count"] = len(models_by_prov.get(slug, set()))

    providers.sort(key=lambda x: (-x["zdr_endpoint_count"], (x.get("name") or "").lower()))


def _fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-fp-radar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    prov_payload = _fetch_json(PROVIDERS_URL)
    zdr_payload = _fetch_json(ZDR_URL)

    providers = normalize_providers(prov_payload)
    index = build_provider_index(providers)
    endpoints = normalize_zdr_endpoints(zdr_payload, index)
    compute_provider_zdr_counts(providers, endpoints)

    by_jgrp: dict[str, int] = {}
    for p in providers:
        grp = p["jurisdiction_group"]
        by_jgrp[grp] = by_jgrp.get(grp, 0) + 1

    unique_zdr_models = len({e["model_id"] for e in endpoints if e.get("model_id")})
    zdr_capable_providers = sum(1 for p in providers if p["zdr_endpoint_count"] > 0)
    now_iso = datetime.now(timezone.utc).isoformat()

    ZDR_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ZDR_OUT_PATH.write_text(
        json.dumps(
            {
                "updated_at": now_iso,
                "source_url": ZDR_URL,
                "total_endpoints": len(endpoints),
                "unique_models": unique_zdr_models,
                "zdr_capable_providers": zdr_capable_providers,
                "endpoints": endpoints,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    PROVIDERS_OUT_PATH.write_text(
        json.dumps(
            {
                "updated_at": now_iso,
                "source_url": PROVIDERS_URL,
                "total_providers": len(providers),
                "zdr_capable_providers": zdr_capable_providers,
                "by_jurisdiction_group": by_jgrp,
                "providers": providers,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"ZDR & sağlayıcılar güncellendi: {len(providers)} sağlayıcı "
        f"({zdr_capable_providers} ZDR destekli) | {len(endpoints)} ZDR endpoint "
        f"({unique_zdr_models} benzersiz model) | Bölgeler: {by_jgrp}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
