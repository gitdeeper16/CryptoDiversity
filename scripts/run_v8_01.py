"""V8-01: Migration Scheduling — scenario experiments.

Four scenarios:
  A: no dependencies, no resource limits (parallel)
  B: linear chain c1 -> c2 -> c3 (serial)
  C: resource bottleneck (capacity=1, demand=1) (serial)
  D: infeasible (cycle) -> feasible=False

Outputs:
  reports/v8_01_A.json
  reports/v8_01_B.json
  reports/v8_01_C.json
  reports/v8_01_D.json
  reports/v8_01_summary.json
"""

import json
from pathlib import Path

from cryptodiversity.config import (
    Component,
    Configuration,
    Requirement,
)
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


def _cfg(n, **kwargs):
    comps = [_comp(f"c{i+1}") for i in range(n)]
    return Configuration(
        id="v8_01", description="v8_01 scenario",
        components=comps, **kwargs,
    )


def _snapshot(sched):
    return {
        "feasible": sched.feasible,
        "makespan": sched.makespan,
        "n_tasks": len(sched.tasks),
        "errors": sched.errors,
        "unclassified": sched.unclassified,
        "tasks": [
            {
                "component_id": t.component_id,
                "priority_rank": t.priority_rank,
                "priority_bucket": t.priority_bucket,
                "start_time": t.start_time,
                "end_time": t.end_time,
                "resources": t.resources,
            }
            for t in sched.tasks
        ],
    }


def scenario_A():
    """No dependencies, no resource limits -> parallel."""
    cfg = _cfg(
        3,
        migration_duration={"c1": 2.0, "c2": 3.0, "c3": 1.0},
    )
    return _snapshot(compute_schedule(cfg))


def scenario_B():
    """Linear chain c1 -> c2 -> c3 -> serial."""
    cfg = _cfg(
        3,
        migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0},
        migration_dependencies={"c2": ["c1"], "c3": ["c2"]},
    )
    return _snapshot(compute_schedule(cfg))


def scenario_C():
    """Resource bottleneck (capacity=1, demand=1) -> serial."""
    cfg = _cfg(
        3,
        migration_duration={"c1": 1.0, "c2": 1.0, "c3": 1.0},
        resource_capacity={"engineers": 1.0},
        resource_demand={
            "c1": {"engineers": 1.0},
            "c2": {"engineers": 1.0},
            "c3": {"engineers": 1.0},
        },
    )
    return _snapshot(compute_schedule(cfg))


def scenario_D():
    """Cycle -> infeasible."""
    cfg = _cfg(
        2,
        migration_duration={"c1": 1.0, "c2": 1.0},
        migration_dependencies={"c1": ["c2"], "c2": ["c1"]},
    )
    return _snapshot(compute_schedule(cfg))


def main():
    out = Path("reports")
    out.mkdir(parents=True, exist_ok=True)

    scenarios = {
        "A": scenario_A(),
        "B": scenario_B(),
        "C": scenario_C(),
        "D": scenario_D(),
    }

    for name, data in scenarios.items():
        path = out / f"v8_01_{name}.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
        print(f"wrote {path}")

    summary = {
        "experiment": "V8-01",
        "title": "Migration Scheduling — Scenario Matrix",
        "spec": "docs/v0.8.0/migration_scheduling_spec.md",
        "scenarios": {
            name: {
                "feasible": data["feasible"],
                "makespan": data["makespan"],
                "n_tasks": data["n_tasks"],
                "n_errors": len(data["errors"]),
            }
            for name, data in scenarios.items()
        },
    }
    path = out / "v8_01_summary.json"
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
