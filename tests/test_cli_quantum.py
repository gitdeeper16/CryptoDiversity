"""Tests for v0.6.0: CLI --with-quantum-exposure flag."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.6.0"


def _run_cli(args):
    """Run the CLI and return (stdout, stderr, returncode)."""
    result = subprocess.run(
        [sys.executable, "-m", "cryptodiversity.cli"] + args,
        capture_output=True,
        text=True,
        env={"PYTHONPATH": str(Path(__file__).parent.parent / "src")},
    )
    return result.stdout, result.stderr, result.returncode


def _make_config_with_budget(tmp_path):
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {
        "logical_qubits": 2000,
        "t_depth": 10000,
        "t_count": 100000,
    }
    path = tmp_path / "with_budget.json"
    path.write_text(json.dumps(cfg_data), encoding="utf-8")
    return path


def test_cli_with_quantum_exposure_on(tmp_path):
    path = _make_config_with_budget(tmp_path)
    out, err, rc = _run_cli(["analyze", str(path), "--with-quantum-exposure"])
    assert rc == 0, err
    data = json.loads(out)
    assert data["quantum_exposure"] is not None
    assert data["quantum_exposure"]["exposure"] == 1.0
    assert data["quantum_exposure"]["coverage"] == 1.0


def test_cli_with_quantum_exposure_off(tmp_path):
    path = _make_config_with_budget(tmp_path)
    out, err, rc = _run_cli(["analyze", str(path)])
    assert rc == 0, err
    data = json.loads(out)
    assert data["quantum_exposure"] is None


def test_cli_with_quantum_exposure_no_budget(tmp_path):
    """Without a budget, exposure = not_evaluable, coverage = 0."""
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    # no quantum_budget
    path = tmp_path / "no_budget.json"
    path.write_text(json.dumps(cfg_data), encoding="utf-8")
    out, err, rc = _run_cli(["analyze", str(path), "--with-quantum-exposure"])
    assert rc == 0, err
    data = json.loads(out)
    assert data["quantum_exposure"]["exposure"] == "not_evaluable"
    assert data["quantum_exposure"]["coverage"] == 0.0


def test_cli_with_quantum_exposure_and_correlation(tmp_path):
    """Both flags can be used together."""
    path = _make_config_with_budget(tmp_path)
    out, err, rc = _run_cli([
        "analyze", str(path),
        "--with-quantum-exposure",
        "--with-correlation",
    ])
    assert rc == 0, err
    data = json.loads(out)
    assert data["quantum_exposure"] is not None
    # correlation should still be None (no correlation_groups)
    assert data["correlation"] is None
