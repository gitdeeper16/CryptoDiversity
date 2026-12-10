"""Independence tests: HHI and Impact are conceptually distinct."""

import pytest
from pathlib import Path

from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.metrics import compute_hhi, compute_impact

FIXTURES = Path(__file__).parent / "fixtures" / "configs"


def _load(name):
    cfg = load_config(FIXTURES / f"{name}.json")
    errs = validate_config(cfg)
    assert not errs, f"{name} invalid: {errs}"
    return cfg


def test_C6_hhi_differs_from_impact():
    """C6 is the critical case: HHI > Impact because of substitute."""
    cfg = _load("C6")
    hhi = compute_hhi(cfg)
    impact_lat = compute_impact(cfg, "LAT")["impact"]
    impact_cod = compute_impact(cfg, "COD")["impact"]

    assert abs(hhi - 5.0 / 9.0) < 1e-9
    assert abs(impact_lat - 1.0 / 3.0) < 1e-9
    assert abs(impact_cod - 1.0 / 3.0) < 1e-9

    # The key assertion: HHI > Impact
    assert hhi > impact_lat
    assert hhi > impact_cod
    # Exact difference
    assert abs((hhi - impact_lat) - (5/9 - 1/3)) < 1e-9


def test_C8_hhi_equals_impact_per_family():
    """C8: balanced, no substitutes -> HHI == Impact for each family."""
    cfg = _load("C8")
    hhi = compute_hhi(cfg)
    assert abs(hhi - 1.0 / 3.0) < 1e-9
    for fam in ("LAT", "COD", "HASH"):
        imp = compute_impact(cfg, fam)["impact"]
        assert abs(imp - hhi) < 1e-9


def test_C9_C10_type_a_identical():
    """C9 and C10 have identical Type A metrics."""
    cfg9 = _load("C9")
    cfg10 = _load("C10")
    assert abs(compute_hhi(cfg9) - compute_hhi(cfg10)) < 1e-9
    for fam in ("LAT", "COD", "HASH"):
        assert abs(
            compute_impact(cfg9, fam)["impact"]
            - compute_impact(cfg10, fam)["impact"]
        ) < 1e-9


def test_C9_C10_type_b_differ():
    """C9 and C10 have different Type B metrics."""
    from cryptodiversity.metrics import compute_impl_exposure

    cfg9 = _load("C9")
    cfg10 = _load("C10")

    # C9: single shared build, exposure = 1.0
    exp9 = compute_impl_exposure(cfg9, "liboqs-0.12.0-shared-build")
    assert abs(exp9["exposure"] - 1.0) < 1e-9

    # C10: three independent builds, exposure = 1/3 each
    for build in ("liboqs-0.12.0-build-a", "liboqs-0.12.0-build-b", "liboqs-0.12.0-build-c"):
        exp10 = compute_impl_exposure(cfg10, build)
        assert abs(exp10["exposure"] - 1.0 / 3.0) < 1e-9

    # The Type B metrics differ significantly
    assert exp9["exposure"] > exp10["exposure"]
