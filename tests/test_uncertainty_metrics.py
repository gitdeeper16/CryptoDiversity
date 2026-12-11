"""Tests for v0.3.0 uncertainty bounds (V3-02)."""

from pathlib import Path

import pytest

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.metrics import (
    affected_implementations_max,
    affected_implementations_min,
    compute_impact_max,
    compute_impact_min,
    compute_impact_scenario,
    compute_uncertainty_bounds,
)

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V3 = FIXTURES / "v0.3.0"
V2B = FIXTURES / "v0.2.0-beta"


# ---------------------------------------------------------------------------
# Regression: min == max == beta when possible is empty
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("config_name", [
    "C1.json", "C4.json", "C6.json", "C8.json", "C9.json", "C10.json",
])
def test_regression_min_max_equal_beta(config_name):
    """With no possible deps, min = max = beta Impact_B+."""
    cfg = load_config(FIXTURES / config_name)
    for impl in {c.implementation for c in cfg.components}:
        s = Scenario(failed_implementations=[impl])
        lo = compute_impact_min(cfg, s)["impact_min"]
        hi = compute_impact_max(cfg, s)["impact_max"]
        beta = compute_impact_scenario(cfg, s)["impact"]
        assert lo == pytest.approx(beta), f"{config_name}: min != beta"
        assert hi == pytest.approx(beta), f"{config_name}: max != beta"


def test_regression_beta_config():
    """deps_valid.json (beta) preserves min = max = beta."""
    cfg = load_config(V2B / "deps_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    lo = compute_impact_min(cfg, s)["impact_min"]
    hi = compute_impact_max(cfg, s)["impact_max"]
    beta = compute_impact_scenario(cfg, s)["impact"]
    assert lo == pytest.approx(beta)
    assert hi == pytest.approx(beta)


# ---------------------------------------------------------------------------
# Bounds ordering
# ---------------------------------------------------------------------------

def test_bounds_ordering():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    lo = compute_impact_min(cfg, s)["impact_min"]
    hi = compute_impact_max(cfg, s)["impact_max"]
    assert 0.0 <= lo <= hi <= 1.0


# ---------------------------------------------------------------------------
# Critical test: full 0-to-1 gap
# ---------------------------------------------------------------------------

def test_critical_zero_to_one_gap():
    """shared-runtime is possible for both paths; not declared for either."""
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    lo = compute_impact_min(cfg, s)["impact_min"]
    hi = compute_impact_max(cfg, s)["impact_max"]
    assert lo == 0.0, f"min should be 0.0, got {lo}"
    assert hi == 1.0, f"max should be 1.0, got {hi}"


# ---------------------------------------------------------------------------
# Affected sets
# ---------------------------------------------------------------------------

def test_affected_min_only_declared():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    # shared-runtime is possible, not declared
    affected = affected_implementations_min(cfg, s)
    assert affected == set()


def test_affected_max_includes_possible():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    affected = affected_implementations_max(cfg, s)
    assert "Lib-A" in affected
    assert "Lib-B" in affected


def test_affected_min_declared_dependency():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["common-crypto-core"])
    affected = affected_implementations_min(cfg, s)
    assert "Lib-A" in affected
    assert "Lib-B" in affected


# ---------------------------------------------------------------------------
# compute_uncertainty_bounds
# ---------------------------------------------------------------------------

def test_uncertainty_bounds_returns_both():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario(failed_dependencies=["shared-runtime"])
    result = compute_uncertainty_bounds(cfg, s)
    assert "impact_min" in result
    assert "impact_max" in result
    assert result["impact_min"] == 0.0
    assert result["impact_max"] == 1.0
    assert isinstance(result["incapable_min"], list)
    assert isinstance(result["incapable_max"], list)


# ---------------------------------------------------------------------------
# Empty scenario
# ---------------------------------------------------------------------------

def test_empty_scenario_both_bounds_zero():
    cfg = load_config(V3 / "uncertainty_valid.json")
    s = Scenario()
    lo = compute_impact_min(cfg, s)["impact_min"]
    hi = compute_impact_max(cfg, s)["impact_max"]
    assert lo == 0.0
    assert hi == 0.0


# ---------------------------------------------------------------------------
# Monotonicity: adding a possible dep can only increase max
# ---------------------------------------------------------------------------

def test_monotonicity_adding_possible():
    cfg = load_config(V3 / "uncertainty_valid.json")
    # First scenario: fail common-crypto-core (declared for both)
    s1 = Scenario(failed_dependencies=["common-crypto-core"])
    # Second: also fail shared-runtime (possible for both)
    s2 = Scenario(failed_dependencies=["common-crypto-core", "shared-runtime"])

    hi1 = compute_impact_max(cfg, s1)["impact_max"]
    hi2 = compute_impact_max(cfg, s2)["impact_max"]
    assert hi2 >= hi1


# ---------------------------------------------------------------------------
# Range
# ---------------------------------------------------------------------------

def test_bounds_in_unit_interval():
    cfg = load_config(V3 / "uncertainty_valid.json")
    for scenario in [
        Scenario(),
        Scenario(failed_dependencies=["common-crypto-core"]),
        Scenario(failed_dependencies=["shared-runtime"]),
        Scenario(failed_dependencies=["common-crypto-core", "shared-runtime"]),
    ]:
        lo = compute_impact_min(cfg, scenario)["impact_min"]
        hi = compute_impact_max(cfg, scenario)["impact_max"]
        assert 0.0 <= lo <= 1.0
        assert 0.0 <= hi <= 1.0
