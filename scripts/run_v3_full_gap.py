#!/usr/bin/env python3
"""V3-05: The full 0-to-1 uncertainty gap."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.metrics import compute_uncertainty_bounds
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config


FIXTURES = Path(__file__).parent.parent / "tests" / "fixtures" / "configs" / "v0.3.0"


def main():
    path = FIXTURES / "v3_full_gap.json"
    cfg = load_config(path)

    errors = validate_config(cfg)
    if errors:
        print("ERROR: config invalid")
        for e in errors:
            print(f"  [{e.code}] {e.location}: {e.message}")
        return

    scenario = Scenario(failed_dependencies=["shared-dep"])

    bounds = compute_uncertainty_bounds(cfg, scenario)
    report = analyze(cfg, scenario=scenario, with_bounds=True)

    print("=" * 70)
    print("V3-05: Full 0-to-1 Uncertainty Gap")
    print("=" * 70)
    print()
    print(f"Configuration: {cfg.id}")
    print(f"Scenario: failed_dependencies = {scenario.failed_dependencies}")
    print()
    print(f"Impact_min: {bounds['impact_min']}")
    print(f"Impact_max: {bounds['impact_max']}")
    print(f"Incapable (min): {bounds['incapable_min']}")
    print(f"Incapable (max): {bounds['incapable_max']}")
    print()
    print(f"Report.uncertainty_bounds: {report.uncertainty_bounds}")
    print()

    result = {
        "config_id": cfg.id,
        "scenario": {
            "failed_implementations": scenario.failed_implementations,
            "failed_dependencies": scenario.failed_dependencies,
        },
        "impact_min": bounds["impact_min"],
        "impact_max": bounds["impact_max"],
        "incapable_min": bounds["incapable_min"],
        "incapable_max": bounds["incapable_max"],
    }

    out = Path(__file__).parent.parent / "reports" / "v3_full_gap.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
