#!/usr/bin/env python3
"""D-004: Alternative implementation paths.

Compare Exposure and Impact_B across three configurations:
- A: single path per requirement.
- B: two paths for the same requirement.
- C: KEM has alternative, SIG does not.

Question: can two configurations with identical Exposure have different
Impact_B because of alternative implementation paths?
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.metrics import (
    compute_all_impl_exposures,
    compute_all_impl_impacts,
    compute_all_impl_resiliences,
)
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config


FIXTURES = Path(__file__).parent.parent / "tests" / "fixtures" / "configs" / "v0.2.0"

CASES = {
    "D004_A": "d004_a_single.json",
    "D004_B": "d004_b_alt.json",
    "D004_C": "d004_c_mixed.json",
}


def main():
    results = {}
    for case_id, filename in CASES.items():
        path = FIXTURES / filename
        cfg = load_config(path)
        errors = validate_config(cfg)
        if errors:
            print(f"ERROR: {case_id} has validation errors:")
            for e in errors:
                print(f"  [{e.code}] {e.location}: {e.message}")
            continue

        report = analyze(cfg)
        exposures = {impl: d["exposure"]
                     for impl, d in compute_all_impl_exposures(cfg).items()}
        impacts = {d["implementation"]: d["impact"]
                   for d in compute_all_impl_impacts(cfg)}
        resiliences = {d["implementation"]: d["resilience"]
                       for d in compute_all_impl_resiliences(cfg)}

        results[case_id] = {
            "exposures": exposures,
            "impacts": impacts,
            "resiliences": resiliences,
            "report_resilience": {
                ir.implementation: ir.resilience
                for ir in report.implementation_resilience
            },
        }

    # --- Report ---
    print("=" * 70)
    print("D-004: Alternative Implementation Paths")
    print("=" * 70)
    print()

    for case_id, data in results.items():
        print(f"--- {case_id} ---")
        print(f"  Exposure:    {data['exposures']}")
        print(f"  Impact_B:    {data['impacts']}")
        print(f"  Resilience:  {data['resiliences']}")
        print()

    print("=" * 70)
    print("Analysis")
    print("=" * 70)
    print()
    print("D004_A: single path -> Exposure(Lib-A) = Impact_B(Lib-A)")
    print("D004_B: two paths   -> Exposure(Lib-A) = 1.0, Impact_B(Lib-A) = 0.0")
    print("D004_C: KEM alt, SIG no alt -> Impact_B(Lib-A) = 1.0 (SIG blocks)")
    print()

    # Save JSON
    out = Path(__file__).parent.parent / "reports" / "d004_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
