"""v0.7.0 — Tests for temporal correlation validation (E60-E64)."""

import json
import tempfile
from pathlib import Path

import pytest

from cryptodiversity.config import (
    Component,
    Configuration,
    CorrelationInterval,
    Requirement,
    load_config,
    ConfigFormatError,
)
from cryptodiversity.validate import validate_temporal
from cryptodiversity.temporal import groups_at, TemporalDomainError


def _comp(cid="c1"):
    return Component(
        id=cid,
        primary_requirement="KEM",
        primary_family="LAT",
        primary_family_rationale="x",
        requirements=[Requirement(function="KEM", primary=["ML-KEM-768"])],
        implementation="lib1",
    )


def _cfg(**kwargs):
    return Configuration(id="t", description="t", components=[_comp()], **kwargs)


def _load_json(data):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(data, f)
        path = f.name
    try:
        return load_config(path)
    finally:
        Path(path).unlink()


def _minimal_data(**extra):
    base = {
        "id": "t", "description": "t",
        "components": [{
            "id": "c1", "primary_requirement": "KEM",
            "primary_family": "LAT", "primary_family_rationale": "x",
            "requirements": [{"function": "KEM", "primary": ["ML-KEM-768"]}],
            "implementation": "lib1",
        }],
    }
    base.update(extra)
    return base


# ---- E60 ----

def test_e60_horizon_invalid():
    cfg = _cfg(temporal_horizon=(10.0, 5.0))
    errs = validate_temporal(cfg)
    assert any("E60" in e.code for e in errs)


def test_e60_horizon_equal():
    cfg = _cfg(temporal_horizon=(5.0, 5.0))
    errs = validate_temporal(cfg)
    assert any("E60" in e.code for e in errs)


def test_e60_horizon_valid():
    cfg = _cfg(temporal_horizon=(0.0, 10.0))
    errs = validate_temporal(cfg)
    assert not any("E60" in e.code for e in errs)


# ---- E61 ----

def test_e61_start_equals_end_in_loader():
    data = _minimal_data(
        temporal_horizon=[0.0, 10.0],
        correlation_intervals=[
            {"group_id": "g1", "start": 2.0, "end": 2.0, "affected": ["c1"]},
        ],
    )
    with pytest.raises(ConfigFormatError) as excinfo:
        _load_json(data)
    assert "E61" in str(excinfo.value)


# ---- E62 ----

def test_e62_overlap_in_loader():
    data = _minimal_data(
        temporal_horizon=[0.0, 10.0],
        correlation_intervals=[
            {"group_id": "g1", "start": 1.0, "end": 5.0, "affected": ["c1"]},
            {"group_id": "g1", "start": 3.0, "end": 7.0, "affected": ["c1"]},
        ],
    )
    with pytest.raises(ConfigFormatError) as excinfo:
        _load_json(data)
    assert "E62" in str(excinfo.value)


def test_e62_same_group_non_overlapping_ok():
    data = _minimal_data(
        temporal_horizon=[0.0, 10.0],
        correlation_intervals=[
            {"group_id": "g1", "start": 1.0, "end": 3.0, "affected": ["c1"]},
            {"group_id": "g1", "start": 5.0, "end": 7.0, "affected": ["c1"]},
        ],
    )
    cfg = _load_json(data)  # should not raise
    assert len(cfg.correlation_intervals) == 2


def test_e62_different_groups_overlap_ok():
    data = _minimal_data(
        temporal_horizon=[0.0, 10.0],
        correlation_intervals=[
            {"group_id": "g1", "start": 1.0, "end": 5.0, "affected": ["c1"]},
            {"group_id": "g2", "start": 3.0, "end": 7.0, "affected": ["c1"]},
        ],
    )
    cfg = _load_json(data)  # should not raise
    assert len(cfg.correlation_intervals) == 2


# ---- E63 ----

def test_e63_query_below_domain():
    cfg = _cfg(
        temporal_horizon=(0.0, 10.0),
        correlation_intervals=[
            CorrelationInterval(group_id="g1", start=1.0, end=5.0, affected=["c1"]),
        ],
    )
    with pytest.raises(TemporalDomainError):
        groups_at(cfg, -0.1)


def test_e63_query_at_t_max():
    cfg = _cfg(temporal_horizon=(0.0, 10.0))
    with pytest.raises(TemporalDomainError):
        groups_at(cfg, 10.0)


def test_e63_query_at_t_min_valid():
    cfg = _cfg(temporal_horizon=(0.0, 10.0))
    groups_at(cfg, 0.0)  # should not raise


def test_e63_query_just_below_t_max_valid():
    cfg = _cfg(temporal_horizon=(0.0, 10.0))
    groups_at(cfg, 9.999)  # should not raise


# ---- E64 ----

def test_e64_intervals_without_horizon():
    data = _minimal_data(
        correlation_intervals=[
            {"group_id": "g1", "start": 1.0, "end": 3.0, "affected": ["c1"]},
        ],
    )
    with pytest.raises(ConfigFormatError) as excinfo:
        _load_json(data)
    assert "E64" in str(excinfo.value)
