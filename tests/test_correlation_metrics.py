"""Tests for v0.4.0 correlation metrics (V4-03)."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.metrics import (
    compute_impact_corr,
    compute_impact_corr_all,
)
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.4.0"


def test_impact_corr_single_group():
    cfg = load_config(FIXTURES / "v401_B.json")
    r = compute_impact_corr(cfg, "shared-runtime")
    assert r["impact"] == 1.0
    assert sorted(r["incapable_components"]) == ["Lib-A", "Lib-B"]
    assert set(r["failed_dependencies"]) == {"runtime-A", "runtime-B"}


def test_impact_corr_all_single_group():
    cfg = load_config(FIXTURES / "v401_B.json")
    r = compute_impact_corr_all(cfg)
    assert r["num_groups"] == 1
    assert r["max_impact"] == 1.0
    assert r["max_group"] == "shared-runtime"
    assert r["combined_impact"] == 1.0
    assert sorted(r["combined_incapable"]) == ["Lib-A", "Lib-B"]


def test_impact_corr_all_empty():
    cfg = load_config(FIXTURES / "v401_A.json")
    r = compute_impact_corr_all(cfg)
    assert r["num_groups"] == 0
    assert r["max_impact"] == 0.0
    assert r["max_group"] is None
    assert r["combined_impact"] == 0.0
    assert r["combined_incapable"] == []


def test_impact_corr_unknown_group():
    cfg = load_config(FIXTURES / "v401_B.json")
    with pytest.raises(KeyError):
        compute_impact_corr(cfg, "nonexistent")


def test_analyze_with_correlation_off_by_default():
    cfg = load_config(FIXTURES / "v401_B.json")
    report = analyze(cfg)
    assert report.correlation is None


def test_analyze_with_correlation_on():
    cfg = load_config(FIXTURES / "v401_B.json")
    report = analyze(cfg, with_correlation=True)
    assert report.correlation is not None
    assert report.correlation.max_impact == 1.0
    assert report.correlation.num_groups == 1
    assert len(report.correlation.per_group) == 1
    assert report.correlation.per_group[0].group == "shared-runtime"


def test_analyze_with_correlation_on_but_no_groups():
    cfg = load_config(FIXTURES / "v401_A.json")
    report = analyze(cfg, with_correlation=True)
    assert report.correlation is None


def test_report_to_dict_correlation_none():
    cfg = load_config(FIXTURES / "v401_A.json")
    report = analyze(cfg, with_correlation=True)
    d = report_to_dict(report)
    assert d["correlation"] is None


def test_report_to_dict_correlation_present():
    cfg = load_config(FIXTURES / "v401_B.json")
    report = analyze(cfg, with_correlation=True)
    d = report_to_dict(report)
    assert d["correlation"] is not None
    assert d["correlation"]["max_impact"] == 1.0
    assert d["correlation"]["max_group"] == "shared-runtime"
    assert d["correlation"]["num_groups"] == 1
    assert len(d["correlation"]["per_group"]) == 1
