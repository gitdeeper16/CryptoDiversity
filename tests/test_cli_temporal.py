"""v0.7.0 — Tests for CLI --with-temporal flag."""

import json
import subprocess
import sys
from pathlib import Path

import pytest


def _write_config(tmp_path, **extra):
    data = {
        "id": "test", "description": "test",
        "components": [{
            "id": "c1", "primary_requirement": "kem",
            "primary_family": "LAT", "primary_family_rationale": "x",
            "requirements": [{"function": "kem", "primary": ["ML-KEM"]}],
            "implementation": "lib1",
        }],
    }
    data.update(extra)
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def _run_cli(args):
    import os
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    return subprocess.run(
        [sys.executable, "-m", "cryptodiversity.cli"] + args,
        capture_output=True, text=True, env=env,
    )


def test_cli_with_temporal(tmp_path):
    cfg = _write_config(
        tmp_path,
        temporal_horizon=[0.0, 10.0],
        time_unit="days",
        correlation_intervals=[
            {"group_id": "g1", "start": 0.0, "end": 5.0, "affected": ["c1"]},
        ],
    )
    r = _run_cli(["analyze", str(cfg), "--with-temporal"])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    assert result["temporal"] is not None
    assert result["temporal"]["change_points"] == [0.0, 5.0]
    assert result["temporal"]["n_intervals"] == 1
    assert result["temporal"]["n_groups"] == 1


def test_cli_without_temporal(tmp_path):
    cfg = _write_config(tmp_path)
    r = _run_cli(["analyze", str(cfg)])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    assert result["temporal"] is None


def test_cli_with_temporal_no_horizon(tmp_path):
    """--with-temporal but no temporal_horizon → temporal = None."""
    cfg = _write_config(tmp_path)
    r = _run_cli(["analyze", str(cfg), "--with-temporal"])
    assert r.returncode == 0, r.stderr
    result = json.loads(r.stdout)
    assert result["temporal"] is None
