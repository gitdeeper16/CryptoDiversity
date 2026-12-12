"""v0.7.0 — Temporal correlation query functions.

Deterministic, declared model of time-varying membership in
correlation groups. No probabilities, no inference, no simulation.

See docs/v0.7.0/temporal_correlation_spec.md for the full specification.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Set, Union

if TYPE_CHECKING:
    from .config import Configuration


class TemporalDomainError(ValueError):
    """Raised when a query time t is outside [t_min, t_max). (E63)"""

    def __init__(self, t: float, t_min: float, t_max: float):
        self.t = t
        self.t_min = t_min
        self.t_max = t_max
        super().__init__(
            f"Query time t={t} outside domain [{t_min}, {t_max}) (E63)"
        )


def _check_domain(config: "Configuration", t: float) -> None:
    """Raise TemporalDomainError if t is outside [t_min, t_max)."""
    if config.temporal_horizon is None:
        raise ValueError("temporal_horizon is not set on this configuration")
    t_min, t_max = config.temporal_horizon
    if not (t_min <= t < t_max):
        raise TemporalDomainError(t, t_min, t_max)


def groups_at(config: "Configuration", t: float) -> List[str]:
    """Return group_ids active at time t, sorted deterministically."""
    _check_domain(config, t)
    active = {
        iv.group_id
        for iv in config.correlation_intervals
        if iv.start <= t < iv.end
    }
    return sorted(active)


def affected_at(config: "Configuration", t: float) -> Set[str]:
    """Union of affected component ids across all groups active at t."""
    _check_domain(config, t)
    result: Set[str] = set()
    for iv in config.correlation_intervals:
        if iv.start <= t < iv.end:
            result.update(iv.affected)
    return result


def coverage_at(config: "Configuration", t: float) -> Union[float, str]:
    """Fraction of components affected by at least one active group at t.

    Returns "not_evaluable" if N == 0.
    """
    _check_domain(config, t)
    n = len(config.components)
    if n == 0:
        return "not_evaluable"
    return len(affected_at(config, t)) / n


def change_points(config: "Configuration") -> List[float]:
    """Sorted list of times in [t_min, t_max) where membership changes."""
    if config.temporal_horizon is None:
        raise ValueError("temporal_horizon is not set on this configuration")
    t_min, t_max = config.temporal_horizon

    points: Set[float] = set()
    for iv in config.correlation_intervals:
        if t_min < iv.start < t_max:
            points.add(iv.start)
        if t_min < iv.end < t_max:
            points.add(iv.end)

    any_active_at_min = any(
        iv.start <= t_min < iv.end
        for iv in config.correlation_intervals
    )
    result = sorted(points)
    if any_active_at_min and (not result or result[0] != t_min):
        result = [t_min] + result
    return result
