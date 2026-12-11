"""Edge case tests for metrics and scopes."""

import pytest
from pathlib import Path

from cryptodiversity.config import Component, Configuration, Requirement
from cryptodiversity.metrics import (
    component_is_capable_under,
    compute_impact,
    compute_impl_impact,
)


# ---------------------------------------------------------------------------
# component_is_capable_under
# ---------------------------------------------------------------------------

def _comp(id, primary_family, requirements):
    return Component(
        id=id,
        primary_requirement="kem",
        primary_family=primary_family,
        primary_family_rationale="test",
        requirements=requirements,
        implementation="impl-x",
    )


def _req(function, primary, substitutes=None):
    return Requirement(
        function=function,
        primary=primary,
        substitutes=substitutes or [],
    )


def test_capable_with_no_substitute_outside_family():
    """Component with ML-KEM only, failed family LAT -> incapable."""
    c = _comp("A", "LAT", [_req("kem", ["ML-KEM"])])
    assert component_is_capable_under(c, "LAT") is False
    assert component_is_capable_under(c, "COD") is True


def test_capable_with_substitute_outside_family():
    """Component with ML-KEM primary + HQC substitute -> capable under LAT failure."""
    c = _comp("A", "LAT", [_req("kem", ["ML-KEM"], ["HQC"])])
    assert component_is_capable_under(c, "LAT") is True


def test_capable_with_substitute_inside_same_family():
    """ML-KEM + ML-DSA, same family. Still incapable under LAT failure."""
    c = _comp("A", "LAT", [_req("kem", ["ML-KEM"])])
    assert component_is_capable_under(c, "LAT") is False


def test_capable_with_multiple_requirements():
    """Component with kem + sig. Needs both to work."""
    c = _comp("A", "LAT", [
        _req("kem", ["ML-KEM"]),
        _req("sig", ["ML-DSA"]),
    ])
    # Under LAT failure: both fail -> incapable
    assert component_is_capable_under(c, "LAT") is False
    # Under COD failure: neither is COD -> capable
    assert component_is_capable_under(c, "COD") is True


# ---------------------------------------------------------------------------
# ImplImpact scopes
# ---------------------------------------------------------------------------

def _minimal_config():
    return Configuration(
        id="test",
        description="test",
        components=[
            _comp("A", "LAT", [_req("kem", ["ML-KEM"])]),
        ],
    )


def test_impl_impact_whole_library_supported():
    """whole_library is the only supported scope in v0.1.0."""
    cfg = _minimal_config()
    result = compute_impl_impact(cfg, "impl-x", "whole_library")
    assert result["scope"] == "whole_library"
    assert abs(result["impact"] - 1.0) < 1e-9


def test_impl_impact_algorithm_module_not_supported():
    """algorithm_module scope raises ValueError in v0.1.0."""
    cfg = _minimal_config()
    with pytest.raises(ValueError) as exc_info:
        compute_impl_impact(cfg, "impl-x", "algorithm_module")
    assert "not supported in v0.2.0" in str(exc_info.value)


def test_impl_impact_build_artifact_not_supported():
    """build_artifact scope raises ValueError in v0.1.0."""
    cfg = _minimal_config()
    with pytest.raises(ValueError) as exc_info:
        compute_impl_impact(cfg, "impl-x", "build_artifact")
    assert "not supported in v0.2.0" in str(exc_info.value)


# ---------------------------------------------------------------------------
# HHI vs Impact independence in edge cases
# ---------------------------------------------------------------------------

def test_high_hhi_low_impact():
    """Two LAT components, one with COD substitute -> high HHI, low Impact."""
    cfg = Configuration(
        id="test",
        description="test",
        components=[
            _comp("A", "LAT", [_req("kem", ["ML-KEM"])]),
            _comp("B", "LAT", [_req("kem", ["ML-KEM"], ["HQC"])]),
        ],
    )
    from cryptodiversity.metrics import compute_hhi
    # Both have primary_family = LAT -> HHI = 1.0
    hhi = compute_hhi(cfg)
    assert abs(hhi - 1.0) < 1e-9
    # But only A is incapable under LAT failure
    impact = compute_impact(cfg, "LAT")
    assert abs(impact["impact"] - 0.5) < 1e-9
    assert impact["incapable_components"] == ["A"]


def test_balanced_hhi_equals_impact():
    """Three components in three families, no substitutes -> HHI == Impact."""
    cfg = Configuration(
        id="test",
        description="test",
        components=[
            _comp("A", "LAT", [_req("kem", ["ML-KEM"])]),
            _comp("B", "COD", [_req("kem", ["HQC"])]),
            _comp("C", "LAT", [_req("sig", ["ML-DSA"])]),
        ],
    )
    from cryptodiversity.metrics import compute_hhi
    hhi = compute_hhi(cfg)
    assert abs(hhi - 5.0 / 9.0) < 1e-9  # 2 LAT + 1 COD
    impact = compute_impact(cfg, "LAT")
    assert abs(impact["impact"] - 2.0 / 3.0) < 1e-9


# ---------------------------------------------------------------------------
# Empty edge cases
# ---------------------------------------------------------------------------

def test_empty_configuration_metrics():
    """Empty components -> HHI = 0.0, Impact = 0.0."""
    from cryptodiversity.metrics import compute_hhi
    cfg = Configuration(id="test", description="test", components=[])
    assert compute_hhi(cfg) == 0.0
    impact = compute_impact(cfg, "LAT")
    assert impact["impact"] == 0.0
    assert impact["incapable_components"] == []
