"""Tests for v0.3.0 dependency_uncertainty (V3-01)."""

from pathlib import Path

import pytest

from cryptodiversity.config import (
    Configuration,
    Component,
    DependencyUncertaintyEntry,
    load_config,
)
from cryptodiversity.validate import validate_config

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V3 = FIXTURES / "v0.3.0"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def test_load_valid_uncertainty():
    cfg = load_config(V3 / "uncertainty_valid.json")
    assert "Lib-A" in cfg.dependency_uncertainty
    assert cfg.dependency_uncertainty["Lib-A"].declared == ["common-crypto-core"]
    assert cfg.dependency_uncertainty["Lib-A"].possible == ["shared-runtime", "shared-compiler"]


def test_load_without_uncertainty_defaults_to_empty():
    cfg = load_config(FIXTURES / "C1.json")
    assert cfg.dependency_uncertainty == {}


def test_load_uncertainty_with_empty_possible():
    cfg = load_config(V3 / "uncertainty_valid.json")
    # Lib-B has only one possible
    assert cfg.dependency_uncertainty["Lib-B"].possible == ["shared-runtime"]


# ---------------------------------------------------------------------------
# Validation: valid
# ---------------------------------------------------------------------------

def test_valid_uncertainty_passes():
    cfg = load_config(V3 / "uncertainty_valid.json")
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH" not in codes
    assert "DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION" not in codes
    assert "DEPENDENCY_UNCERTAINTY_DUPLICATE" not in codes
    assert "DEPENDENCY_UNCERTAINTY_INVALID_NAME" not in codes


# ---------------------------------------------------------------------------
# Validation: error codes
# ---------------------------------------------------------------------------

def _make_cfg_with_uncertainty(unc, impl_deps=None):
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
        implementation_dependencies=impl_deps or {},
        dependency_uncertainty=unc,
    )


def test_unknown_implementation_in_uncertainty():
    cfg = _make_cfg_with_uncertainty({
        "Unknown-Lib": DependencyUncertaintyEntry(declared=[], possible=["x"]),
    })
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION" in codes


def test_duplicate_declared():
    cfg = _make_cfg_with_uncertainty({
        "Lib-A": DependencyUncertaintyEntry(
            declared=["dep-x", "dep-x"],
            possible=[],
        ),
    })
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_DUPLICATE" in codes


def test_duplicate_possible():
    cfg = _make_cfg_with_uncertainty({
        "Lib-A": DependencyUncertaintyEntry(
            declared=[],
            possible=["dep-x", "dep-x"],
        ),
    })
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_DUPLICATE" in codes


def test_empty_declared_name():
    cfg = _make_cfg_with_uncertainty({
        "Lib-A": DependencyUncertaintyEntry(declared=[""], possible=[]),
    })
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_INVALID_NAME" in codes


def test_whitespace_possible_name():
    cfg = _make_cfg_with_uncertainty({
        "Lib-A": DependencyUncertaintyEntry(declared=[], possible=["   "]),
    })
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_INVALID_NAME" in codes


def test_declared_mismatch():
    cfg = _make_cfg_with_uncertainty(
        unc={
            "Lib-A": DependencyUncertaintyEntry(
                declared=["dep-x"],
                possible=[],
            ),
        },
        impl_deps={"Lib-A": ["dep-y"]},
    )
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH" in codes


def test_declared_matches_impl_deps():
    cfg = _make_cfg_with_uncertainty(
        unc={
            "Lib-A": DependencyUncertaintyEntry(
                declared=["dep-x"],
                possible=[],
            ),
        },
        impl_deps={"Lib-A": ["dep-x"]},
    )
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH" not in codes


# ---------------------------------------------------------------------------
# Backward compatibility
# ---------------------------------------------------------------------------

def test_v010_configs_still_valid():
    for name in ["C1.json", "C4.json", "C6.json", "C8.json"]:
        cfg = load_config(FIXTURES / name)
        errors = validate_config(cfg)
        codes = [e.code for e in errors]
        assert "DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION" not in codes


def test_beta_configs_still_valid():
    cfg = load_config(FIXTURES / "v0.2.0-beta" / "deps_valid.json")
    errors = validate_config(cfg)
    codes = [e.code for e in errors]
    assert "DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION" not in codes
