"""Tests for v0.6.0: Quantum_Resource_Exposure and Coverage metrics."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.metrics import compute_quantum_exposure
from cryptodiversity.report import analyze, report_to_dict

FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.6.0"


def test_no_budget_is_not_evaluable():
    """No budget -> exposure = not_evaluable, coverage = 0."""
    cfg = load_config(FIXTURES / "qr_valid.json")
    assert cfg.quantum_budget == {}
    r = compute_quantum_exposure(cfg)
    assert r["exposure"] == "not_evaluable"
    assert r["coverage"] == 0.0
    assert r["n_comparable"] == 0
    assert r["n_not_comparable"] == r["n_components"]


def test_within_budget():
    """Budget >= estimate -> within_budget, exposure = 1.0."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {
        "logical_qubits": 2000,
        "t_depth": 10000,
        "t_count": 100000,
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        r = compute_quantum_exposure(cfg)
        assert r["exposure"] == 1.0
        assert r["coverage"] == 1.0
        assert r["n_within"] == 1
        assert r["n_comparable"] == 1
    finally:
        Path(path).unlink()


def test_exceeds_budget():
    """Budget < estimate -> exceeds_budget, exposure = 0.0."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {
        "logical_qubits": 100,  # less than 1234
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        r = compute_quantum_exposure(cfg)
        assert r["exposure"] == 0.0
        assert r["n_exceeds"] == 1
        assert r["n_comparable"] == 1
    finally:
        Path(path).unlink()


def test_no_common_dimensions_is_not_comparable():
    """Budget with no overlapping dimension -> not_comparable."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {"made_up_dim": 100}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        r = compute_quantum_exposure(cfg)
        assert r["exposure"] == "not_evaluable"
        assert r["n_not_comparable"] >= 1
        assert r["n_comparable"] == 0
    finally:
        Path(path).unlink()


def test_no_published_estimate_is_not_comparable():
    """no_published_estimate -> not_comparable."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_no_field.json").read_text())
    cfg_data["quantum_resources"] = {
        "ML-KEM": {"state": "no_published_estimate"}
    }
    cfg_data["quantum_budget"] = {"logical_qubits": 2000}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        r = compute_quantum_exposure(cfg)
        assert r["exposure"] == "not_evaluable"
        assert r["n_not_comparable"] == 1
        assert "state=no_published_estimate" in r["per_component"][0]["reason"]
    finally:
        Path(path).unlink()


def test_analyze_with_quantum_exposure_on():
    """analyze(with_quantum_exposure=True) attaches the block."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {
        "logical_qubits": 2000,
        "t_depth": 10000,
        "t_count": 100000,
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        report = analyze(cfg, with_quantum_exposure=True)
        assert report.quantum_exposure is not None
        assert report.quantum_exposure.exposure == 1.0
        assert report.quantum_exposure.coverage == 1.0
    finally:
        Path(path).unlink()


def test_analyze_with_quantum_exposure_off():
    """Default analyze() does not attach quantum_exposure."""
    cfg = load_config(FIXTURES / "qr_valid.json")
    report = analyze(cfg)
    assert report.quantum_exposure is None


def test_report_to_dict_quantum_none():
    """report_to_dict serializes quantum_exposure = None."""
    cfg = load_config(FIXTURES / "qr_valid.json")
    report = analyze(cfg)
    d = report_to_dict(report)
    assert d["quantum_exposure"] is None


def test_report_to_dict_quantum_present():
    """report_to_dict serializes quantum_exposure when present."""
    import json
    import tempfile
    cfg_data = json.loads((FIXTURES / "qr_valid.json").read_text())
    cfg_data["quantum_budget"] = {"logical_qubits": 2000}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name
    try:
        cfg = load_config(path)
        report = analyze(cfg, with_quantum_exposure=True)
        d = report_to_dict(report)
        assert d["quantum_exposure"] is not None
        assert d["quantum_exposure"]["exposure"] == 1.0
        assert d["quantum_exposure"]["coverage"] == 1.0
    finally:
        Path(path).unlink()
