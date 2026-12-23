"""Unified orchestrator to fetch all live data sources, check deadlines, validate, and rebuild bundle."""

from __future__ import annotations

import argparse
import sys

try:
    from scripts import (
        build_dashboard_data,
        check_deadlines,
        fetch_fx,
        fetch_hf_local,
        fetch_models_catalog,
        fetch_prices,
        fetch_zdr_providers,
        validate_data,
    )
except ImportError:  # pragma: no cover - direct `python scripts/fetch_all.py` invocation
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path(__file__).resolve().parent))
    import build_dashboard_data
    import check_deadlines
    import fetch_fx
    import fetch_hf_local
    import fetch_models_catalog
    import fetch_prices
    import fetch_zdr_providers
    import validate_data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run full ai-fp-radar live data ingestion pipeline.")
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Virgülle ayrılmış adımlar: fx,zdr,prices,catalog,hf,deadlines,validate,bundle",
    )
    parser.add_argument(
        "--no-update-subscriptions",
        action="store_true",
        help="data/subscriptions.json referans kurunu güncelleme.",
    )
    args = parser.parse_args(argv)

    all_steps = ["fx", "zdr", "prices", "catalog", "hf", "deadlines", "validate", "bundle"]
    selected = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else all_steps

    failures: list[str] = []
    for step in selected:
        try:
            print(f"\n=== [{step}] ===")
            if step == "fx":
                fx_args = [] if args.no_update_subscriptions else ["--update-subscriptions"]
                fetch_fx.main(fx_args)
            elif step == "zdr":
                fetch_zdr_providers.main()
            elif step == "prices":
                fetch_prices.main()
            elif step == "catalog":
                fetch_models_catalog.main()
            elif step == "hf":
                fetch_hf_local.main()
            elif step == "deadlines":
                check_deadlines.main()
            elif step == "validate":
                rc = validate_data.main(["--check-snapshots"])
                if rc != 0:
                    failures.append(step)
            elif step == "bundle":
                build_dashboard_data.main()
            else:
                print(f"Bilinmeyen adım atlandı: {step}")
        except Exception as exc:
            print(f"HATA [{step}]: {exc}", file=sys.stderr)
            failures.append(step)

    if failures:
        print(f"\nPipeline tamamlandı ancak hatalı adımlar var: {failures}", file=sys.stderr)
        return 1

    print("\nPipeline başarıyla tamamlandı.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
