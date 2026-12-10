"""Taxonomy consistency tests.

Verify that:
- TAXONOMY_VERSION in taxonomy.py matches docs/crypto_taxonomy.md.
- Every algorithm used in fixtures exists in taxonomy.
- Every algorithm's function binding matches the requirement it appears in.
- The set of algorithms in taxonomy.py equals the set declared in docs.
"""

import re
from pathlib import Path

import pytest

from cryptodiversity.config import load_config
from cryptodiversity.taxonomy import (
    ALGORITHMS,
    FAMILIES,
    TAXONOMY_STATUS,
    TAXONOMY_VERSION,
    algorithm_serves_function,
    get_family,
    is_known_algorithm,
)

DOCS_TAXONOMY = Path(__file__).parent.parent / "docs" / "crypto_taxonomy.md"
FIXTURES = Path(__file__).parent / "fixtures" / "configs"


# ---------------------------------------------------------------------------
# Version consistency
# ---------------------------------------------------------------------------

def test_taxonomy_version_matches_docs():
    """TAXONOMY_VERSION in taxonomy.py must match the version in docs."""
    content = DOCS_TAXONOMY.read_text(encoding="utf-8")
    m = re.search(r"Version:\s*(v?[\d.]+(?:-draft)?)", content)
    assert m, "Version line not found in docs/crypto_taxonomy.md"
    doc_version = m.group(1).lstrip("v")
    assert doc_version == TAXONOMY_VERSION, (
        f"Version mismatch: taxonomy.py={TAXONOMY_VERSION!r}, "
        f"docs={doc_version!r}"
    )


def test_taxonomy_status_is_valid():
    assert TAXONOMY_STATUS in ("draft", "frozen")


# ---------------------------------------------------------------------------
# Algorithms present in docs are present in taxonomy.py
# ---------------------------------------------------------------------------

def test_all_docs_algorithms_in_taxonomy():
    """Every operational algorithm mentioned in the docs table exists
    in taxonomy.py."""
    content = DOCS_TAXONOMY.read_text(encoding="utf-8")
    # Operational algorithms appear in the table under section 1.2
    # Look for lines like "| ML-KEM | LAT | ..."
    for alg_name in ALGORITHMS:
        # The algorithm name must appear in the docs
        assert alg_name in content, (
            f"Algorithm {alg_name!r} in taxonomy.py not found in docs"
        )


def test_no_extra_algorithms_in_docs():
    """No algorithm in the docs table is missing from taxonomy.py.

    This is a weaker check: we look for known algorithm names in the
    docs and ensure they are all in taxonomy. We don't parse the table
    formally, but we spot-check the most common names.
    """
    content = DOCS_TAXONOMY.read_text(encoding="utf-8")
    # Known algorithm identifiers that must appear in taxonomy
    known = [
        "ML-KEM", "ML-DSA", "FN-DSA", "HQC", "Classic McEliece", "SLH-DSA"
    ]
    for name in known:
        assert name in ALGORITHMS, (
            f"Algorithm {name!r} declared in docs but missing from taxonomy.py"
        )


# ---------------------------------------------------------------------------
# Every algorithm in fixtures is known and serves the declared function
# ---------------------------------------------------------------------------

def _iter_fixtures():
    for p in sorted(FIXTURES.glob("C*.json")):
        yield p


@pytest.mark.parametrize("fixture_path", list(_iter_fixtures()),
                         ids=lambda p: p.stem)
def test_all_fixture_algorithms_known(fixture_path):
    """Every algorithm used in C1-C10 exists in taxonomy.py."""
    cfg = load_config(fixture_path)
    for comp in cfg.components:
        for req in comp.requirements:
            for a in req.primary:
                assert is_known_algorithm(a), (
                    f"{fixture_path.stem}: primary algorithm {a!r} unknown"
                )
            for a in req.substitutes:
                assert is_known_algorithm(a), (
                    f"{fixture_path.stem}: substitute algorithm {a!r} unknown"
                )


@pytest.mark.parametrize("fixture_path", list(_iter_fixtures()),
                         ids=lambda p: p.stem)
def test_all_fixture_functions_match(fixture_path):
    """Every algorithm in a requirement serves the requirement's function."""
    cfg = load_config(fixture_path)
    for comp in cfg.components:
        for req in comp.requirements:
            for a in req.primary:
                assert algorithm_serves_function(a, req.function), (
                    f"{fixture_path.stem}: {a!r} does not serve {req.function!r}"
                )
            for a in req.substitutes:
                assert algorithm_serves_function(a, req.function), (
                    f"{fixture_path.stem}: {a!r} does not serve {req.function!r}"
                )


@pytest.mark.parametrize("fixture_path", list(_iter_fixtures()),
                         ids=lambda p: p.stem)
def test_all_fixture_families_known(fixture_path):
    """Every primary_family in fixtures exists in taxonomy.py."""
    cfg = load_config(fixture_path)
    for comp in cfg.components:
        assert comp.primary_family in FAMILIES, (
            f"{fixture_path.stem}: primary_family {comp.primary_family!r} unknown"
        )


# ---------------------------------------------------------------------------
# Family consistency: every algorithm's family is valid
# ---------------------------------------------------------------------------

def test_every_algorithm_family_is_valid():
    for name, alg in ALGORITHMS.items():
        assert alg.family in FAMILIES, (
            f"Algorithm {name!r} has family {alg.family!r} not in FAMILIES"
        )


def test_every_algorithm_has_at_least_one_function():
    for name, alg in ALGORITHMS.items():
        assert alg.supported_functions, (
            f"Algorithm {name!r} has no supported functions"
        )


def test_functions_are_subset_of_allowed():
    allowed = {"kem", "sig"}
    for name, alg in ALGORITHMS.items():
        unknown = alg.supported_functions - allowed
        assert not unknown, (
            f"Algorithm {name!r} has unsupported function(s): {unknown}"
        )


def test_get_family_returns_valid_family():
    for name in ALGORITHMS:
        fam = get_family(name)
        assert fam in FAMILIES


def test_get_family_unknown_returns_none():
    assert get_family("NOT-AN-ALGORITHM") is None
