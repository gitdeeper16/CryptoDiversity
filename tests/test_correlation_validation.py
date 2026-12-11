"""Tests for v0.4.0 dependency correlation validation."""

from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config


FIXTURES = Path(__file__).parent / "fixtures" / "configs" / "v0.4.0"


def _codes(config_path):
    cfg = load_config(config_path)
    return {e.code for e in validate_config(cfg)}


def test_valid_correlation_groups():
    codes = _codes(FIXTURES / "corr_valid.json")
    assert codes == set()


def test_empty_group_triggers_e40():
    codes = _codes(FIXTURES / "corr_empty.json")
    assert "E40_CORRELATION_GROUP_EMPTY" in codes


def test_unknown_dep_triggers_e41():
    codes = _codes(FIXTURES / "corr_unknown_dep.json")
    assert "E41_CORRELATION_GROUP_UNKNOWN_DEP" in codes


def test_overlap_triggers_e42():
    codes = _codes(FIXTURES / "corr_overlap.json")
    assert "E42_CORRELATION_GROUP_OVERLAP" in codes


def test_no_groups_field_is_valid():
    codes = _codes(FIXTURES / "corr_no_groups.json")
    assert codes == set()


def test_multiple_errors_reported():
    """Unknown dep + overlap can coexist in one config."""
    cfg = load_config(FIXTURES / "corr_overlap.json")
    errs = validate_config(cfg)
    codes = {e.code for e in errs}
    assert "E42_CORRELATION_GROUP_OVERLAP" in codes


def test_location_points_to_group():
    cfg = load_config(FIXTURES / "corr_empty.json")
    errs = validate_config(cfg)
    e40 = [e for e in errs if e.code == "E40_CORRELATION_GROUP_EMPTY"]
    assert len(e40) == 1
    assert "empty-group" in e40[0].location


def test_e41_location():
    cfg = load_config(FIXTURES / "corr_unknown_dep.json")
    errs = validate_config(cfg)
    e41 = [e for e in errs if e.code == "E41_CORRELATION_GROUP_UNKNOWN_DEP"]
    assert len(e41) == 1
    assert "bad-group" in e41[0].location


def test_e42_location():
    cfg = load_config(FIXTURES / "corr_overlap.json")
    errs = validate_config(cfg)
    e42 = [e for e in errs if e.code == "E42_CORRELATION_GROUP_OVERLAP"]
    assert len(e42) == 1
    assert "runtime-A" in e42[0].message


def test_empty_groups_object_is_valid():
    """correlation_groups = {} should be valid (equivalent to absent)."""
    import json
    import tempfile

    cfg_data = json.loads((FIXTURES / "corr_no_groups.json").read_text())
    cfg_data["correlation_groups"] = {}

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name

    try:
        cfg = load_config(path)
        errs = validate_config(cfg)
        codes = {e.code for e in errs}
        assert "E40_CORRELATION_GROUP_EMPTY" not in codes
        assert "E41_CORRELATION_GROUP_UNKNOWN_DEP" not in codes
        assert "E42_CORRELATION_GROUP_OVERLAP" not in codes
    finally:
        Path(path).unlink()


def test_e40_with_multiple_empty_groups():
    import json
    import tempfile

    cfg_data = json.loads((FIXTURES / "corr_no_groups.json").read_text())
    cfg_data["correlation_groups"] = {
        "empty-1": [],
        "empty-2": [],
    }

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name

    try:
        cfg = load_config(path)
        errs = validate_config(cfg)
        e40 = [e for e in errs if e.code == "E40_CORRELATION_GROUP_EMPTY"]
        assert len(e40) == 2
    finally:
        Path(path).unlink()


def test_dep_known_via_uncertainty_declared():
    """A dep declared only in dependency_uncertainty.declared is known."""
    import json
    import tempfile

    cfg_data = json.loads((FIXTURES / "corr_no_groups.json").read_text())
    cfg_data["dependency_uncertainty"] = {
        "liboqs": {
            "declared": ["runtime-A", "new-dep"],
            "possible": [],
        }
    }
    cfg_data["implementation_dependencies"] = {"liboqs": ["runtime-A"]}
    cfg_data["correlation_groups"] = {
        "group-1": ["runtime-A", "new-dep"],
    }

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg_data, f)
        path = f.name

    try:
        cfg = load_config(path)
        errs = validate_config(cfg)
        codes = {e.code for e in errs}
        assert "E41_CORRELATION_GROUP_UNKNOWN_DEP" not in codes
    finally:
        Path(path).unlink()
