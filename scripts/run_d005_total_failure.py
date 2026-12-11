#!/usr/bin/env python3
"""D-005: Total Implementation Failure — Model Boundary Analysis.

All three cases use total implementation failure (v0.2.0 assumption).

Questions:
- Where does Exposure == Impact_B? (D005_A)
- Can a shared implementation affect some components but not others,
  because some have full alternatives? (D005_B — the core case)
- Does a component lose capability if one requirement has no
  alternative, even when other requirements do? (D005_C)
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
    "D005_A": "d005_a_ref.json",
    "D005_B": "d005_b_shared.json",
    "D005_C": "d005_c_multi_req.json",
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
        incapable = {d["implementation"]: d["incapable_components"]
                     for d in compute_all_impl_impacts(cfg)}

        results[case_id] = {
            "n_components": len(cfg.components),
            "exposures": exposures,
            "impacts": impacts,
            "resiliences": resiliences,
            "incapable_components": incapable,
            "report_resilience": {
                ir.implementation: ir.resilience
                for ir in report.implementation_resilience
            },
        }

    # --- Report ---
    print("=" * 70)
    print("D-005: Total Implementation Failure — Model Boundary Analysis")
    print("=" * 70)
    print()

    for case_id, data in results.items():
        print(f"--- {case_id} (N={data['n_components']}) ---")
        print(f"  Exposure:    {data['exposures']}")
        print(f"  Impact_B:    {data['impacts']}")
        print(f"  Resilience:  {data['resiliences']}")
        print(f"  Incapable:   {data['incapable_components']}")
        print()

    # --- Analysis ---
    print("=" * 70)
    print("Analysis")
    print("=" * 70)
    print()
    print("D005_A (reference): no alternatives -> Exposure == Impact_B for Lib-A.")
    print("D005_B (core):     shared Lib-A across A, B, C.")
    print("                   A has alternative (Lib-B) for kem.")
    print("                   B has no alternative.")
    print("                   C has alternative (Lib-C) for sig.")
    print("                   Expected: Exposure(Lib-A) = 1.0")
    print("                             Impact_B(Lib-A) < 1.0 (A and C survive)")
    print("D005_C:            A has kem (alt Lib-B) + sig (no alt).")
    print("                   Expected: Impact_B(Lib-A) = 1.0 (sig blocks)")
    print()

    # Save JSON
    out = Path(__file__).parent.parent / "reports" / "d005_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
