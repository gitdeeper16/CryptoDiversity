"""CryptoDiversity — Cryptographic Assumption Concentration and Dependency Risk Analysis."""

__version__ = "0.1.0"

from .taxonomy import (
    TAXONOMY_VERSION,
    TAXONOMY_STATUS,
    FAMILIES,
    ALGORITHMS,
    get_family,
    get_function,
    is_known_algorithm,
    is_known_family,
)
from .config import (
    Configuration,
    Component,
    Requirement,
    ValidationError,
    ConfigFormatError,
    load_config,
)
from .validate import validate_config
from .temporal import (
    groups_at,
    affected_at,
    coverage_at,
    change_points,
    TemporalDomainError,
)
from .scheduling import (
    MigrationSchedule,
    ScheduledTask,
    compute_schedule,
    SchedulingError,
)
from .metrics import (
    compute_hhi,
    compute_impact,
    compute_all_impacts,
    compute_impl_exposure,
    compute_impl_impact,
    compute_capable_under,
)
from .report import (
    Report,
    ComponentResult,
    FamilyImpact,
    ImplementationExposure,
    ImplementationImpact,
    analyze,
    analyze_checked,
)

__all__ = [
    "__version__",
    "TAXONOMY_VERSION",
    "TAXONOMY_STATUS",
    "FAMILIES",
    "ALGORITHMS",
    "get_family",
    "get_function",
    "is_known_algorithm",
    "is_known_family",
    "Configuration",
    "Component",
    "Requirement",
    "ValidationError",
    "ConfigFormatError",
    "load_config",
    "validate_config",
    "compute_hhi",
    "compute_impact",
    "compute_all_impacts",
    "compute_impl_exposure",
    "compute_impl_impact",
    "compute_capable_under",
    "Report",
    "ComponentResult",
    "FamilyImpact",
    "ImplementationExposure",
    "ImplementationImpact",
    "analyze",
    "analyze_checked",
    "groups_at",
    "affected_at",
    "coverage_at",
    "change_points",
    "TemporalDomainError",
    "MigrationSchedule",
    "ScheduledTask",
    "compute_schedule",
    "SchedulingError",
]
