#!/usr/bin/env python3
"""V6-01: Quantum Resource Exposure experiment.

Four configurations:
  A. qr_valid.json, no quantum_budget  -> not_evaluable, coverage=0
  B. qr_valid.json, tiny budget         -> exposure=0.0, coverage=1.0
  C. qr_valid.json, huge budget         -> exposure=1.0, coverage=1.0
  D. qr_no_field.json, huge budget      -> not_evaluable, coverage=0.0

The experiment shows three distinct outcomes of the metric:
  - not_evaluable (no budget or no estimates)
  - 0.0 (budget too small)
  - 1.0 (budget large enough)

No timeline. No probability. No breakability claim.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = ROOT / "tests" / "fixtures" / "configs" / "v0.6.0"
REPORTS = ROOT / "reports"


def run_one(name, path, budget):
    """Load config, optionally override budget, run analyze."""
    cfg = load_config(path)
    # Override budget (analyze reads cfg.quantum_budget)
    if budget is not None:
        cfg.quantum_budget = dict(budget)
    errs = validate_config(cfg)
    if errs:
        print(f"FAIL: {name} invalid: {[(e.code, e.message) for e in errs]}")
        return None
    report = analyze(cfg, with_quantum_exposure=True)
    return report, report_to_dict(report)


def summarize(report_dict):
    qe = report_dict["quantum_exposure"]
    return {
        "exposure": qe["exposure"],
        "coverage": qe["coverage"],
        "n_components": qe["n_components"],
        "n_comparable": qe["n_comparable"],
        "n_within": qe["n_within"],
        "n_exceeds": qe["n_exceeds"],
        "n_not_comparable": qe["n_not_comparable"],
    }


def main():
    REPORTS.mkdir(exist_ok=True)

    print("=" * 78)
    print("V6-01: Quantum Resource Exposure — Four Scenarios")
    print("=" * 78)

    scenarios = [
        ("A_no_budget", "qr_valid.json", None),
        ("B_tiny_budget", "qr_valid.json", {"logical_qubits": 100}),
        ("C_huge_budget", "qr_valid.json", {
            "logical_qubits": 2000,
            "t_depth": 10000,
            "t_count": 100000,
        }),
        ("D_no_estimates", "qr_no_field.json", {"logical_qubits": 10000}),
    ]

    all_summaries = {}
    all_dicts = {}

    for name, fixture, budget in scenarios:
        path = FIXTURES / fixture
        result = run_one(name, path, budget)
        if result is None:
            continue
        report, d = result
        s = summarize(d)
        all_summaries[name] = s
        all_dicts[name] = d

        print()
        print(f"--- {name} ({fixture}) ---")
        print(f"  budget: {d['quantum_exposure']['budget']}")
        print(f"  exposure: {s['exposure']}")
        print(f"  coverage: {s['coverage']}")
        print(f"  n_components: {s['n_components']}")
        print(f"  n_comparable: {s['n_comparable']}")
        print(f"  n_within: {s['n_within']}")
        print(f"  n_exceeds: {s['n_exceeds']}")
        print(f"  n_not_comparable: {s['n_not_comparable']}")
        # per-component reasons
        for c in d["quantum_exposure"]["per_component"]:
            if c["reason"]:
                print(f"    [{c['component_id']}] {c['outcome']}: {c['reason']}")

    # Write individual reports
    for name, d in all_dicts.items():
        (REPORTS / f"v6_01_{name}.json").write_text(
            json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # Summary
    summary = {
        "experiment": "V6-01",
        "description": "Quantum resource exposure — four scenarios",
        "scenarios": all_summaries,
        "notes": [
            "A: no budget declared -> not_evaluable, coverage=0",
            "B: tiny budget -> exposure=0.0, coverage=1.0 (component exceeds)",
            "C: huge budget -> exposure=1.0, coverage=1.0 (component within)",
            "D: no estimates -> not_evaluable, coverage=0 (no quantum_resources)",
            "not_evaluable is not 0.0; coverage distinguishes coverage from exposure",
        ],
    }
    (REPORTS / "v6_01_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print()
    print("Files written:")
    for name in all_dicts:
        print(f"  {REPORTS / f'v6_01_{name}.json'}")
    print(f"  {REPORTS / 'v6_01_summary.json'}")
    print()
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
