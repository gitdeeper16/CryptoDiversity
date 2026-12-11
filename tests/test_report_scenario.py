"""Tests for v0.2.0-beta scenario impact in Report (BETA-03b)."""

from pathlib import Path

import pytest

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.report import (
    ScenarioImpact,
    analyze,
    report_to_csv_rows,
    report_to_dict,
    report_to_json,
)

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V2B = FIXTURES / "v0.2.0-beta"


# ---------------------------------------------------------------------------
# Backward compatibility
# ---------------------------------------------------------------------------

def test_analyze_without_scenario_has_none():
    cfg = load_config(V2B / "deps_valid.json")
    report = analyze(cfg)
    assert report.scenario_impact is None


def test_report_to_dict_without_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    report = analyze(cfg)
    d = report_to_dict(report)
    assert d["scenario_impact"] is None


# ---------------------------------------------------------------------------
# With scenario
# ---------------------------------------------------------------------------

def test_analyze_with_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    report = analyze(cfg, scenario=s)
    assert report.scenario_impact is not None
    assert report.scenario_impact.failed_dependencies == ["common-crypto-core"]
    assert report.scenario_impact.impact == pytest.approx(2 / 3)


def test_report_to_dict_with_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["Lib-A"])
    report = analyze(cfg, scenario=s)
    d = report_to_dict(report)
    assert d["scenario_impact"] is not None
    assert d["scenario_impact"]["failed_implementations"] == ["Lib-A"]
    assert d["scenario_impact"]["failed_dependencies"] == []
    assert d["scenario_impact"]["impact"] == pytest.approx(1 / 3)


def test_report_to_json_with_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["Lib-A"])
    report = analyze(cfg, scenario=s)
    json_str = report_to_json(report)
    assert "scenario_impact" in json_str
    assert "Lib-A" in json_str


def test_report_to_csv_with_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["Lib-A"])
    report = analyze(cfg, scenario=s)
    rows = report_to_csv_rows(report)
    scenario_rows = [r for r in rows if r["metric"] == "scenario_impact"]
    assert len(scenario_rows) == 1
    assert scenario_rows[0]["value"] == pytest.approx(1 / 3)


def test_report_to_csv_without_scenario_has_no_scenario_rows():
    cfg = load_config(V2B / "deps_valid.json")
    report = analyze(cfg)
    rows = report_to_csv_rows(report)
    scenario_rows = [r for r in rows if r["metric"] == "scenario_impact"]
    assert len(scenario_rows) == 0


# ---------------------------------------------------------------------------
# Invalid scenario still raises
# ---------------------------------------------------------------------------

def test_analyze_with_invalid_scenario_raises():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["unknown-lib"])
    with pytest.raises(ValueError):
        analyze(cfg, scenario=s)
