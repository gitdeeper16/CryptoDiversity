"""Ground truth tests for C1-C10.

Each test verifies that the tool computes the expected HHI and
Impact values, which were derived manually from the configuration
definitions (see docs/crypto_taxonomy.md).
"""

import pytest
from pathlib import Path

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.metrics import (
    compute_hhi,
    compute_impact,
    compute_impl_exposure,
    compute_impl_impact,
)

FIXTURES = Path(__file__).parent / "fixtures" / "configs"


def _load(name):
    cfg = load_config(FIXTURES / f"{name}.json")
    errs = validate_config(cfg)
    assert not errs, f"{name} invalid: {[(e.code, e.message) for e in errs]}"
    return cfg


# ---------------------------------------------------------------------------
# C1-C5: single-component, single-family (or two same-family algorithms)
# ---------------------------------------------------------------------------

def test_C1():
    cfg = _load("C1")
    assert abs(compute_hhi(cfg) - 1.0) < 1e-9
    assert abs(compute_impact(cfg, "LAT")["impact"] - 1.0) < 1e-9
    assert compute_impact(cfg, "LAT")["incapable_components"] == ["A"]


def test_C2():
    cfg = _load("C2")
    assert abs(compute_hhi(cfg) - 1.0) < 1e-9
    assert abs(compute_impact(cfg, "LAT")["impact"] - 1.0) < 1e-9


def test_C3():
    cfg = _load("C3")
    assert abs(compute_hhi(cfg) - 1.0) < 1e-9
    assert abs(compute_impact(cfg, "COD")["impact"] - 1.0) < 1e-9


def test_C4():
    """Two algorithms, one family. Count != diversity."""
    cfg = _load("C4")
    assert abs(compute_hhi(cfg) - 1.0) < 1e-9
    assert abs(compute_impact(cfg, "LAT")["impact"] - 1.0) < 1e-9


def test_C5():
    """ML-KEM + FN-DSA, both LAT. Same as C4 with different algorithms."""
    cfg = _load("C5")
    assert abs(compute_hhi(cfg) - 1.0) < 1e-9
    assert abs(compute_impact(cfg, "LAT")["impact"] - 1.0) < 1e-9


# ---------------------------------------------------------------------------
# C6-C7: three components, two families, one substitute
# ---------------------------------------------------------------------------

def test_C6_hhi():
    cfg = _load("C6")
    expected_hhi = 5.0 / 9.0
    assert abs(compute_hhi(cfg) - expected_hhi) < 1e-9


def test_C6_impact_lat():
    cfg = _load("C6")
    r = compute_impact(cfg, "LAT")
    assert abs(r["impact"] - 1.0 / 3.0) < 1e-9
    assert r["incapable_components"] == ["A"]


def test_C6_impact_cod():
    cfg = _load("C6")
    r = compute_impact(cfg, "COD")
    assert abs(r["impact"] - 1.0 / 3.0) < 1e-9
    assert r["incapable_components"] == ["B"]


def test_C7_hhi():
    cfg = _load("C7")
    assert abs(compute_hhi(cfg) - 5.0 / 9.0) < 1e-9


def test_C7_impact_lat():
    cfg = _load("C7")
    r = compute_impact(cfg, "LAT")
    assert abs(r["impact"] - 1.0 / 3.0) < 1e-9
    assert r["incapable_components"] == ["A"]


def test_C7_impact_hash():
    cfg = _load("C7")
    r = compute_impact(cfg, "HASH")
    assert abs(r["impact"] - 1.0 / 3.0) < 1e-9
    assert r["incapable_components"] == ["B"]


# ---------------------------------------------------------------------------
# C8: three components, three families, no substitutes
# ---------------------------------------------------------------------------

def test_C8_hhi():
    cfg = _load("C8")
    assert abs(compute_hhi(cfg) - 1.0 / 3.0) < 1e-9


@pytest.mark.parametrize("family,expected_incapable", [
    ("LAT", ["A"]),
    ("COD", ["B"]),
    ("HASH", ["C"]),
])
def test_C8_impact(family, expected_incapable):
    cfg = _load("C8")
    r = compute_impact(cfg, family)
    assert abs(r["impact"] - 1.0 / 3.0) < 1e-9
    assert r["incapable_components"] == expected_incapable


# ---------------------------------------------------------------------------
# C9: same as C8, shared implementation
# ---------------------------------------------------------------------------

def test_C9_type_a_identical_to_C8():
    """C9 has same Type A as C8: HHI and Impact unchanged."""
    cfg = _load("C9")
    assert abs(compute_hhi(cfg) - 1.0 / 3.0) < 1e-9
    for fam in ("LAT", "COD", "HASH"):
        assert abs(compute_impact(cfg, fam)["impact"] - 1.0 / 3.0) < 1e-9


def test_C9_type_b_shared():
    """C9 has high Type B exposure: all components share one build."""
    cfg = _load("C9")
    exp = compute_impl_exposure(cfg, "liboqs-0.12.0-shared-build")
    assert abs(exp["exposure"] - 1.0) < 1e-9
    assert sorted(exp["dependent_components"]) == ["A", "B", "C"]

    imp = compute_impl_impact(cfg, "liboqs-0.12.0-shared-build", "whole_library")
    assert abs(imp["impact"] - 1.0) < 1e-9


# ---------------------------------------------------------------------------
# C10: same as C8, independent builds
# ---------------------------------------------------------------------------

def test_C10_type_a_identical_to_C8():
    cfg = _load("C10")
    assert abs(compute_hhi(cfg) - 1.0 / 3.0) < 1e-9
    for fam in ("LAT", "COD", "HASH"):
        assert abs(compute_impact(cfg, fam)["impact"] - 1.0 / 3.0) < 1e-9


@pytest.mark.parametrize("impl,expected_component", [
    ("liboqs-0.12.0-build-a", "A"),
    ("liboqs-0.12.0-build-b", "B"),
    ("liboqs-0.12.0-build-c", "C"),
])
def test_C10_type_b_independent(impl, expected_component):
    cfg = _load("C10")
    exp = compute_impl_exposure(cfg, impl)
    assert abs(exp["exposure"] - 1.0 / 3.0) < 1e-9
    assert exp["dependent_components"] == [expected_component]

    imp = compute_impl_impact(cfg, impl, "whole_library")
    assert abs(imp["impact"] - 1.0 / 3.0) < 1e-9
    assert imp["incapable_components"] == [expected_component]
