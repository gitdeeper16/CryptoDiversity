"""Tests for v0.3.0 uncertainty bounds in Report and CLI (V3-03)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.report import (
    UncertaintyBounds,
    analyze,
    report_to_csv_rows,
    report_to_dict,
    report_to_json,
)

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V3 = FIXTURES / "v0.3.0"

CLI = [sys.executable, "-m", "cryptodiversity.cli"]


def _run(args, cwd=None, env=None):
    import os
    env2 = dict(os.environ)
    env2["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
    if env:
        env2.update(env)
    return subprocess.run(CLI + args, capture_output=True, text=True,
                          env=env2, cwd=cwd)


# ---------------------------------------------------------------------------
# Backward compatibility
# ---------------------------------------------------------------------------

def test_analyze_without_scenario():
    cfg = load_config(V3 / "uncertainty_valid.json")
    report = analyze(cfg)
    assert report.scenario_impact is None
    assert report.uncertainty_bounds is None


def test_analyze_with_scenario_only():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    report = analyze(cfg, scenario=s)
    assert report.scenario_impact is not None
    assert report.uncertainty_bounds is None


# ---------------------------------------------------------------------------
# with_bounds
# ---------------------------------------------------------------------------

def test_analyze_with_bounds():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s, with_bounds=True)
    assert report.uncertainty_bounds is not None
    assert report.uncertainty_bounds.impact_min == 0.0
    assert report.uncertainty_bounds.impact_max == 1.0


def test_with_bounds_without_scenario_raises():
    cfg = load_config(V3 / "uncertainty_valid.json")
    with pytest.raises(ValueError):
        analyze(cfg, with_bounds=True)


# ---------------------------------------------------------------------------
# report_to_dict
# ---------------------------------------------------------------------------

def test_dict_without_bounds():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s)
    d = report_to_dict(report)
    assert "uncertainty_bounds" in d
    assert d["uncertainty_bounds"] is None


def test_dict_with_bounds():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s, with_bounds=True)
    d = report_to_dict(report)
    assert d["uncertainty_bounds"] is not None
    assert d["uncertainty_bounds"]["impact_min"] == 0.0
    assert d["uncertainty_bounds"]["impact_max"] == 1.0
    assert d["uncertainty_bounds"]["incapable_min"] == []
    assert d["uncertainty_bounds"]["incapable_max"] == ["A"]


# ---------------------------------------------------------------------------
# CSV
# ---------------------------------------------------------------------------

def test_csv_without_bounds():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s)
    rows = report_to_csv_rows(report)
    metrics = [r["metric"] for r in rows]
    assert "impact_min" not in metrics
    assert "impact_max" not in metrics


def test_csv_with_bounds():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s, with_bounds=True)
    rows = report_to_csv_rows(report)
    metrics = [r["metric"] for r in rows]
    assert "impact_min" in metrics
    assert "impact_max" in metrics


# ---------------------------------------------------------------------------
# Consistency: Python API == JSON == CSV
# ---------------------------------------------------------------------------

def test_api_json_csv_consistency():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    report = analyze(cfg, scenario=s, with_bounds=True)

    # Python API
    api_min = report.uncertainty_bounds.impact_min
    api_max = report.uncertainty_bounds.impact_max

    # JSON
    d = report_to_dict(report)
    json_min = d["uncertainty_bounds"]["impact_min"]
    json_max = d["uncertainty_bounds"]["impact_max"]

    # CSV
    rows = report_to_csv_rows(report)
    csv_min = next(r["value"] for r in rows if r["metric"] == "impact_min")
    csv_max = next(r["value"] for r in rows if r["metric"] == "impact_max")

    assert api_min == json_min == csv_min
    assert api_max == json_max == csv_max


# ---------------------------------------------------------------------------
# CLI --with-bounds
# ---------------------------------------------------------------------------

def test_cli_with_bounds(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text(json.dumps({
        "failed_dependencies": ["shared-runtime"],
    }), encoding="utf-8")

    result = _run([
        "analyze", str(V3 / "uncertainty_valid.json"),
        "--scenario", str(scenario_file),
        "--with-bounds",
    ])
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["uncertainty_bounds"] is not None
    assert data["uncertainty_bounds"]["impact_min"] == 0.0
    assert data["uncertainty_bounds"]["impact_max"] == 1.0


def test_cli_without_bounds(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text(json.dumps({
        "failed_dependencies": ["shared-runtime"],
    }), encoding="utf-8")

    result = _run([
        "analyze", str(V3 / "uncertainty_valid.json"),
        "--scenario", str(scenario_file),
    ])
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["uncertainty_bounds"] is None


def test_cli_with_bounds_without_scenario():
    result = _run([
        "analyze", str(V3 / "uncertainty_valid.json"),
        "--with-bounds",
    ])
    # Should fail with internal error (ValueError)
    assert result.returncode != 0
    assert "INTERNAL ERROR" in result.stderr or "with_bounds" in result.stderr
