"""CryptoDiversity — Cryptographic Taxonomy.

This module is the single source of truth for:
- algorithm families (broad mathematical assumption families),
- operational algorithms and their families,
- functional bindings (which cryptographic function each algorithm serves),
- taxonomy version and status.

Every algorithm or family used anywhere else in the package MUST be
declared here. If it is not here, it is unknown.

Versions:
- TAXONOMY_VERSION must match docs/crypto_taxonomy.md.
- TAXONOMY_STATUS is "draft" until the taxonomy is frozen.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


# ---------------------------------------------------------------------------
# Version
# ---------------------------------------------------------------------------

TAXONOMY_VERSION: str = "0.1.0-draft"
TAXONOMY_STATUS: str = "draft"


# ---------------------------------------------------------------------------
# Family definitions
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Family:
    id: str          # short canonical identifier
    name: str        # human-readable name
    description: str


FAMILIES: Dict[str, Family] = {
    "LAT": Family(
        id="LAT",
        name="Lattice-based",
        description=(
            "Algorithms whose hardness assumption is the difficulty of "
            "lattice problems (Module-LWE, NTRU lattice, SVP, CVP)."
        ),
    ),
    "COD": Family(
        id="COD",
        name="Code-based",
        description=(
            "Algorithms whose hardness assumption is the difficulty of "
            "decoding random linear codes (quasi-cyclic or Goppa)."
        ),
    ),
    "HASH": Family(
        id="HASH",
        name="Hash-based",
        description=(
            "Algorithms whose security relies on the preimage and "
            "collision resistance of hash functions."
        ),
    ),
}


# ---------------------------------------------------------------------------
# Algorithm definitions
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Algorithm:
    name: str
    family: str                # must be a key in FAMILIES
    supported_functions: frozenset  # subset of {"kem", "sig"}
    status: str
    source: str


ALGORITHMS: Dict[str, Algorithm] = {
    "ML-KEM": Algorithm(
        name="ML-KEM",
        family="LAT",
        supported_functions=frozenset({"kem"}),
        status="Standard (FIPS 203, Aug 2024)",
        source="NIST FIPS 203",
    ),
    "ML-DSA": Algorithm(
        name="ML-DSA",
        family="LAT",
        supported_functions=frozenset({"sig"}),
        status="Standard (FIPS 204, Aug 2024)",
        source="NIST FIPS 204",
    ),
    "FN-DSA": Algorithm(
        name="FN-DSA",
        family="LAT",
        supported_functions=frozenset({"sig"}),
        status="Selected for standardization; FIPS 206 in development",
        source="NIST FN-DSA project page",
    ),
    "HQC": Algorithm(
        name="HQC",
        family="COD",
        supported_functions=frozenset({"kem"}),
        status="Selected for standardization (announced 2025-03-11)",
        source="NIST news release, 2025-03-11",
    ),
    "Classic McEliece": Algorithm(
        name="Classic McEliece",
        family="COD",
        supported_functions=frozenset({"kem"}),
        status="NIST PQC 4th round; not selected for standardization",
        source="NIST PQC round 4",
    ),
    "SLH-DSA": Algorithm(
        name="SLH-DSA",
        family="HASH",
        supported_functions=frozenset({"sig"}),
        status="Standard (FIPS 205, Aug 2024)",
        source="NIST FIPS 205",
    ),
}


# ---------------------------------------------------------------------------
# Accessors
# ---------------------------------------------------------------------------

def is_known_family(family_id: str) -> bool:
    """Return True iff family_id is a known broad family."""
    return family_id in FAMILIES


def is_known_algorithm(name: str) -> bool:
    """Return True iff name is a known algorithm."""
    return name in ALGORITHMS


def get_family(name: str) -> Optional[str]:
    """Return the broad family of an algorithm, or None if unknown."""
    alg = ALGORITHMS.get(name)
    return alg.family if alg else None


def get_function(name: str) -> Optional[frozenset]:
    """Return the supported functions of an algorithm, or None if unknown."""
    alg = ALGORITHMS.get(name)
    return alg.supported_functions if alg else None


def algorithm_serves_function(name: str, function: str) -> bool:
    """Return True iff the algorithm serves the given function."""
    alg = ALGORITHMS.get(name)
    if alg is None:
        return False
    return function in alg.supported_functions
