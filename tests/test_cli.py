"""CLI tests: validate, analyze, analyze-dir, exit codes, stdout/stderr."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
INVALID = FIXTURES / "invalid"

# Use `python -m cryptodiversity.cli` for testability
CLI = [sys.executable, "-m", "cryptodiversity.cli"]


def _run(args, cwd=None, env=None):
    """Run CLI and return (exit_code, stdout, stderr)."""
    import os
    env2 = dict(os.environ)
    env2["PYTHONPATH"] = str(Path(__file__).parent.parent / "src")
    if env:
        env2.update(env)
    result = subprocess.run(
        CLI + args,
        capture_output=True,
        text=True,
        env=env2,
        cwd=cwd,
    )
    return result.returncode, result.stdout, result.stderr


# ---------------------------------------------------------------------------
# validate
# ---------------------------------------------------------------------------

def test_cli_validate_valid():
    code, out, err = _run(["validate", str(FIXTURES / "C1.json")])
    assert code == 0
    assert "VALID" in err


def test_cli_validate_invalid():
    code, out, err = _run(["validate", str(INVALID / "unknown_family.json")])
    assert code == 1
    assert "INVALID" in err
    assert "UNKNOWN_FAMILY" in err


def test_cli_validate_missing_file():
    code, out, err = _run(["validate", "/nonexistent.json"])
    assert code == 2
    assert "ERROR" in err


# ---------------------------------------------------------------------------
# analyze
# ---------------------------------------------------------------------------

def test_cli_analyze_valid_stdout():
    code, out, err = _run(["analyze", str(FIXTURES / "C1.json")])
    assert code == 0
    # stdout should be valid JSON
    data = json.loads(out)
    assert data["configuration_id"] == "C1"
    assert data["hhi"] == 1.0
    assert data["taxonomy_version"] == "0.1.0-draft"


def test_cli_analyze_invalid():
    code, out, err = _run(["analyze", str(INVALID / "unknown_family.json")])
    assert code == 1
    # No JSON on stdout
    assert out.strip() == ""
    assert "UNKNOWN_FAMILY" in err


def test_cli_analyze_out_json(tmp_path):
    out_file = tmp_path / "report.json"
    code, out, err = _run([
        "analyze", str(FIXTURES / "C6.json"),
        "--out-json", str(out_file),
    ])
    assert code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["configuration_id"] == "C6"
    assert abs(data["hhi"] - 5/9) < 1e-9


def test_cli_analyze_out_csv(tmp_path):
    csv_file = tmp_path / "report.csv"
    code, out, err = _run([
        "analyze", str(FIXTURES / "C6.json"),
        "--out-csv", str(csv_file),
    ])
    assert code == 0
    assert csv_file.exists()
    lines = csv_file.read_text().strip().split("\n")
    assert lines[0] == "config_id,metric,key,value"
    assert any("hhi" in line for line in lines[1:])


def test_cli_analyze_pretty():
    code, out, err = _run(["analyze", str(FIXTURES / "C1.json"), "--pretty"])
    assert code == 0
    # Pretty output should have newlines and indentation
    assert "\n" in out
    data = json.loads(out)
    assert data["configuration_id"] == "C1"


# ---------------------------------------------------------------------------
# analyze-dir
# ---------------------------------------------------------------------------

def test_cli_analyze_dir_all_valid(tmp_path):
    # Use a directory with only valid configs
    valid_dir = tmp_path / "valid"
    valid_dir.mkdir()
    for name in ("C1", "C6", "C8"):
        src = FIXTURES / f"{name}.json"
        (valid_dir / f"{name}.json").write_text(src.read_text())

    out_dir = tmp_path / "out"
    code, out, err = _run([
        "analyze-dir", str(valid_dir),
        "--out-dir", str(out_dir),
    ])
    assert code == 0
    assert (out_dir / "C1.json").exists()
    assert (out_dir / "C6.json").exists()
    assert (out_dir / "C8.json").exists()


def test_cli_analyze_dir_some_invalid(tmp_path):
    mix_dir = tmp_path / "mix"
    mix_dir.mkdir()
    for name in ("C1", "C6"):
        src = FIXTURES / f"{name}.json"
        (mix_dir / f"{name}.json").write_text(src.read_text())
    # Add an invalid one
    (mix_dir / "bad.json").write_text(
        (INVALID / "unknown_family.json").read_text()
    )

    out_dir = tmp_path / "out"
    code, out, err = _run([
        "analyze-dir", str(mix_dir),
        "--out-dir", str(out_dir),
    ])
    assert code == 1  # at least one failed
    assert (out_dir / "C1.json").exists()
    assert (out_dir / "C6.json").exists()
    # No report for bad
    assert not (out_dir / "bad-unknown-family.json").exists()
    assert "UNKNOWN_FAMILY" in err


def test_cli_analyze_dir_missing():
    code, out, err = _run(["analyze-dir", "/nonexistent"])
    assert code == 2
    assert "ERROR" in err


def test_cli_analyze_dir_empty(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    code, out, err = _run(["analyze-dir", str(empty)])
    assert code == 2
    assert "no *.json" in err.lower() or "error" in err.lower()


# ---------------------------------------------------------------------------
# --help and --version
# ---------------------------------------------------------------------------

def test_cli_help():
    code, out, err = _run(["--help"])
    assert code == 0
    assert "validate" in out
    assert "analyze" in out
    assert "analyze-dir" in out


def test_cli_version():
    code, out, err = _run(["--version"])
    assert code == 0
    assert "cryptodiversity 0.1.0" in out
