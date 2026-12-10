"""Validation tests: 13+ error codes triggered by invalid fixtures."""

import pytest
from pathlib import Path

from cryptodiversity.config import load_config, ConfigFormatError
from cryptodiversity.validate import validate_config

INVALID = Path(__file__).parent / "fixtures" / "configs" / "invalid"


def _load_and_validate(name):
    return validate_config(load_config(INVALID / f"{name}.json"))


def _codes(errors):
    return {e.code for e in errors}


# ---------------------------------------------------------------------------
# Error code presence tests
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("fixture,expected_codes", [
    ("unknown_family", {"UNKNOWN_FAMILY"}),
    ("unknown_algorithm", {"UNKNOWN_ALGORITHM"}),
    ("wrong_function_primary", {"ALGORITHM_FUNCTION_MISMATCH"}),
    ("empty_primary", {"PRIMARY_MISSING"}),
    ("duplicate_component_id", {"DUPLICATE_COMPONENT_ID"}),
    ("duplicate_requirement", {"DUPLICATE_REQUIREMENT"}),
    ("empty_primary_family", {"PRIMARY_FAMILY_MISSING"}),
    ("empty_primary_requirement", {"PRIMARY_REQUIREMENT_MISSING"}),
    ("primary_requirement_not_found", {"PRIMARY_REQUIREMENT_NOT_FOUND"}),
    ("primary_family_inconsistent", {"PRIMARY_FAMILY_INCONSISTENT"}),
    ("multi_family_primary", {"PRIMARY_FAMILY_INCONSISTENT"}),
    ("empty_rationale", {"RATIONALE_MISSING"}),
    ("unknown_function", {"UNKNOWN_FUNCTION"}),
])
def test_expected_error_code_present(fixture, expected_codes):
    errors = _load_and_validate(fixture)
    assert errors, f"{fixture}: expected errors, got none"
    actual = _codes(errors)
    missing = expected_codes - actual
    assert not missing, (
        f"{fixture}: expected codes {expected_codes}, "
        f"actual {actual}, missing {missing}"
    )


# ---------------------------------------------------------------------------
# Valid configs produce no errors
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10"])
def test_valid_configs_pass(name):
    valid_dir = Path(__file__).parent / "fixtures" / "configs"
    cfg = load_config(valid_dir / f"{name}.json")
    errors = validate_config(cfg)
    assert not errors, (
        f"{name}: expected no errors, got "
        f"{[(e.code, e.message) for e in errors]}"
    )


# ---------------------------------------------------------------------------
# Structural errors are raised, not returned
# ---------------------------------------------------------------------------

def test_structural_empty_components():
    """Empty components is a STRUCTURAL error, raised by load_config."""
    invalid_dir = Path(__file__).parent / "fixtures" / "configs" / "invalid"
    with pytest.raises(ConfigFormatError) as exc_info:
        load_config(invalid_dir / "empty_components.json")
    assert "must not be empty" in str(exc_info.value)


def test_structural_error_missing_key():
    """Missing required key raises ConfigFormatError (not ValidationError)."""
    invalid_dir = Path(__file__).parent / "fixtures" / "configs" / "invalid"
    # Use a path that exists but is structurally invalid
    # (We don't have such a fixture yet; test inline)
    import tempfile
    import json
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({"id": "test", "components": []}, f)  # missing description
        path = f.name
    try:
        with pytest.raises(ConfigFormatError):
            load_config(path)
    finally:
        Path(path).unlink()
