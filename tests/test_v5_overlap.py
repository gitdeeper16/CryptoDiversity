"""Tests for v0.5.0: overlapping correlation groups."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.metrics import compute_impact_corr_all
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config

FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.4.0"


def test_overlap_config_is_valid():
    """v0.5.0: overlapping groups are valid (E42 removed)."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    errs = validate_config(cfg)
    codes = {e.code for e in errs}
    assert "E42_CORRELATION_GROUP_OVERLAP" not in codes
    assert "E40_CORRELATION_GROUP_EMPTY" not in codes
    assert "E41_CORRELATION_GROUP_UNKNOWN_DEP" not in codes


def test_runtime_stack_alone():
    """runtime-stack failure disables A and B, not C."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    r = compute_impact_corr_all(cfg)
    rs = r["per_group"]["runtime-stack"]
    assert rs["impact"] == pytest.approx(2/3)  # A and B, not C
    assert sorted(rs["incapable_components"]) == ["A", "B"]


def test_provider_stack_alone():
    """provider-stack failure disables B and C (because B is a member)."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    r = compute_impact_corr_all(cfg)
    ps = r["per_group"]["provider-stack"]
    assert ps["impact"] == pytest.approx(2/3)  # B and C
    assert sorted(ps["incapable_components"]) == ["B", "C"]


def test_no_transitive_closure():
    """runtime-stack failure must NOT disable C."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    r = compute_impact_corr_all(cfg)
    rs = r["per_group"]["runtime-stack"]
    assert "C" not in rs["incapable_components"]


def test_max_impact_overlap():
    """max_impact = max(per-group) = 2/3."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    r = compute_impact_corr_all(cfg)
    assert r["max_impact"] == pytest.approx(2/3)


def test_combined_impact_overlap():
    """Combined impact = union of members: A, B, C = 1.0."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    r = compute_impact_corr_all(cfg)
    assert r["combined_impact"] == pytest.approx(1.0)
    assert sorted(r["combined_incapable"]) == ["A", "B", "C"]


def test_disjoint_comparison():
    """Disjoint: provider-stack disables only C, not B."""
    cfg = load_config(FIXTURES / "v501_disjoint.json")
    r = compute_impact_corr_all(cfg)
    ps = r["per_group"]["provider-stack"]
    assert ps["impact"] == pytest.approx(1/3)  # C only
    assert sorted(ps["incapable_components"]) == ["C"]


def test_disjoint_max_impact():
    """Disjoint: runtime-stack = 2/3, provider-stack = 1/3, max = 2/3."""
    cfg = load_config(FIXTURES / "v501_disjoint.json")
    r = compute_impact_corr_all(cfg)
    assert r["max_impact"] == pytest.approx(2/3)
    assert r["max_group"] == "runtime-stack"


def test_union_impact_same_in_both():
    """Both configs: combined impact = 1.0 (A, B, C)."""
    cfg_overlap = load_config(FIXTURES / "v501_overlap.json")
    cfg_disjoint = load_config(FIXTURES / "v501_disjoint.json")
    r_o = compute_impact_corr_all(cfg_overlap)
    r_d = compute_impact_corr_all(cfg_disjoint)
    assert r_o["combined_impact"] == pytest.approx(1.0)
    assert r_d["combined_impact"] == pytest.approx(1.0)


def test_analyze_with_overlap():
    """analyze(with_correlation=True) handles overlap."""
    cfg = load_config(FIXTURES / "v501_overlap.json")
    report = analyze(cfg, with_correlation=True)
    assert report.correlation is not None
    assert report.correlation.num_groups == 2
    assert report.correlation.max_impact == pytest.approx(2/3)
    assert report.correlation.combined_impact == pytest.approx(1.0)
    # Per-group: find provider-stack
    ps = [g for g in report.correlation.per_group if g.group == "provider-stack"][0]
    assert sorted(ps.incapable_components) == ["B", "C"]


def test_v4_configs_still_work():
    """v0.4.0 disjoint configs still produce correct results."""
    cfg = load_config(FIXTURES / "corr_valid.json")
    r = compute_impact_corr_all(cfg)
    assert r["num_groups"] == 2
