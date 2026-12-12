"""v0.8.0 — Tests for migration scheduling validation (E70-E74)."""

import pytest

from cryptodiversity.config import Component, Configuration, Requirement
from cryptodiversity.scheduling import compute_schedule


def _comp(cid):
    return Component(
        id=cid,
        primary_requirement="kem",
        primary_family="LAT",
        primary_family_rationale="x",
        requirements=[Requirement(function="kem", primary=["ML-KEM"])],
        implementation="lib1",
    )


def _cfg(n=2, **kwargs):
    comps = [_comp(f"c{i+1}") for i in range(n)]
    return Configuration(id="t", description="t", components=comps, **kwargs)


# ---- E70 ----

def test_e70_missing_duration():
    cfg = _cfg(2)
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E70" in e for e in sched.errors)


def test_e70_partial_missing():
    cfg = _cfg(2, migration_duration={"c1": 1.0})
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E70" in e for e in sched.errors)


# ---- E71 ----

def test_e71_cycle():
    cfg = _cfg(
        2,
        migration_duration={"c1": 1.0, "c2": 1.0},
        migration_dependencies={"c1": ["c2"], "c2": ["c1"]},
    )
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E71" in e for e in sched.errors)


# ---- E72 ----

def test_e72_unknown_dependency():
    cfg = _cfg(
        2,
        migration_duration={"c1": 1.0, "c2": 1.0},
        migration_dependencies={"c1": ["unknown"], "c2": []},
    )
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E72" in e for e in sched.errors)


# ---- E73 ----

def test_e73_resource_overflow():
    cfg = _cfg(
        2,
        migration_duration={"c1": 1.0, "c2": 1.0},
        resource_capacity={"cpu": 1.0},
        resource_demand={"c1": {"cpu": 2.0}, "c2": {"cpu": 0.5}},
    )
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E73" in e for e in sched.errors)


# ---- E74 ----

def test_e74_invalid_duration():
    cfg = _cfg(
        2,
        migration_duration={"c1": 0.0, "c2": 1.0},
    )
    sched = compute_schedule(cfg)
    assert not sched.feasible
    assert any("E74" in e for e in sched.errors)


# ---- Feasible cases ----

def test_simple_feasible():
    """Two components, no deps, no resource limits -> parallel."""
    cfg = _cfg(
        2,
        migration_duration={"c1": 2.0, "c2": 3.0},
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    # Both start at 0.0; makespan = max(2.0, 3.0) = 3.0
    assert sched.makespan == 3.0
    assert len(sched.tasks) == 2
    assert all(t.start_time == 0.0 for t in sched.tasks)


def test_sequential_no_resources_but_deps():
    """Same durations, but chained -> makespan = 5.0."""
    cfg = _cfg(
        2,
        migration_duration={"c1": 2.0, "c2": 3.0},
        migration_dependencies={"c2": ["c1"]},
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    assert sched.makespan == 5.0


def test_no_components():
    cfg = Configuration(id="t", description="t", components=[])
    sched = compute_schedule(cfg)
    assert sched.feasible
    assert sched.makespan == 0.0
    assert sched.tasks == []
