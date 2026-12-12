"""v0.8.0 — Tests for migration scheduling metrics (priority + SGS)."""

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


def test_priority_order_alphabetical():
    """No metrics -> all tied -> alphabetical by component_id."""
    cfg = _cfg(3, migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0})
    sched = compute_schedule(cfg)
    assert sched.feasible
    ids = [t.component_id for t in sched.tasks]
    assert ids == ["c1", "c2", "c3"]


def test_linear_chain():
    cfg = _cfg(
        3,
        migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0},
        migration_dependencies={"c2": ["c1"], "c3": ["c2"]},
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    starts = {t.component_id: t.start_time for t in sched.tasks}
    assert starts["c1"] == 0.0
    assert starts["c2"] == 1.0
    assert starts["c3"] == 2.0
    assert sched.makespan == 3.0


def test_resource_bottleneck():
    cfg = _cfg(
        3,
        migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0},
        resource_capacity={"cpu": 1.0},
        resource_demand={
            "c1": {"cpu": 1.0},
            "c2": {"cpu": 1.0},
            "c3": {"cpu": 1.0},
        },
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    assert sched.makespan == 3.0


def test_parallel_capacity():
    cfg = _cfg(
        2,
        migration_duration={"c1": 2.0, "c2": 2.0},
        resource_capacity={"cpu": 2.0},
        resource_demand={
            "c1": {"cpu": 1.0},
            "c2": {"cpu": 1.0},
        },
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    assert all(t.start_time == 0.0 for t in sched.tasks)
    assert sched.makespan == 2.0


def test_dependency_forces_wait():
    cfg = _cfg(
        2,
        migration_duration={"c1": 2.0, "c2": 1.0},
        migration_dependencies={"c2": ["c1"]},
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    starts = {t.component_id: t.start_time for t in sched.tasks}
    assert starts["c2"] == 2.0
    assert sched.makespan == 3.0


def test_makespan_no_components():
    cfg = Configuration(id="t", description="t", components=[])
    sched = compute_schedule(cfg)
    assert sched.feasible
    assert sched.makespan == 0.0


def test_tasks_sorted_by_start_time():
    cfg = _cfg(
        3,
        migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0},
        migration_dependencies={"c3": ["c1"]},
    )
    sched = compute_schedule(cfg)
    assert sched.feasible
    starts = [t.start_time for t in sched.tasks]
    assert starts == sorted(starts)
