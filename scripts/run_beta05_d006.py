#!/usr/bin/env python3
"""BETA-05: Reproduce D-006 inside the dependency-aware engine.

D-006 was originally an analytical experiment computed outside the
alpha engine (reports/d006_frozen.md). BETA-05 runs the same
configurations through the beta engine and compares the two.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.metrics import (
    compute_impact_scenario,
    compute_impl_impact,
)
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config, validate_scenario


FIXTURES = Path(__file__).parent.parent / "tests" / "fixtures" / "configs" / "v0.2.0-beta"

CASES = {
    "D006_A": "d006_a_independent.json",
    "D006_B": "d006_b_shared.json",
    "D006_C": "d006_c_third_independent.json",
}

# Scenario: fail common-crypto-core (as in the original D-006)
SCENARIO = Scenario(failed_dependencies=["common-crypto-core"])


def main():
    results = {}

    for case_id, filename in CASES.items():
        path = FIXTURES / filename
        cfg = load_config(path)
        cfg_errors = validate_config(cfg)
        if cfg_errors:
            print(f"ERROR: {case_id} has config errors:")
            for e in cfg_errors:
                print(f"  [{e.code}] {e.location}: {e.message}")
            continue

        # If the scenario's dependency doesn't exist in this config,
        # it is empty (no failure). For D006_A there is no shared dep.
        # Validate scenario only if the dependency exists.
        declared = set()
        for deps in cfg.implementation_dependencies.values():
            declared.update(deps)

        if "common-crypto-core" in declared:
            scenario_errors = validate_scenario(cfg, SCENARIO)
            if scenario_errors:
                print(f"ERROR: {case_id} has scenario errors:")
                for e in scenario_errors:
                    print(f"  [{e.code}] {e.location}: {e.message}")
                continue
            scenario = SCENARIO
        else:
            # No dependency to fail: use empty scenario
            scenario = Scenario()

        # Alpha impact for the primary implementation (Lib-A)
        alpha_impact = compute_impl_impact(cfg, "Lib-A")["impact"]

        # Beta impact under scenario
        beta_impact = compute_impact_scenario(cfg, scenario)["impact"]

        # Full report
        report = analyze(cfg, scenario=scenario)

        results[case_id] = {
            "n_components": len(cfg.components),
            "alpha_impact_lib_a": alpha_impact,
            "beta_impact_under_dep_failure": beta_impact,
            "scenario": {
                "failed_implementations": scenario.failed_implementations,
                "failed_dependencies": scenario.failed_dependencies,
            },
            "report_scenario_impact": (
                {
                    "impact": report.scenario_impact.impact,
                    "incapable": report.scenario_impact.incapable_components,
                }
                if report.scenario_impact
                else None
            ),
        }

    # --- Report ---
    print("=" * 74)
    print("BETA-05: D-006 reproduced inside the dependency-aware engine")
    print("=" * 74)
    print()

    for case_id, data in results.items():
        print(f"--- {case_id} ---")
        print(f"  Scenario: {data['scenario']}")
        print(f"  Alpha Impact(Lib-A): {data['alpha_impact_lib_a']}")
        print(f"  Beta Impact(dep failure): {data['beta_impact_under_dep_failure']}")
        print(f"  Report scenario_impact: {data['report_scenario_impact']}")
        print()

    print("=" * 74)
    print("Comparison with D-006 (analytical)")
    print("=" * 74)
    print()
    print("Original D-006 results (reports/d006_summary.json):")
    print("  D006_A: Impact_alpha = 0.0, Impact_shared = 0.0")
    print("  D006_B: Impact_alpha = 0.0, Impact_shared = 1.0")
    print("  D006_C: Impact_alpha = 0.0, Impact_shared = 0.0")
    print()

    for case_id, data in results.items():
        alpha = data["alpha_impact_lib_a"]
        beta = data["beta_impact_under_dep_failure"]
        print(f"{case_id}: alpha={alpha}, beta={beta}")

    # Save JSON
    out = Path(__file__).parent.parent / "reports" / "beta05_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
