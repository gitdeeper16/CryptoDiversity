"""Tests for v0.2.0-beta implementation_dependencies (BETA-01)."""

from pathlib import Path

import pytest

from cryptodiversity.config import Configuration, Component, load_config
from cryptodiversity.validate import validate_config

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V2B = FIXTURES / "v0.2.0-beta"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def test_load_valid_dependencies():
    cfg = load_config(V2B / "deps_valid.json")
    assert cfg.implementation_dependencies == {
        "Lib-A": ["common-crypto-core"],
        "Lib-B": ["common-crypto-core"],
        "Lib-C": ["independent-runtime"],
    }


def test_load_without_dependencies_defaults_to_empty():
    cfg = load_config(FIXTURES / "C1.json")
    assert cfg.implementation_dependencies == {}


def test_load_with_empty_dependencies():
    cfg = load_config(FIXTURES / "C1.json")
    assert cfg.implementation_dependencies == {}


# ---------------------------------------------------------------------------
# Validation: valid case
# ---------------------------------------------------------------------------

def test_valid_dependencies_pass_validation():
    cfg = load_config(V2B / "deps_valid.json")
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION" not in codes
    assert "IMPLEMENTATION_DEPENDENCIES_DUPLICATE" not in codes
    assert "IMPLEMENTATION_DEPENDENCIES_INVALID_NAME" not in codes


# ---------------------------------------------------------------------------
# Validation: error codes
# ---------------------------------------------------------------------------

def _make_cfg_with_deps(deps):
    return Configuration(
        id="test",
        description="test",
        components=[
            Component(
                id="A",
                primary_requirement="kem",
                primary_family="LAT",
                primary_family_rationale="test",
                requirements=[],
                implementation="Lib-A",
            )
        ],
        implementation_dependencies=deps,
    )


def test_unknown_implementation_in_deps():
    cfg = _make_cfg_with_deps({"Unknown-Lib": ["dep-x"]})
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION" in codes


def test_duplicate_dependency():
    cfg = _make_cfg_with_deps({"Lib-A": ["dep-x", "dep-x"]})
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_DUPLICATE" in codes


def test_empty_dependency_name():
    cfg = _make_cfg_with_deps({"Lib-A": [""]})
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_INVALID_NAME" in codes


def test_whitespace_dependency_name():
    cfg = _make_cfg_with_deps({"Lib-A": ["   "]})
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_INVALID_NAME" in codes


def test_empty_dependency_list_is_valid():
    cfg = _make_cfg_with_deps({"Lib-A": []})
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_DEPENDENCIES_DUPLICATE" not in codes
    assert "IMPLEMENTATION_DEPENDENCIES_INVALID_NAME" not in codes
    assert "IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION" not in codes


# ---------------------------------------------------------------------------
# Backward compatibility
# ---------------------------------------------------------------------------

def test_v010_configs_still_valid():
    for name in ["C1.json", "C4.json", "C6.json", "C8.json"]:
        cfg = load_config(FIXTURES / name)
        errors = validate_config(cfg)
        codes = [e.code for e in errors]
        assert "IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION" not in codes
