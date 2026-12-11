"""Tests for v0.2.0 implementation paths and Path-Aware Resilience."""

from pathlib import Path

import pytest

from cryptodiversity.config import (
    Configuration,
    Component,
    ImplementationPath,
    Requirement,
    load_config,
)
from cryptodiversity.metrics import (
    compute_impl_exposure,
    compute_impl_impact,
    compute_impl_resilience,
)
from cryptodiversity.report import analyze
from cryptodiversity.validate import validate_config

FIXTURES = Path(__file__).parent / "fixtures" / "configs"
V2_FIXTURES = FIXTURES / "v0.2.0"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_config(components):
    return Configuration(id="test", description="test", components=components)


def _make_component(cid, impl, reqs):
    return Component(
        id=cid,
        primary_requirement=reqs[0].function,
        primary_family="LAT",
        primary_family_rationale="test",
        requirements=reqs,
        implementation=impl,
    )


def _make_req(function, primary, substitutes, paths):
    return Requirement(
        function=function,
        primary=primary,
        substitutes=substitutes,
        implementation_paths=paths,
    )


# ---------------------------------------------------------------------------
# Data model / normalization
# ---------------------------------------------------------------------------

def test_normalization_inherits_component_implementation():
    cfg = load_config(FIXTURES / "C1.json")
    for comp in cfg.components:
        for req in comp.requirements:
            assert req.implementation_paths
            for p in req.implementation_paths:
                assert p.implementation == comp.implementation


def test_normalization_covers_primary_and_substitutes():
    cfg = load_config(FIXTURES / "C6.json")
    for comp in cfg.components:
        for req in comp.requirements:
            algorithms_in_paths = {p.algorithm for p in req.implementation_paths}
            expected = set(req.primary) | set(req.substitutes)
            assert algorithms_in_paths == expected


def test_explicit_paths_are_not_overwritten():
    cfg = load_config(V2_FIXTURES / "alt_paths_single.json")
    comp = cfg.components[0]
    req = comp.requirements[0]
    assert len(req.implementation_paths) == 2
    impls = {p.implementation for p in req.implementation_paths}
    assert impls == {"Lib-A", "Lib-B"}


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def test_duplicate_paths_rejected():
    c = _make_component(
        "A", "Lib-A",
        [_make_req(
            "kem", ["ML-KEM"], [],
            [
                ImplementationPath("ML-KEM", "Lib-A"),
                ImplementationPath("ML-KEM", "Lib-A"),
            ],
        )],
    )
    errors = validate_config(_make_config([c]))
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_PATH_DUPLICATE" in codes


def test_unknown_algorithm_in_path_rejected():
    c = _make_component(
        "A", "Lib-A",
        [_make_req(
            "kem", ["ML-KEM"], [],
            [ImplementationPath("BOGUS", "Lib-A")],
        )],
    )
    errors = validate_config(_make_config([c]))
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_PATH_UNKNOWN_ALGORITHM" in codes


def test_empty_path_implementation_rejected():
    c = _make_component(
        "A", "Lib-A",
        [_make_req(
            "kem", ["ML-KEM"], [],
            [ImplementationPath("ML-KEM", "")],
        )],
    )
    errors = validate_config(_make_config([c]))
    codes = [e.code for e in errors]
    assert "IMPLEMENTATION_PATH_MISSING_IMPLEMENTATION" in codes


# ---------------------------------------------------------------------------
# Metrics: v0.1.0 degeneracy
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["C1.json", "C4.json", "C6.json", "C8.json"])
def test_v010_degeneracy_exposure_equals_impact(name):
    """With no explicit alternative paths, Exposure == Impact_B."""
    cfg = load_config(FIXTURES / name)
    for impl in {c.implementation for c in cfg.components}:
        exp = compute_impl_exposure(cfg, impl)["exposure"]
        imp = compute_impl_impact(cfg, impl)["impact"]
        assert exp == pytest.approx(imp)


# ---------------------------------------------------------------------------
# Metrics: v0.2.0 alternative paths
# ---------------------------------------------------------------------------

def test_alternative_paths_reduce_impact():
    """Two paths for the same requirement -> Impact < Exposure."""
    cfg = load_config(V2_FIXTURES / "alt_paths_single.json")

    exp_a = compute_impl_exposure(cfg, "Lib-A")["exposure"]
    imp_a = compute_impl_impact(cfg, "Lib-A")["impact"]
    assert exp_a == 1.0
    assert imp_a == 0.0
    assert imp_a < exp_a


def test_multi_requirement_and_logic():
    """A component with kem+sig is capable only if BOTH have non-i paths."""
    cfg = load_config(V2_FIXTURES / "alt_paths_multi_req.json")

    # Failure of Lib-A: kem has Lib-B, sig has no alternative -> incapable.
    imp_a = compute_impl_impact(cfg, "Lib-A")["impact"]
    assert imp_a == 1.0

    # Failure of Lib-B: kem has Lib-A, sig has Lib-A -> capable.
    imp_b = compute_impl_impact(cfg, "Lib-B")["impact"]
    assert imp_b == 0.0


# ---------------------------------------------------------------------------
# Resilience
# ---------------------------------------------------------------------------

def test_resilience_is_complement_of_impact():
    cfg = load_config(FIXTURES / "C6.json")
    for impl in {c.implementation for c in cfg.components}:
        imp = compute_impl_impact(cfg, impl)["impact"]
        res = compute_impl_resilience(cfg, impl)["resilience"]
        assert res == pytest.approx(1.0 - imp)


def test_resilience_in_unit_interval():
    cfg = load_config(FIXTURES / "C8.json")
    for impl in {c.implementation for c in cfg.components}:
        res = compute_impl_resilience(cfg, impl)["resilience"]
        assert 0.0 <= res <= 1.0


# ---------------------------------------------------------------------------
# Invariants
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", [
    "C1.json", "C4.json", "C6.json", "C8.json", "C9.json", "C10.json",
])
def test_impact_bounded_by_exposure(name):
    """Impact_B(i) <= Exposure(i) for every implementation."""
    cfg = load_config(FIXTURES / name)
    for impl in {c.implementation for c in cfg.components}:
        exp = compute_impl_exposure(cfg, impl)["exposure"]
        imp = compute_impl_impact(cfg, impl)["impact"]
        assert imp <= exp + 1e-9


# ---------------------------------------------------------------------------
# Report integration
# ---------------------------------------------------------------------------

def test_report_contains_resilience():
    cfg = load_config(FIXTURES / "C1.json")
    report = analyze(cfg)
    assert hasattr(report, "implementation_resilience")
    assert len(report.implementation_resilience) >= 1
    for ir in report.implementation_resilience:
        assert 0.0 <= ir.resilience <= 1.0
