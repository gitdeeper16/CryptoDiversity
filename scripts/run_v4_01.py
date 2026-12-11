#!/usr/bin/env python3
"""V4-01: Independent vs Correlated — Hidden Resilience Loss.

Config A: two components, two independent runtimes.
Config B: same two components, same two runtimes, but declared as one
          shared failure unit.

A cannot represent the shared failure; B can. The gap between A's
implicit upper bound and B's explicit bound is the resilience loss
hidden by independent modeling.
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
    print("V4-01: Independent vs Correlated — Hidden Resilience Loss")
    print("=" * 78)

    # A
    result_a = run_one("A", FIXTURES / "v401_A.json")
    if result_a is None:
        return 1
    report_a, dict_a = result_a
    (REPORTS / "v4_01_A.json").write_text(
        json.dumps(dict_a, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print()
    print("--- A: independent ---")
    print(f"  correlation: {dict_a['correlation']}")
    print(f"  HHI: {dict_a['hhi']:.4f}")

    # B
    result_b = run_one("B", FIXTURES / "v401_B.json")
    if result_b is None:
        return 1
    report_b, dict_b = result_b
    (REPORTS / "v4_01_B.json").write_text(
        json.dumps(dict_b, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print()
    print("--- B: correlated ---")
    print(f"  correlation.num_groups: {dict_b['correlation']['num_groups']}")
    print(f"  correlation.max_impact: {dict_b['correlation']['max_impact']}")
    print(f"  correlation.max_group: {dict_b['correlation']['max_group']}")
    print(f"  correlation.combined_impact: {dict_b['correlation']['combined_impact']}")
    for g in dict_b["correlation"]["per_group"]:
        print(f"    {g['group']}: impact={g['impact']}, incapable={g['incapable_components']}")

    # Summary
    summary = {
        "experiment": "V4-01",
        "description": "Independent vs correlated failure units",
        "A": {
            "id": dict_a["configuration_id"],
            "correlation": dict_a["correlation"],
            "interpretation": "No shared failure unit modeled. Independent upper bound.",
        },
        "B": {
            "id": dict_b["configuration_id"],
            "correlation": dict_b["correlation"],
            "interpretation": "Declared shared failure unit. Correlated upper bound.",
        },
        "gap": {
            "independent_bound": 0.5,
            "correlated_bound": 1.0,
            "hidden_loss": 0.5,
            "note": (
                "A reader using only the independent model would bound "
                "single-failure impact at 0.5. The correlated model shows "
                "the true bound is 1.0 for one shared failure event."
            ),
        },
    }
    (REPORTS / "v4_01_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print()
    print("Files written:")
    print(f"  {REPORTS / 'v4_01_A.json'}")
    print(f"  {REPORTS / 'v4_01_B.json'}")
    print(f"  {REPORTS / 'v4_01_summary.json'}")
    print()
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
