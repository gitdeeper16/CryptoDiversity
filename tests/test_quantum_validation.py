"""Tests for v0.6.0: quantum_resources validation."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config

FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.6.0"


def _codes(config_path):
    cfg = load_config(config_path)
    return {e.code for e in validate_config(cfg)}


def test_valid_quantum_resources():
    codes = _codes(FIXTURES / "qr_valid.json")
    assert codes == set()


def test_unknown_algorithm_triggers_e50():
    codes = _codes(FIXTURES / "qr_unknown_algo.json")
    assert "E50_QUANTUM_UNKNOWN_ALGORITHM" in codes


def test_missing_source_triggers_e51():
    codes = _codes(FIXTURES / "qr_missing_source.json")
    assert "E51_QUANTUM_MISSING_SOURCE" in codes


def test_bad_dimension_triggers_e52():
    codes = _codes(FIXTURES / "qr_bad_dim.json")
    assert "E52_QUANTUM_MALFORMED_VECTOR" in codes


def test_inconsistent_state_triggers_e53():
    codes = _codes(FIXTURES / "qr_inconsistent.json")
    assert "E53_QUANTUM_INCONSISTENT_STATE" in codes


def test_no_field_is_valid():
    codes = _codes(FIXTURES / "qr_no_field.json")
    assert codes == set()


def test_missing_source_location():
    cfg = load_config(FIXTURES / "qr_missing_source.json")
    errs = validate_config(cfg)
    e51 = [e for e in errs if e.code == "E51_QUANTUM_MISSING_SOURCE"]
    assert len(e51) >= 2
    assert any("source" in e.location for e in e51)
    assert any("assumption_set" in e.location for e in e51)


def test_bad_dim_location():
    cfg = load_config(FIXTURES / "qr_bad_dim.json")
    errs = validate_config(cfg)
    e52 = [e for e in errs if e.code == "E52_QUANTUM_MALFORMED_VECTOR"]
    assert len(e52) >= 1
    assert "bananas" in e52[0].location


def test_inconsistent_state_location():
    cfg = load_config(FIXTURES / "qr_inconsistent.json")
    errs = validate_config(cfg)
    e53 = [e for e in errs if e.code == "E53_QUANTUM_INCONSISTENT_STATE"]
    assert len(e53) == 1
    assert "resource_vector" in e53[0].location


def test_no_published_estimate_is_valid():
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_no_field.json").read_text())
    cfg_data["quantum_resources"] = {
        "ML-KEM": {"state": "no_published_estimate", "note": "not found"}
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        codes = _codes(path)
        assert codes == set()
    finally:
        Path(path).unlink()
