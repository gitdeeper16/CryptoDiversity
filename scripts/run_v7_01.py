"""V7-01: Temporal Correlation — scenario experiments.

Four scenarios:
  A: one group active across entire horizon
  B: two groups with partial overlap
  C: two groups with disjoint intervals (full membership change)
  D: one group starts after t_min (early membership change)

Outputs:
  reports/v7_01_A.json
  reports/v7_01_B.json
  reports/v7_01_C.json
  reports/v7_01_D.json
  reports/v7_01_summary.json
"""

import json
from pathlib import Path

from cryptodiversity.config import (
    Component,
    Configuration,
    CorrelationInterval,
    Requirement,
)
from cryptodiversity.temporal import (
    affected_at,
    change_points,
    coverage_at,
    groups_at,
)


def _comp(cid):
    return Component(
        id=cid,
        primary_requirement="kem",
        primary_family="LAT",
        primary_family_rationale="x",
        requirements=[Requirement(function="kem", primary=["ML-KEM"])],
        implementation="lib1",
    )


def _cfg(intervals, horizon=(0.0, 10.0)):
    return Configuration(
        id="v7_01", description="v7_01 scenario",
        components=[_comp(f"c{i+1}") for i in range(3)],
        temporal_horizon=horizon,
        time_unit="days",
        correlation_intervals=intervals,
    )


def _snapshot(cfg):
    """Compute coverage at every change point."""
    cps = change_points(cfg)
    points = []
    for t in cps:
        points.append({
            "t": t,
            "coverage": coverage_at(cfg, t),
            "active_groups": groups_at(cfg, t),
            "affected": sorted(affected_at(cfg, t)),
        })
    return {
        "t_min": cfg.temporal_horizon[0],
        "t_max": cfg.temporal_horizon[1],
        "time_unit": cfg.time_unit,
        "change_points": cps,
        "n_intervals": len(cfg.correlation_intervals),
        "n_groups": len({iv.group_id for iv in cfg.correlation_intervals}),
        "coverage_at_points": points,
    }


def scenario_A():
    """One group active across entire horizon."""
    cfg = _cfg([
        CorrelationInterval(group_id="g1", start=0.0, end=10.0,
                           affected=["c1", "c2"]),
    ])
    return _snapshot(cfg)


def scenario_B():
    """Two groups with partial overlap."""
    cfg = _cfg([
        CorrelationInterval(group_id="g1", start=0.0, end=6.0,
                           affected=["c1", "c2"]),
        CorrelationInterval(group_id="g2", start=4.0, end=10.0,
                           affected=["c2", "c3"]),
    ])
    return _snapshot(cfg)


def scenario_C():
    """Two groups with disjoint intervals (full membership change)."""
    cfg = _cfg([
        CorrelationInterval(group_id="g1", start=0.0, end=5.0,
                           affected=["c1", "c2"]),
        CorrelationInterval(group_id="g2", start=5.0, end=10.0,
                           affected=["c3"]),
    ])
    return _snapshot(cfg)


def scenario_D():
    """One group starts after t_min (early membership change)."""
    cfg = _cfg([
        CorrelationInterval(group_id="g1", start=3.0, end=8.0,
                           affected=["c1", "c2", "c3"]),
    ])
    return _snapshot(cfg)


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
        path = out / f"v7_01_{name}.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
        print(f"wrote {path}")

    summary = {
        "experiment": "V7-01",
        "title": "Temporal Correlation — Scenario Matrix",
        "spec": "docs/v0.7.0/temporal_correlation_spec.md",
        "doi": "10.5281/zenodo.25116899",
        "scenarios": {
            name: {
                "change_points": data["change_points"],
                "n_groups": data["n_groups"],
                "n_intervals": data["n_intervals"],
                "coverage_range": _coverage_range(data),
            }
            for name, data in scenarios.items()
        },
    }
    path = out / "v7_01_summary.json"
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    print(f"wrote {path}")


def _coverage_range(data):
    covs = [p["coverage"] for p in data["coverage_at_points"]
            if isinstance(p["coverage"], (int, float))]
    if not covs:
        return None
    return {"min": min(covs), "max": max(covs)}


if __name__ == "__main__":
    main()
