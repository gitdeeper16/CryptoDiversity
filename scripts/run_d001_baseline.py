#!/usr/bin/env python3
"""D-001: Baseline HHI/Impact on C1-C10."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = ROOT / "tests" / "fixtures" / "configs"
REPORTS = ROOT / "reports"

EXPECTED = {
    "C1":  {"hhi": 1.0,    "impact": {"LAT": 1.0}},
    "C2":  {"hhi": 1.0,    "impact": {"LAT": 1.0}},
    "C3":  {"hhi": 1.0,    "impact": {"COD": 1.0}},
    "C4":  {"hhi": 1.0,    "impact": {"LAT": 1.0}},
    "C5":  {"hhi": 1.0,    "impact": {"LAT": 1.0}},
    "C6":  {"hhi": 5.0/9,  "impact": {"LAT": 1.0/3, "COD": 1.0/3}},
    "C7":  {"hhi": 5.0/9,  "impact": {"LAT": 1.0/3, "HASH": 1.0/3}},
    "C8":  {"hhi": 1.0/3,  "impact": {"LAT": 1.0/3, "COD": 1.0/3, "HASH": 1.0/3}},
    "C9":  {"hhi": 1.0/3,  "impact": {"LAT": 1.0/3, "COD": 1.0/3, "HASH": 1.0/3}},
    "C10": {"hhi": 1.0/3,  "impact": {"LAT": 1.0/3, "COD": 1.0/3, "HASH": 1.0/3}},
}


def main():
    REPORTS.mkdir(exist_ok=True)
    all_reports = {}
    summary = []
    failures = []

    print("=" * 78)
    print("D-001: Baseline HHI/Impact on C1-C10")
    print("=" * 78)

    for name in sorted(EXPECTED.keys(), key=lambda x: int(x[1:])):
        path = FIXTURES / f"{name}.json"
        cfg = load_config(path)
        errs = validate_config(cfg)
        if errs:
            print(f"FAIL: {name} invalid: {[(e.code, e.message) for e in errs]}")
            failures.append(name)
            continue

        report = analyze(cfg)
        all_reports[name] = report_to_dict(report)

        hhi = report.hhi
        expected_hhi = EXPECTED[name]["hhi"]
        hhi_ok = abs(hhi - expected_hhi) < 1e-9

        impact_ok = True
        for fam, expected_val in EXPECTED[name]["impact"].items():
            actual = report.family_impact[fam].impact
            if abs(actual - expected_val) > 1e-9:
                impact_ok = False
                print(f"  FAIL: {name} Impact({fam}): actual={actual:.6f}, expected={expected_val:.6f}")

        if hhi_ok and impact_ok:
            status = "PASS"
            impact_str = ", ".join(
                f"{fam}={report.family_impact[fam].impact:.4f}"
                for fam in sorted(EXPECTED[name]["impact"])
            )
            print(f"PASS: {name} | HHI={hhi:.4f} | Impact: {impact_str}")
        else:
            status = "FAIL"
            failures.append(name)
            if not hhi_ok:
                print(f"  FAIL: {name} HHI: actual={hhi:.6f}, expected={expected_hhi:.6f}")

        summary.append({
            "config": name,
            "hhi": hhi,
            "hhi_expected": expected_hhi,
            "hhi_ok": hhi_ok,
            "impact_ok": impact_ok,
            "status": status,
        })

    (REPORTS / "d001_baseline.json").write_text(
        json.dumps(all_reports, indent=2, ensure_ascii=False), encoding="utf-8")
    (REPORTS / "d001_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print()
    print(f"Total: {len(summary)} configs")
    print(f"Passed: {len(summary) - len(failures)}")
    print(f"Failed: {len(failures)}")
    if failures:
        print(f"Failed configs: {failures}")
        print()
        print("D-001: FAIL — do not freeze")
        return 1
    print()
    print("D-001: PASS — ready to freeze")
    print(f"Reports: {REPORTS / 'd001_baseline.json'}")
    print(f"Summary: {REPORTS / 'd001_summary.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
