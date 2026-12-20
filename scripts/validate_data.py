"""Validate all JSON datasets in data/ against AGENTS.md quality and schema rules."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

DATA_DIR = Path("data")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HTTP_URL_RE = re.compile(r"^https?://[^\s]+$")

REQUIRED_FILES = [
    "subscriptions.json",
    "aggregators.json",
    "coding_tools.json",
    "student_deals.json",
    "privacy_matrix.json",
    "free_apis.json",
    "startup_credits.json",
    "benchmarks.json",
    "gateways_and_hosts.json",
    "local_llms.json",
]


def is_valid_iso_date(value: Any) -> bool:
    return isinstance(value, str) and bool(ISO_DATE_RE.match(value))


def is_valid_url(value: Any) -> bool:
    return isinstance(value, str) and bool(HTTP_URL_RE.match(value))


def validate_entries(
    filename: str,
    entries: list[dict[str, Any]],
    *,
    require_source_url: bool = True,
    required_keys: tuple[str, ...] = (),
) -> list[str]:
    errors: list[str] = []
    if not isinstance(entries, list) or not entries:
        return [f"{filename}: kayıt listesi boş veya liste değil."]

    for idx, item in enumerate(entries):
        if not isinstance(item, dict):
            errors.append(f"{filename}[{idx}]: nesne (dict) olmalı.")
            continue
        if not is_valid_iso_date(item.get("checked_at")):
            errors.append(f"{filename}[{idx}]: geçerli 'checked_at' (YYYY-MM-DD) eksik.")
        if require_source_url and not is_valid_url(item.get("source_url")):
            errors.append(f"{filename}[{idx}]: geçerli 'source_url' (https://...) eksik.")
        for key in required_keys:
            if key not in item:
                errors.append(f"{filename}[{idx}]: zorunlu alan eksik -> '{key}'.")
    return errors


def validate_all(data_dir: Path = DATA_DIR) -> list[str]:
    errors: list[str] = []

    for filename in REQUIRED_FILES:
        path = data_dir / filename
        if not path.exists():
            errors.append(f"Eksik veri dosyası: {path}")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{filename}: geçersiz JSON ({exc})")
            continue

        if not is_valid_iso_date(payload.get("checked_at")):
            errors.append(f"{filename}: üst düzey 'checked_at' (YYYY-MM-DD) eksik.")

        if filename == "subscriptions.json":
            fx = payload.get("reference_fx") or {}
            if not isinstance(fx.get("rate"), (int, float)) or fx["rate"] <= 0:
                errors.append("subscriptions.json: 'reference_fx.rate' pozitif sayı olmalı.")
            if not is_valid_iso_date(fx.get("date")):
                errors.append("subscriptions.json: 'reference_fx.date' (YYYY-MM-DD) eksik.")
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("subscriptions", []),
                    required_keys=(
                        "provider",
                        "plan",
                        "us_web_usd",
                        "tr_web_approx_try",
                        "tr_store_or_local_try",
                        "cheaper_channel",
                    ),
                )
            )

        elif filename == "aggregators.json":
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("aggregators", []),
                    required_keys=("name", "pricing", "quota_unit"),
                )
            )

        elif filename == "coding_tools.json":
            errors.extend(
                validate_entries(
                    f"{filename}#global_coding_tools",
                    payload.get("global_coding_tools", []),
                    required_keys=("name", "paid_plans", "quota_and_traps"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#china_coding_plans",
                    payload.get("china_coding_plans", []),
                    required_keys=("name", "pricing", "jurisdiction_warning"),
                )
            )

        elif filename == "student_deals.json":
            errors.extend(
                validate_entries(
                    f"{filename}#active_deals",
                    payload.get("active_deals", []),
                    required_keys=("id", "program", "offer", "turkey_eligible"),
                )
            )
            # AGENTS.md kural 4: kapanmış kampanyalar silinmez, expired_or_trap_deals altında tutulur.
            errors.extend(
                validate_entries(
                    f"{filename}#expired_or_trap_deals",
                    payload.get("expired_or_trap_deals", []),
                    require_source_url=False,
                    required_keys=("id", "program", "reason"),
                )
            )

        elif filename == "privacy_matrix.json":
            # AGENTS.md kural 5: yargı bölgesi, eğitim varsayılanı ve ZDR istisnaları ayrı alanlarda.
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("services", []),
                    require_source_url=False,
                    required_keys=(
                        "service",
                        "jurisdiction",
                        "default_training_or_risk",
                        "mitigation",
                        "zdr_exceptions",
                    ),
                )
            )

        elif filename == "free_apis.json":
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("free_apis", []),
                    required_keys=("provider", "limits", "trains_on_data"),
                )
            )

        elif filename == "startup_credits.json":
            errors.extend(
                validate_entries(
                    filename,
                    payload.get("programs", []),
                    required_keys=("name", "summary"),
                )
            )

        elif filename == "benchmarks.json":
            # AGENTS.md kural 2: Kalite puanı ve görev başı maliyet birlikte tutulur.
            models = payload.get("models", [])
            errors.extend(
                validate_entries(
                    filename,
                    models,
                    required_keys=("model", "provider", "aa_index", "cost_per_task_usd"),
                )
            )
            for idx, m in enumerate(models):
                if not isinstance(m.get("aa_index"), (int, float)) or m["aa_index"] <= 0:
                    errors.append(f"benchmarks.json[{idx}]: 'aa_index' pozitif sayı olmalı.")
                if (
                    not isinstance(m.get("cost_per_task_usd"), (int, float))
                    or m["cost_per_task_usd"] <= 0
                ):
                    errors.append(
                        f"benchmarks.json[{idx}]: 'cost_per_task_usd' pozitif sayı olmalı."
                    )

        elif filename == "gateways_and_hosts.json":
            errors.extend(
                validate_entries(
                    f"{filename}#gateways",
                    payload.get("gateways", []),
                    required_keys=("name", "credit_fee", "byok_fee", "zdr_support"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#open_weight_hosts",
                    payload.get("open_weight_hosts", []),
                    required_keys=("name", "pricing_highlights", "best_for"),
                )
            )

        elif filename == "local_llms.json":
            errors.extend(
                validate_entries(
                    f"{filename}#engines",
                    payload.get("engines", []),
                    required_keys=("name", "best_for", "platforms"),
                )
            )
            errors.extend(
                validate_entries(
                    f"{filename}#hardware_tiers",
                    payload.get("hardware_tiers", []),
                    required_keys=("tier_label", "min_memory_gb", "models"),
                )
            )

    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        print(f"Doğrulama BAŞARISIZ ({len(errors)} hata):")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"Doğrulama BAŞARILI: {len(REQUIRED_FILES)} veri dosyası AGENTS.md kurallarına uyuyor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
