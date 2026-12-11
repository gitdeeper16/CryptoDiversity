"""V4 regression: v0.1.0–v0.3.0 behavior must be preserved."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = Path(__file__).parent / "fixtures" / "configs"


def _configs_in(directory):
    return sorted(Path(directory).glob("*.json"))


@pytest.mark.parametrize("path", _configs_in(FIXTURES / "v0.3.0"))
def test_v3_configs_correlation_none(path):
    cfg = load_config(path)
    report = analyze(cfg, with_correlation=True)
    assert report.correlation is None
    d = report_to_dict(report)
    assert d["correlation"] is None
    assert isinstance(d["hhi"], float)


@pytest.mark.parametrize("path", _configs_in(FIXTURES / "v0.2.0-beta"))
def test_v2beta_configs_still_work(path):
    cfg = load_config(path)
    report = analyze(cfg)
    assert report.correlation is None


@pytest.mark.parametrize("path", _configs_in(FIXTURES))
def test_all_top_level_configs_still_valid(path):
    """Every top-level config still loads and validates without correlation."""
    cfg = load_config(path)
    report = analyze(cfg)
    assert report.correlation is None
