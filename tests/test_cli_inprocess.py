"""In-process CLI tests: exercise main() directly so coverage.py can see it.

Complements test_cli.py (subprocess-based, external behavior). This file
targets branch coverage of cli.py itself.
"""

import json
import shutil
from pathlib import Path

import pytest

from cryptodiversity.cli import main

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
INVALID = FIXTURES / "invalid"


# ---------------------------------------------------------------------------
# validate
# ---------------------------------------------------------------------------

def test_main_validate_valid(capsys):
    code = main(["validate", str(FIXTURES / "C1.json")])
    assert code == 0
    captured = capsys.readouterr()
    assert "VALID" in captured.err


def test_main_validate_invalid(capsys):
    """unknown_algorithm.json: valid JSON/shape, invalid semantics -> exit 1."""
    code = main(["validate", str(INVALID / "unknown_algorithm.json")])
    assert code == 1
    captured = capsys.readouterr()
    assert "INVALID" in captured.err
    assert "[UNKNOWN_ALGORITHM]" in captured.err


def test_main_validate_structural_error(capsys):
    """empty_components.json: fails at load time -> exit 2."""
    code = main(["validate", str(INVALID / "empty_components.json")])
    assert code == 2
    captured = capsys.readouterr()
    assert "ERROR" in captured.err


def test_main_validate_missing_file(capsys):
    code = main(["validate", str(FIXTURES / "does_not_exist.json")])
    assert code == 2
    captured = capsys.readouterr()
    assert "ERROR" in captured.err


def test_main_validate_bad_json(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    code = main(["validate", str(bad)])
    assert code == 2
    captured = capsys.readouterr()
    assert "invalid JSON" in captured.err


def test_main_validate_bad_format(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text('{"wrong": "shape"}', encoding="utf-8")
    code = main(["validate", str(bad)])
    assert code == 2
    captured = capsys.readouterr()
    assert "invalid configuration format" in captured.err


# ---------------------------------------------------------------------------
# analyze
# ---------------------------------------------------------------------------

def test_main_analyze_stdout(capsys):
    code = main(["analyze", str(FIXTURES / "C1.json")])
    assert code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "configuration_id" in data


def test_main_analyze_invalid(capsys):
    code = main(["analyze", str(INVALID / "unknown_algorithm.json")])
    assert code == 1
    captured = capsys.readouterr()
    assert "INVALID" in captured.err
    assert captured.out == ""


def test_main_analyze_out_json(tmp_path, capsys):
    out = tmp_path / "out.json"
    code = main(["analyze", str(FIXTURES / "C1.json"), "--out-json", str(out)])
    assert code == 0
    assert out.exists()
    data = json.loads(out.read_text(encoding="utf-8"))
    assert "configuration_id" in data
    captured = capsys.readouterr()
    assert "JSON written" in captured.err


def test_main_analyze_out_csv(tmp_path, capsys):
    csv_out = tmp_path / "out.csv"
    code = main(["analyze", str(FIXTURES / "C1.json"), "--out-csv", str(csv_out)])
    assert code == 0
    assert csv_out.exists()
    text = csv_out.read_text(encoding="utf-8")
    assert "config_id" in text
    assert "metric" in text


def test_main_analyze_pretty(capsys):
    code = main(["analyze", str(FIXTURES / "C1.json"), "--pretty"])
    assert code == 0
    captured = capsys.readouterr()
    assert "\n" in captured.out
    assert "  " in captured.out


# ---------------------------------------------------------------------------
# analyze-dir
# ---------------------------------------------------------------------------

def test_main_analyze_dir_missing(tmp_path, capsys):
    code = main(["analyze-dir", str(tmp_path / "nope")])
    assert code == 2
    captured = capsys.readouterr()
    assert "directory not found" in captured.err


def test_main_analyze_dir_empty(tmp_path, capsys):
    code = main(["analyze-dir", str(tmp_path)])
    assert code == 2
    captured = capsys.readouterr()
    assert "no *.json files" in captured.err


def test_main_analyze_dir_stdout(capsys):
    code = main(["analyze-dir", str(FIXTURES)])
    assert code == 0
    captured = capsys.readouterr()
    assert captured.out


def test_main_analyze_dir_out_dir(tmp_path, capsys):
    out_dir = tmp_path / "reports"
    code = main(["analyze-dir", str(FIXTURES), "--out-dir", str(out_dir)])
    assert code == 0
    assert out_dir.exists()
    jsons = list(out_dir.glob("*.json"))
    assert len(jsons) > 0
    captured = capsys.readouterr()
    assert "JSON written" in captured.err


def test_main_analyze_dir_out_csv(tmp_path, capsys):
    out_dir = tmp_path / "reports"
    code = main(
        ["analyze-dir", str(FIXTURES), "--out-dir", str(out_dir), "--out-csv"]
    )
    assert code == 0
    csvs = list(out_dir.glob("*.csv"))
    assert len(csvs) > 0


def test_main_analyze_dir_mixed_valid_invalid(tmp_path, capsys):
    shutil.copy(FIXTURES / "C1.json", tmp_path / "C1.json")
    shutil.copy(INVALID / "unknown_algorithm.json", tmp_path / "bad.json")
    code = main(["analyze-dir", str(tmp_path)])
    assert code == 1
    captured = capsys.readouterr()
    assert "INVALID" in captured.err


# ---------------------------------------------------------------------------
# main() internal error path
# ---------------------------------------------------------------------------

def test_main_internal_error(monkeypatch, capsys):
    import cryptodiversity.cli as cli_mod

    def boom(args):
        raise RuntimeError("boom")

    monkeypatch.setattr(cli_mod, "cmd_validate", boom)
    code = cli_mod.main(["validate", str(FIXTURES / "C1.json")])
    assert code == 3
    captured = capsys.readouterr()
    assert "INTERNAL ERROR" in captured.err


# ---------------------------------------------------------------------------
# analyze_checked (public API)
# ---------------------------------------------------------------------------

def test_analyze_checked_valid():
    from cryptodiversity.config import load_config
    from cryptodiversity.report import analyze_checked, Report

    cfg = load_config(FIXTURES / "C1.json")
    result = analyze_checked(cfg)
    assert isinstance(result, Report)
    assert result.configuration_id == "C1"


def test_analyze_checked_invalid():
    from cryptodiversity.config import load_config
    from cryptodiversity.report import analyze_checked

    cfg = load_config(INVALID / "unknown_algorithm.json")
    result = analyze_checked(cfg)
    assert isinstance(result, list)
    assert len(result) > 0
