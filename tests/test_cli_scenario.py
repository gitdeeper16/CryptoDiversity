"""Tests for v0.2.0-beta CLI --scenario (BETA-03c)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V2B = FIXTURES / "v0.2.0-beta"

CLI = [sys.executable, "-m", "cryptodiversity.cli"]


def _run(args, cwd=None, env=None):
    """Run CLI and return (exit_code, stdout, stderr)."""
    import os
    env2 = dict(os.environ)
    env2["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
    if env:
        env2.update(env)
    result = subprocess.run(
        CLI + args,
        capture_output=True,
        text=True,
        env=env2,
        cwd=cwd,
    )
    return result.returncode, result.stdout, result.stderr


# ---------------------------------------------------------------------------
# Valid scenario
# ---------------------------------------------------------------------------

def test_cli_analyze_with_scenario(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text(json.dumps({
        "failed_implementations": ["Lib-A"],
        "failed_dependencies": [],
    }), encoding="utf-8")

    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
        "--scenario", str(scenario_file),
    ])
    assert code == 0
    data = json.loads(out)
    assert data["scenario_impact"] is not None
    assert data["scenario_impact"]["failed_implementations"] == ["Lib-A"]
    assert data["scenario_impact"]["impact"] == pytest.approx(1 / 3)


def test_cli_analyze_without_scenario(tmp_path):
    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
    ])
    assert code == 0
    data = json.loads(out)
    assert data["scenario_impact"] is None


# ---------------------------------------------------------------------------
# Invalid scenario
# ---------------------------------------------------------------------------

def test_cli_analyze_with_unknown_implementation(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text(json.dumps({
        "failed_implementations": ["unknown-lib"],
        "failed_dependencies": [],
    }), encoding="utf-8")

    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
        "--scenario", str(scenario_file),
    ])
    assert code == 1
    assert "INVALID SCENARIO" in err
    assert "FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION" in err


def test_cli_analyze_with_unknown_dependency(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text(json.dumps({
        "failed_implementations": [],
        "failed_dependencies": ["unknown-dep"],
    }), encoding="utf-8")

    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
        "--scenario", str(scenario_file),
    ])
    assert code == 1
    assert "INVALID SCENARIO" in err


# ---------------------------------------------------------------------------
# Malformed scenario file
# ---------------------------------------------------------------------------

def test_cli_analyze_with_missing_scenario_file(tmp_path):
    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
        "--scenario", str(tmp_path / "nope.json"),
    ])
    assert code == 3  # internal error (FileNotFoundError)
    assert "INTERNAL ERROR" in err or "not found" in err.lower()


def test_cli_analyze_with_empty_scenario(tmp_path):
    scenario_file = tmp_path / "scenario.json"
    scenario_file.write_text("{}", encoding="utf-8")

    code, out, err = _run([
        "analyze", str(V2B / "deps_valid.json"),
        "--scenario", str(scenario_file),
    ])
    assert code == 0
    data = json.loads(out)
    assert data["scenario_impact"]["impact"] == 0.0
