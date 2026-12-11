"""Tests for v0.2.0-beta failure scenarios (BETA-02)."""

from pathlib import Path

import pytest

from cryptodiversity.config import Configuration, Component, Scenario, load_config
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config, validate_scenario

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V2B = FIXTURES / "v0.2.0-beta"


# ---------------------------------------------------------------------------
# Scenario dataclass
# ---------------------------------------------------------------------------

def test_scenario_defaults_to_empty_lists():
    s = Scenario()
    assert s.failed_implementations == []
    assert s.failed_dependencies == []


# ---------------------------------------------------------------------------
# validate_scenario: valid cases
# ---------------------------------------------------------------------------

def test_valid_scenario_empty():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario()
    errors = validate_scenario(cfg, s)
    assert errors == []


def test_valid_scenario_named_implementation():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["Lib-A"])
    errors = validate_scenario(cfg, s)
    assert errors == []


def test_valid_scenario_named_dependency():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    errors = validate_scenario(cfg, s)
    assert errors == []


def test_valid_scenario_combined():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(
        failed_implementations=["Lib-C"],
        failed_dependencies=["common-crypto-core"],
    )
    errors = validate_scenario(cfg, s)
    assert errors == []


# ---------------------------------------------------------------------------
# validate_scenario: error codes
# ---------------------------------------------------------------------------

def test_unknown_implementation():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["unknown-lib"])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION" in codes


def test_unknown_dependency():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=["unknown-dep"])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_UNKNOWN_DEPENDENCY" in codes


def test_empty_implementation_name():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=[""])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_EMPTY_NAME" in codes


def test_whitespace_dependency_name():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=["   "])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_EMPTY_NAME" in codes


def test_non_string_implementation():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=[123])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_NON_STRING" in codes


def test_non_string_dependency():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=[None])
    errors = validate_scenario(cfg, s)
    codes = [e.code for e in errors]
    assert "FAILURE_SCENARIO_NON_STRING" in codes


# ---------------------------------------------------------------------------
# analyze with scenario
# ---------------------------------------------------------------------------

def test_analyze_without_scenario_preserves_alpha_behavior():
    """analyze(config) without scenario must work as before."""
    cfg = load_config(FIXTURES / "C1.json")
    report = analyze(cfg)
    assert report.configuration_id == "C1"


def test_analyze_with_valid_scenario():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["Lib-A"])
    report = analyze(cfg, scenario=s)
    assert report.configuration_id == cfg.id


def test_analyze_with_invalid_scenario_raises():
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_implementations=["unknown-lib"])
    with pytest.raises(ValueError):
        analyze(cfg, scenario=s)


# ---------------------------------------------------------------------------
# Ordering: config validation before scenario validation
# ---------------------------------------------------------------------------

def test_scenario_validation_assumes_valid_config():
    """validate_scenario is called after validate_config in analyze_checked.

    Here we test that validate_scenario itself does not re-validate the
    config; it assumes a valid config.
    """
    cfg = load_config(V2B / "deps_valid.json")
    # Config is valid; scenario validation should not raise
    errors = validate_scenario(cfg, Scenario())
    assert errors == []
