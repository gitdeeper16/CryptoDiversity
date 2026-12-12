"""v0.8.0 — Tests for CLI --with-schedule flag."""

import json
import subprocess
import sys
import os
from pathlib import Path

import pytest


def _write_config(tmp_path, **extra):
    data = {
        "id": "test", "description": "test",
        "components": [
            {"id": "c1", "primary_requirement": "kem", "primary_family": "LAT",
             "primary_family_rationale": "x",
             "requirements": [{"function": "kem", "primary": ["ML-KEM"]}],
             "implementation": "lib1"},
            {"id": "c2", "primary_requirement": "kem", "primary_family": "LAT",
             "primary_family_rationale": "x",
             "requirements": [{"function": "kem", "primary": ["ML-KEM"]}],
             "implementation": "lib1"},
        ],
    }
    data.update(extra)
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def _run_cli(args):
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    return subprocess.run(
        [sys.executable, "-m", "cryptodiversity.cli"] + args,
        capture_output=True, text=True, env=env,
    )


def test_cli_with_schedule(tmp_path):
    cfg = _write_config(
        tmp_path,
        migration_duration={"c1": 2.0, "c2": 3.0},
        migration_dependencies={"c2": ["c1"]},
    )
    r = _run_cli(["analyze", str(cfg), "--with-schedule"])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    sched = result["migration_schedule"]
    assert sched is not None
    assert sched["feasible"] is True
    assert sched["makespan"] == 5.0
    assert len(sched["tasks"]) == 2


def test_cli_without_schedule(tmp_path):
    cfg = _write_config(tmp_path)
    r = _run_cli(["analyze", str(cfg)])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    assert result["migration_schedule"] is None


def test_cli_with_schedule_no_durations(tmp_path):
    """--with-schedule without migration_duration -> infeasible, with E70."""
    cfg = _write_config(tmp_path)
    r = _run_cli(["analyze", str(cfg), "--with-schedule"])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    sched = result["migration_schedule"]
    assert sched["feasible"] is False
    assert any("E70" in e for e in sched["errors"])


def test_cli_with_schedule_cycle(tmp_path):
    """Cycle -> infeasible with E71."""
    cfg = _write_config(
        tmp_path,
        migration_duration={"c1": 1.0, "c2": 1.0},
        migration_dependencies={"c1": ["c2"], "c2": ["c1"]},
    )
    r = _run_cli(["analyze", str(cfg), "--with-schedule"])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    sched = result["migration_schedule"]
    assert sched["feasible"] is False
    assert any("E71" in e for e in sched["errors"])
