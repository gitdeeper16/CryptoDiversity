#!/usr/bin/env python3
"""D-003: Type B Isolation — Implementation Exposure and Failure Impact."""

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

CONFIGS = ["C8", "C9", "C10", "C9_var"]


def main():
    REPORTS.mkdir(exist_ok=True)
    all_reports = {}
    failures = []

    print("=" * 78)
    print("D-003: Type B Isolation — Implementation Exposure and Failure Impact")
    print("=" * 78)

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

        print()
        print(f"--- {name} ---")
        print(f"  HHI = {report.hhi:.4f}")
        print("  Type A (family_impact):")
        for fam in sorted(report.family_impact.keys()):
            fi = report.family_impact[fam]
            print(f"    {fam}: impact={fi.impact:.4f}, incapable={fi.incapable_components}")
        print("  Type B (implementation_exposure):")
        for impl in sorted(report.implementation_exposure.keys()):
            ie = report.implementation_exposure[impl]
            print(f"    {impl}: exposure={ie.exposure:.4f}, dependent={ie.dependent_components}")
        print("  Type B (implementation_impact):")
        for ii in sorted(report.implementation_impact, key=lambda x: x.implementation):
            print(f"    {ii.implementation}: impact={ii.impact:.4f}, incapable={ii.incapable_components}")

    print()
    print("=" * 78)
    print("Verification")
    print("=" * 78)

    by_name = all_reports

    # [1] HHI identical across all configs
    hhi_values = {name: by_name[name]["hhi"] for name in CONFIGS}
    hhi_identical = all(abs(h - hhi_values["C8"]) < 1e-9 for h in hhi_values.values())
    print(f"[1] HHI identical across C8/C9/C10/C9_var:     {hhi_identical}")

    # [2] Type A Impact identical across all configs
    impact_a_identical = True
    for name in CONFIGS:
        for fam in ("LAT", "COD", "HASH"):
            a_val = by_name["C8"]["family_impact"][fam]["impact"]
            b_val = by_name[name]["family_impact"][fam]["impact"]
            if abs(a_val - b_val) > 1e-9:
                impact_a_identical = False
    print(f"[2] Type A Impact identical across configs:    {impact_a_identical}")

    # [3-5] Implementation counts
    c9_impls = list(by_name["C9"]["implementation_exposure"].keys())
    c10_impls = list(by_name["C10"]["implementation_exposure"].keys())
    c9var_impls = list(by_name["C9_var"]["implementation_exposure"].keys())
    c9_has_one = len(c9_impls) == 1
    c10_has_three = len(c10_impls) == 3
    c9var_has_two = len(c9var_impls) == 2
    print(f"[3] C9 has 1 implementation (expected 1):      {c9_has_one}")
    print(f"[4] C10 has 3 implementations (expected 3):    {c10_has_three}")
    print(f"[5] C9_var has 2 implementations (expected 2): {c9var_has_two}")

    # [6] C9 single impl exposure = 1.0
    c9_exp = by_name["C9"]["implementation_exposure"][c9_impls[0]]["exposure"]
    c9_exp_ok = abs(c9_exp - 1.0) < 1e-9
    print(f"[6] C9 single impl exposure = 1.0:             {c9_exp_ok}")

    # [7] C10 each impl exposure = 1/3
    c10_exp_ok = all(
        abs(by_name["C10"]["implementation_exposure"][i]["exposure"] - 1/3) < 1e-9
        for i in c10_impls
    )
    print(f"[7] C10 each impl exposure = 1/3:              {c10_exp_ok}")

    # [8] C9_var exposures
    c9var_exposures = {
        i: by_name["C9_var"]["implementation_exposure"][i]["exposure"]
        for i in c9var_impls
    }
    c9var_ok = (
        abs(c9var_exposures.get("shared-build-ab", 0) - 2/3) < 1e-9
        and abs(c9var_exposures.get("independent-build-c", 0) - 1/3) < 1e-9
    )
    print(f"[8] C9_var shared=2/3, independent=1/3:       {c9var_ok}")

    # [9] Exposure == Impact in v0.1.0
    exp_imp_equal = True
    for name in CONFIGS:
        for impl in by_name[name]["implementation_exposure"]:
            exp = by_name[name]["implementation_exposure"][impl]["exposure"]
            imp = next(
                ii["impact"] for ii in by_name[name]["implementation_impact"]
                if ii["implementation"] == impl
            )
            if abs(exp - imp) > 1e-9:
                exp_imp_equal = False
    print(f"[9] Exposure == Impact in v0.1.0 for all:     {exp_imp_equal}")

    # Write reports
    (REPORTS / "d003_baseline.json").write_text(
        json.dumps(all_reports, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    summary = {
        "hhi_identical": hhi_identical,
        "type_a_impact_identical": impact_a_identical,
        "c9_one_impl": c9_has_one,
        "c10_three_impls": c10_has_three,
        "c9_var_two_impls": c9var_has_two,
        "c9_exposure_1": c9_exp_ok,
        "c10_exposure_third": c10_exp_ok,
        "c9_var_exposures_ok": c9var_ok,
        "exposure_equals_impact_numerically": exp_imp_equal,
    }
    (REPORTS / "d003_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print()
    all_ok = (
        hhi_identical
        and impact_a_identical
        and c9_has_one
        and c10_has_three
        and c9var_has_two
        and c9_exp_ok
        and c10_exp_ok
        and c9var_ok
        and exp_imp_equal
        and not failures
    )

    if all_ok:
        print("D-003: PASS — ready to freeze")
        return 0
    print("D-003: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
