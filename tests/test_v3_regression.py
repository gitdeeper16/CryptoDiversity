"""V3-04: Regression and compatibility for v0.3.0."""

from pathlib import Path

import pytest

from cryptodiversity.config import Scenario, load_config
from cryptodiversity.metrics import (
    compute_impact_max,
    compute_impact_min,
    compute_impact_scenario,
)
from cryptodiversity.report import analyze

FIXTURES = Path(__file__).parent / "fixtures" / "configs"


def _all_valid_configs():
    """All valid configuration files (not in invalid/)."""
    files = []
    for p in FIXTURES.rglob("*.json"):
        if "invalid" in p.parts:
            continue
        if "v0.3.0" in p.parts:
            continue  # v0.3.0 has possible deps; covered separately
        files.append(p)
    return sorted(files)


@pytest.mark.parametrize("config_path", _all_valid_configs())
def test_regression_min_max_equal_beta(config_path):
    """With no possible deps, min = max = beta Impact_B+."""
    cfg = load_config(config_path)
    for impl in {c.implementation for c in cfg.components}:
        s = Scenario(failed_implementations=[impl])
        lo = compute_impact_min(cfg, s)["impact_min"]
        hi = compute_impact_max(cfg, s)["impact_max"]
        beta = compute_impact_scenario(cfg, s)["impact"]
        assert lo == pytest.approx(beta), f"{config_path.name}: impl={impl} min!=beta"
        assert hi == pytest.approx(beta), f"{config_path.name}: impl={impl} max!=beta"


@pytest.mark.parametrize("config_path", _all_valid_configs())
def test_regression_empty_scenario(config_path):
    """Empty scenario yields Impact_min = Impact_max = 0."""
    cfg = load_config(config_path)
    s = Scenario()
    lo = compute_impact_min(cfg, s)["impact_min"]
    hi = compute_impact_max(cfg, s)["impact_max"]
    assert lo == 0.0
    assert hi == 0.0


@pytest.mark.parametrize("config_path", _all_valid_configs())
def test_regression_analyze_without_bounds(config_path):
    """analyze(config) and analyze(config, scenario) unchanged."""
    cfg = load_config(config_path)
    r1 = analyze(cfg)
    assert r1.scenario_impact is None
    assert r1.uncertainty_bounds is None

    impl = next(iter({c.implementation for c in cfg.components}))
    s = Scenario(failed_implementations=[impl])
    r2 = analyze(cfg, scenario=s)
    assert r2.scenario_impact is not None
    assert r2.uncertainty_bounds is None
