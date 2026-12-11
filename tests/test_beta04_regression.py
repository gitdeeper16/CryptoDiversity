"""BETA-04: Regression and compatibility.

Verify that Impact_B+ with a single-implementation scenario equals
Impact_B for every configuration in the repository.
"""

from pathlib import Path

import pytest

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.metrics import (
    compute_impact_alpha_as_scenario,
    compute_impl_impact,
)

FIXTURES = Path(__file__).parent / "fixtures" / "configs"


def _all_valid_configs():
    """Return all valid configuration files (not in invalid/)."""
    files = []
    for p in FIXTURES.rglob("*.json"):
        if "invalid" in p.parts:
            continue
        if "v0.2.0-beta" in p.parts:
            continue  # covered separately
        files.append(p)
    return sorted(files)


@pytest.mark.parametrize("config_path", _all_valid_configs())
def test_regression_alpha_equivalence(config_path):
    """For every implementation, Impact_B+ == Impact_B."""
    cfg = load_config(config_path)
    for impl in {c.implementation for c in cfg.components}:
        alpha = compute_impl_impact(cfg, impl)["impact"]
        scenario = compute_impact_alpha_as_scenario(cfg, impl)["impact"]
        assert scenario == pytest.approx(alpha), (
            f"{config_path.name}: impl={impl}, "
            f"alpha={alpha}, scenario={scenario}"
        )


def test_v2b_config_regression():
    """v0.2.0-beta deps_valid.json also preserves alpha equivalence."""
    cfg = load_config(FIXTURES / "v0.2.0-beta" / "deps_valid.json")
    for impl in {c.implementation for c in cfg.components}:
        alpha = compute_impl_impact(cfg, impl)["impact"]
        scenario = compute_impact_alpha_as_scenario(cfg, impl)["impact"]
        assert scenario == pytest.approx(alpha)


def test_empty_scenario_zero():
    """Empty scenario yields Impact_B+ = 0 for all configurations."""
    from cryptodiversity.metrics import compute_impact_scenario
    for config_path in _all_valid_configs():
        cfg = load_config(config_path)
        result = compute_impact_scenario(cfg, Scenario())
        assert result["impact"] == 0.0, (
            f"{config_path.name}: empty scenario gave {result['impact']}"
        )
