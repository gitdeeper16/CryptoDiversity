#!/usr/bin/env python3
"""V5-01: Disjoint vs Overlapping — Representational Gain.

Two configurations, identical except for the membership of
`provider-stack`:

  A (disjoint):    provider-stack = [provider-C]
  B (overlapping): provider-stack = [runtime-B, provider-C]

In A, provider-stack can only disable C.
In B, provider-stack can disable B and C (because B is a member).

The combined impact (all groups) is the same in both: A, B, C.
The per-group impact of provider-stack is strictly greater in B.

The gap is the representational gain of overlap.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = ROOT / "tests" / "fixtures" / "configs" / "v0.4.0"
REPORTS = ROOT / "reports"


def run_one(name, path):
    cfg = load_config(path)
    errs = validate_config(cfg)
    if errs:
        print(f"FAIL: {name} invalid: {[(e.code, e.message) for e in errs]}")
        return None
    report = analyze(cfg, with_correlation=True)
    return report, report_to_dict(report)


def main():
    REPORTS.mkdir(exist_ok=True)

    print("=" * 78)
    print("V5-01: Disjoint vs Overlapping — Representational Gain")
    print("=" * 78)

    # A — disjoint
    result_a = run_one("A", FIXTURES / "v501_disjoint.json")
    if result_a is None:
        return 1
    report_a, dict_a = result_a
    (REPORTS / "v5_01_disjoint.json").write_text(
        json.dumps(dict_a, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print()
    print("--- A: disjoint ---")
    print(f"  num_groups: {dict_a['correlation']['num_groups']}")
    print(f"  max_impact: {dict_a['correlation']['max_impact']}")
    print(f"  max_group: {dict_a['correlation']['max_group']}")
    print(f"  combined_impact: {dict_a['correlation']['combined_impact']}")
    for g in dict_a["correlation"]["per_group"]:
        print(f"    {g['group']}: impact={g['impact']}, incapable={g['incapable_components']}")

    # B — overlapping
    result_b = run_one("B", FIXTURES / "v501_overlap.json")
    if result_b is None:
        return 1
    report_b, dict_b = result_b
    (REPORTS / "v5_01_overlap.json").write_text(
        json.dumps(dict_b, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print()
    print("--- B: overlapping ---")
    print(f"  num_groups: {dict_b['correlation']['num_groups']}")
    print(f"  max_impact: {dict_b['correlation']['max_impact']}")
    print(f"  max_group: {dict_b['correlation']['max_group']}")
    print(f"  combined_impact: {dict_b['correlation']['combined_impact']}")
    for g in dict_b["correlation"]["per_group"]:
        print(f"    {g['group']}: impact={g['impact']}, incapable={g['incapable_components']}")

    # Gap
    print()
    print("--- Gap ---")
    ps_a = next(g for g in dict_a["correlation"]["per_group"] if g["group"] == "provider-stack")
    ps_b = next(g for g in dict_b["correlation"]["per_group"] if g["group"] == "provider-stack")
    print(f"  Impact_corr(provider-stack) A: {ps_a['impact']}")
    print(f"  Impact_corr(provider-stack) B: {ps_b['impact']}")
    print(f"  Gap: {ps_b['impact'] - ps_a['impact']}")
    print(f"  Combined impact A: {dict_a['correlation']['combined_impact']}")
    print(f"  Combined impact B: {dict_b['correlation']['combined_impact']}")

    summary = {
        "experiment": "V5-01",
        "description": "Disjoint vs overlapping correlation groups",
        "A_disjoint": {
            "id": dict_a["configuration_id"],
            "num_groups": dict_a["correlation"]["num_groups"],
            "max_impact": dict_a["correlation"]["max_impact"],
            "max_group": dict_a["correlation"]["max_group"],
            "combined_impact": dict_a["correlation"]["combined_impact"],
            "provider_stack": {
                "impact": ps_a["impact"],
                "incapable_components": ps_a["incapable_components"],
            },
        },
        "B_overlapping": {
            "id": dict_b["configuration_id"],
            "num_groups": dict_b["correlation"]["num_groups"],
            "max_impact": dict_b["correlation"]["max_impact"],
            "max_group": dict_b["correlation"]["max_group"],
            "combined_impact": dict_b["correlation"]["combined_impact"],
            "provider_stack": {
                "impact": ps_b["impact"],
                "incapable_components": ps_b["incapable_components"],
            },
        },
        "gap": {
            "provider_stack_A": ps_a["impact"],
            "provider_stack_B": ps_b["impact"],
            "delta": ps_b["impact"] - ps_a["impact"],
            "note": (
                "Overlap allows provider-stack to disable runtime-B, "
                "which cannot be represented by disjoint groups. "
                "The combined impact (union) is the same in both."
            ),
        },
    }
    (REPORTS / "v5_01_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print()
    print("Files written:")
    print(f"  {REPORTS / 'v5_01_disjoint.json'}")
    print(f"  {REPORTS / 'v5_01_overlap.json'}")
    print(f"  {REPORTS / 'v5_01_summary.json'}")
    print()
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
