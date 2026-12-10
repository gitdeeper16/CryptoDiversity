#!/usr/bin/env python3
"""D-002: HHI vs Functional Resilience under Substitute Diversity."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.report import analyze, report_to_dict
from cryptodiversity.metrics import compute_capable_under

FIXTURES = ROOT / "tests" / "fixtures" / "configs"
REPORTS = ROOT / "reports"

CONFIGS = ["C6_0", "C6_1", "C6_2", "C6_3"]


def main():
    REPORTS.mkdir(exist_ok=True)
    all_reports = {}
    summary = []
    failures = []

    print("=" * 78)
    print("D-002: HHI vs Functional Resilience under Substitute Diversity")
    print("=" * 78)
    print()
    print(f"{'Config':<8} {'HHI':>8} {'Impact(LAT)':>12} {'Impact(COD)':>12} {'C cap(LAT)':>12}")
    print("-" * 78)

    for name in CONFIGS:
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
        impact_lat = report.family_impact["LAT"].impact
        impact_cod = report.family_impact["COD"].impact
        capable = compute_capable_under(cfg)
        c_capable = capable["C"]["LAT"]

        print(f"{name:<8} {hhi:>8.4f} {impact_lat:>12.4f} {impact_cod:>12.4f} {str(c_capable):>12}")

        summary.append({
            "config": name,
            "hhi": hhi,
            "impact_lat": impact_lat,
            "impact_cod": impact_cod,
            "c_capable_under_lat": c_capable,
        })

    print()
    print("=" * 78)
    print("Verification")
    print("=" * 78)

    by_name = {s["config"]: s for s in summary}

    hhi_values = [s["hhi"] for s in summary]
    hhi_constant = all(abs(h - hhi_values[0]) < 1e-9 for h in hhi_values)
    print(f"HHI constant across configs:      {hhi_constant}")

    exp_lat = {"C6_0": 2/3, "C6_1": 1/3, "C6_2": 1/3, "C6_3": 1/3}
    lat_ok = all(abs(s["impact_lat"] - exp_lat[s["config"]]) < 1e-9 for s in summary)
    print(f"Impact(LAT) matches expected:     {lat_ok}")

    tri_equal = (
        abs(by_name["C6_1"]["impact_lat"] - by_name["C6_2"]["impact_lat"]) < 1e-9
        and abs(by_name["C6_2"]["impact_lat"] - by_name["C6_3"]["impact_lat"]) < 1e-9
    )
    print(f"C6_1 == C6_2 == C6_3 (Impact):    {tri_equal}")

    diff_0_1 = abs(by_name["C6_0"]["impact_lat"] - by_name["C6_1"]["impact_lat"]) > 1e-9
    print(f"C6_0 != C6_1 (Impact):            {diff_0_1}")

    cap_0 = by_name["C6_0"]["c_capable_under_lat"]
    cap_1 = by_name["C6_1"]["c_capable_under_lat"]
    print(f"C capable under LAT: C6_0={cap_0}, C6_1={cap_1}")

    (REPORTS / "d002_baseline.json").write_text(
        json.dumps(all_reports, indent=2, ensure_ascii=False), encoding="utf-8")
    (REPORTS / "d002_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print()
    all_ok = hhi_constant and lat_ok and tri_equal and diff_0_1 and not failures
    if all_ok:
        print("D-002: PASS — ready to freeze")
        return 0
    print("D-002: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
