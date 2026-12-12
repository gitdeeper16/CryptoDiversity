"""v0.7.0 — Tests for temporal correlation query functions."""

import pytest

from cryptodiversity.config import (
    Component,
    Configuration,
    CorrelationInterval,
    Requirement,
)
from cryptodiversity.temporal import (
    groups_at,
    affected_at,
    coverage_at,
    change_points,
    TemporalDomainError,
)


def _comp(cid):
    return Component(
        id=cid,
        primary_requirement="KEM",
        primary_family="LAT",
        primary_family_rationale="x",
        requirements=[Requirement(function="KEM", primary=["ML-KEM-768"])],
        implementation="lib1",
    )


def _cfg(comps, intervals, horizon):
    return Configuration(
        id="t", description="t",
        components=comps,
        temporal_horizon=horizon,
        correlation_intervals=intervals,
    )


# ---- groups_at ----

def test_groups_at_basic():
    cfg = _cfg(
        [_comp("c1")],
        [
            CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"]),
            CorrelationInterval(group_id="g2", start=3.0, end=7.0, affected=["c1"]),
        ],
        (0.0, 10.0),
    )
    assert groups_at(cfg, 1.0) == ["g1"]
    assert groups_at(cfg, 4.0) == ["g1", "g2"]
    assert groups_at(cfg, 6.0) == ["g2"]
    assert groups_at(cfg, 9.0) == []


def test_groups_at_boundary_t_min():
    cfg = _cfg(
        [_comp("c1")],
        [CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"])],
        (0.0, 10.0),
    )
    assert groups_at(cfg, 0.0) == ["g1"]


def test_groups_at_end_exclusive():
    cfg = _cfg(
        [_comp("c1")],
        [CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"])],
        (0.0, 10.0),
    )
    assert groups_at(cfg, 4.999) == ["g1"]
    assert groups_at(cfg, 5.0) == []


# ---- affected_at ----

def test_affected_at_union():
    cfg = _cfg(
        [_comp("c1"), _comp("c2")],
        [
            CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"]),
            CorrelationInterval(group_id="g2", start=0.0, end=5.0, affected=["c2"]),
        ],
        (0.0, 10.0),
    )
    assert affected_at(cfg, 1.0) == {"c1", "c2"}


def test_affected_at_no_double_count():
    cfg = _cfg(
        [_comp("c1")],
        [
            CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"]),
            CorrelationInterval(group_id="g2", start=0.0, end=5.0, affected=["c1"]),
        ],
        (0.0, 10.0),
    )
    assert affected_at(cfg, 1.0) == {"c1"}


def test_affected_at_empty_when_no_active():
    cfg = _cfg(
        [_comp("c1")],
        [CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"])],
        (0.0, 10.0),
    )
    assert affected_at(cfg, 8.0) == set()


# ---- coverage_at ----

def test_coverage_at_basic():
    cfg = _cfg(
        [_comp("c1"), _comp("c2"), _comp("c3")],
        [CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1", "c2"])],
        (0.0, 10.0),
    )
    assert coverage_at(cfg, 1.0) == pytest.approx(2 / 3)
    assert coverage_at(cfg, 6.0) == 0.0


def test_coverage_at_zero_components():
    cfg = _cfg(
        [],
        [CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=[])],
        (0.0, 10.0),
    )
    assert coverage_at(cfg, 1.0) == "not_evaluable"


# ---- change_points ----

def test_change_points_basic():
    cfg = _cfg(
        [_comp("c1")],
        [
            CorrelationInterval(group_id="g1", start=0.0, end=5.0, affected=["c1"]),
            CorrelationInterval(group_id="g2", start=3.0, end=7.0, affected=["c1"]),
        ],
        (0.0, 10.0),
    )
    assert change_points(cfg) == [0.0, 3.0, 5.0, 7.0]


def test_change_points_no_active_at_t_min():
    cfg = _cfg(
        [_comp("c1")],
        [CorrelationInterval(group_id="g1", start=2.0, end=5.0, affected=["c1"])],
        (0.0, 10.0),
    )
    # t_min=0.0 not a change point (no group active at 0.0)
    assert change_points(cfg) == [2.0, 5.0]


def test_change_points_empty():
    cfg = _cfg([_comp("c1")], [], (0.0, 10.0))
    assert change_points(cfg) == []


# ---- E63 ----

def test_temporal_domain_error_below():
    cfg = _cfg([_comp("c1")], [], (0.0, 10.0))
    with pytest.raises(TemporalDomainError):
        groups_at(cfg, -0.1)


def test_temporal_domain_error_at_max():
    cfg = _cfg([_comp("c1")], [], (0.0, 10.0))
    with pytest.raises(TemporalDomainError):
        groups_at(cfg, 10.0)
