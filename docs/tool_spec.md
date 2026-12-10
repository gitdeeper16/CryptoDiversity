# CryptoDiversity — Tool Specification

Version: v0.1.0-draft
Status: DRAFT — five revisions applied. Pending final review.
Companion to: docs/crypto_taxonomy.md (v0.1.0-draft)

Purpose: Define the API, validation rules, input/output formats,
and test plan for the CryptoDiversity analysis tool. No code is
written until this document is approved.

---

## 0. Environment

- Python >= 3.10 (uses `list[str]`, `float | None`).
- No third-party runtime dependencies (stdlib only: `json`,
  `dataclasses`, `pathlib`, `argparse`).
- pytest for tests (dev-only).

---

## 1. Decisions (fixed)

| # | Area        | Decision                                                              |
|---|-------------|-----------------------------------------------------------------------|
| 1 | Interface   | Python library + CLI.                                                 |
| 2 | Input       | JSON only.                                                            |
| 3 | Output      | JSON (authoritative) + optional CSV (analysis).                       |
| 4 | Validation  | Reject invalid configuration. No silent error suppression.            |
| 5 | Tests       | pytest. C1–C10 ground truth + edge cases + validation.                |

---

## 2. Taxonomy dependencies

### 2.1 Function binding (defined in crypto_taxonomy.md §1.3)

The tool relies on the `supported_functions` mapping declared in
the taxonomy. Any requirement (primary or substitute) that lists an
algorithm not serving the requirement's function is rejected with
`ALGORITHM_FUNCTION_MISMATCH`.

### 2.2 Taxonomy version reporting

`crypto_taxonomy.md` is v0.1.0-**draft**. The tool reports both
`taxonomy_version` and `taxonomy_status`. It does not claim
"frozen" until the taxonomy is actually frozen.

---

## 3. Python library API

Module: `cryptodiversity`

### 3.1 Data classes

```python
@dataclass
class Requirement:
    function: str            # "kem" or "sig"
    primary: list[str]
    substitutes: list[str]

@dataclass
class Component:
    id: str
    primary_requirement: str
    primary_family: str
    primary_family_rationale: str
    requirements: list[Requirement]
    implementation: str

@dataclass
class Configuration:
    id: str
    description: str
    components: list[Component]

@dataclass
class ValidationError:
    code: str
    message: str
    location: str

@dataclass
class FamilyImpact:
    family: str
    impact: float
    incapable_components: list[str]

@dataclass
class ImplementationExposure:
    implementation: str
    exposure: float
    dependent_components: list[str]

@dataclass
class ImplementationImpact:
    implementation: str
    scope: str
    impact: float
    incapable_components: list[str]

@dataclass
class ComponentResult:
    id: str
    primary_family: str
    capable_under: dict[str, bool]

@dataclass
class Report:
    configuration_id: str
    hhi: float
    family_impact: dict[str, FamilyImpact]
    implementation_exposure: dict[str, ImplementationExposure]
    implementation_impact: list[ImplementationImpact]
    component_results: list[ComponentResult]
    warnings: list[str]
    taxonomy_version: str
    taxonomy_status: str
    tool_version: str
```

### 3.2 Public functions

```python
def load_config(path: str | Path) -> Configuration:
    """Load and structurally parse a JSON configuration.
    Raises FileNotFoundError, json.JSONDecodeError, ConfigFormatError.
    Does NOT perform semantic validation."""

def validate_config(config: Configuration) -> list[ValidationError]:
    """Return all semantic validation errors. Empty list = valid."""

def compute_hhi(config: Configuration) -> float:
    """Primary-Family Concentration. Requires a valid config."""

def compute_impact(config: Configuration, family: str) -> FamilyImpact:
    """Family Failure Impact for one family.
    Uses the Capable(c, f) definition in section 3.3."""

def compute_all_impacts(config: Configuration) -> dict[str, FamilyImpact]:
    """Impact for every family present in the config."""

def compute_impl_exposure(config: Configuration, implementation: str) -> ImplementationExposure:
    """Structural exposure. Formula in section 7.1."""

def compute_impl_impact(
    config: Configuration,
    implementation: str,
    scope: str = "whole_library",
) -> ImplementationImpact:
    """Analytical impact under a documented scope.
    v0.1.0: only scope="whole_library" supported.
    Raises ValueError on any other scope. Formula in section 7.2."""

def analyze(config: Configuration) -> Report:
    """Full analysis. Requires a valid config."""

def analyze_checked(config: Configuration) -> Report | list[ValidationError]:
    """Validate first. If invalid, returns the error list.
    If valid, returns a Report."""
```

### 3.3 Capability under family failure

A component is capable under failure of family f iff every
requirement has at least one path (primary or substitute) whose
algorithm does NOT belong to f.

```
Paths(r) = primary(r) union substitutes(r)

Capable(c, f) :=  AND over r in requirements(c) of
                  [ EXISTS a in Paths(r) : family(a) != f ]

Incapable(c, f) :=  EXISTS r in requirements(c) :
                    FOR ALL a in Paths(r) : family(a) == f
```

compute_impact(config, f) counts incapable components:

```
Impact(f) = |{c : Incapable(c, f)}| / N
```

ComponentResult.capable_under[f] = Capable(c, f).
Same definition, no duplication.

### 3.4 Version constants

```python
TAXONOMY_VERSION = "0.1.0-draft"
TAXONOMY_STATUS  = "draft"
TOOL_VERSION     = "0.1.0"
```

## 4. CLI

Executable: cryptodiversity (after pip install -e .).

### 4.1 Commands

CLI contract (mandatory): The CLI MUST validate each configuration
before analysis. If validation fails, it MUST emit validation errors
to stderr, produce NO metrics JSON for that configuration, and return
exit code 1. The CLI MUST NOT call analyze() on an invalid
configuration.

```bash
cryptodiversity validate path/to/config.json
cryptodiversity analyze path/to/config.json
cryptodiversity analyze path/to/config.json --out-json reports/C1.json --out-csv reports/C1.csv
cryptodiversity analyze-dir configs/ --out-dir reports/
```

Behavior of analyze-dir (mandatory):

· For each *.json file:
  · Validate first.
  · If valid: run analyze(), write report to <out-dir>/<config_id>.json.
  · If invalid: emit errors to stderr; produce no report file.
· Exit code: 1 if at least one config failed validation, 0 otherwise.
· Exit code 2 if the input directory does not exist or is empty.

### 4.2 Exit codes

Code Meaning
0 Success
1 Validation failed
2 Input error (file missing, JSON syntax)
3 Internal error

### 4.3 stdout / stderr

· stdout: JSON only.
· stderr: human-readable messages.
· --pretty: indented JSON on stdout.

## 5. Validation rules

validate_config returns list[ValidationError]. Any error
prevents metric computation.

### 5.1 Error codes

Code Trigger
UNKNOWN_FAMILY primary_family or algorithm family not in taxonomy.
UNKNOWN_ALGORITHM Algorithm name not in taxonomy.
ALGORITHM_FUNCTION_MISMATCH Algorithm does not serve the declared function.
PRIMARY_MISSING Requirement with empty primary.
DUPLICATE_COMPONENT_ID Two components share id.
DUPLICATE_REQUIREMENT Two requirements of one component share function.
PRIMARY_FAMILY_MISSING primary_family empty/absent.
PRIMARY_REQUIREMENT_MISSING primary_requirement empty/absent.
PRIMARY_REQUIREMENT_NOT_FOUND primary_requirement not among component's requirements.
PRIMARY_FAMILY_INCONSISTENT primary_family does not equal the family of every primary algorithm in the primary_requirement.
RATIONALE_MISSING primary_family_rationale empty.
EMPTY_COMPONENTS components is empty.
EMPTY_CONFIG_ID id is empty.
EMPTY_DESCRIPTION description is empty.
EMPTY_REQUIREMENTS Component has no requirements.
EMPTY_FUNCTION Requirement function is empty.
IMPLEMENTATION_MISSING Component implementation is empty.


**Note on `EMPTY_COMPONENTS`**: this error code can be produced by
both layers:
- `config.py::load_config` raises `ConfigFormatError` for
  `components: []` (structural).
- `validate.py::validate_config` would also produce
  `EMPTY_COMPONENTS` if it somehow received such a config
  (defensive layer).

In practice, the structural check fires first, so `validate_config`
never sees an empty components list. The defensive check is kept
for robustness.

### 5.2 PRIMARY_FAMILY_INCONSISTENT — strengthened

The check requires all primary algorithms in the
primary_requirement to share the same family, and that family
must equal primary_family.

Rationale: primary_family feeds HHI. If primary algorithms span
multiple families, primary_family becomes ambiguous, and HHI
becomes dependent on an arbitrary choice. v0.1.0 does not model
multi-family primaries.

If you need multi-family primaries, that is a different experiment
(v0.2.0+), not a tweak to v0.1.0.

### 5.3 Silence is not an option

If any error is returned, the tool MUST NOT emit metrics.

---

## 6. Output formats

### 6.1 JSON (authoritative)

```json
{
  "configuration_id": "C6",
  "hhi": 0.5555555555555556,
  "family_impact": {
    "LAT": { "family": "LAT", "impact": 0.3333333333333333,
             "incapable_components": ["A"] },
    "COD": { "family": "COD", "impact": 0.3333333333333333,
             "incapable_components": ["B"] }
  },
  "implementation_exposure": {
    "build-a": { "implementation": "build-a",
                 "exposure": 0.3333333333333333,
                 "dependent_components": ["A"] },
    "build-b": { "implementation": "build-b",
                 "exposure": 0.3333333333333333,
                 "dependent_components": ["B"] },
    "build-c": { "implementation": "build-c",
                 "exposure": 0.3333333333333333,
                 "dependent_components": ["C"] }
  },
  "implementation_impact": [
    { "implementation": "build-a", "scope": "whole_library",
      "impact": 0.3333333333333333, "incapable_components": ["A"] },
    { "implementation": "build-b", "scope": "whole_library",
      "impact": 0.3333333333333333, "incapable_components": ["B"] },
    { "implementation": "build-c", "scope": "whole_library",
      "impact": 0.3333333333333333, "incapable_components": ["C"] }
  ],
  "component_results": [
    { "id": "A", "primary_family": "LAT",
      "capable_under": {"LAT": false, "COD": true, "HASH": true} }
  ],
  "warnings": [],
  "taxonomy_version": "0.1.0-draft",
  "taxonomy_status": "draft",
  "tool_version": "0.1.0"
}
```

implementation_impact is a list, always populated (one entry
per distinct implementation).

### 6.2 CSV (optional)

```
config_id,metric,key,value
C6,hhi,,0.5556
C6,family_impact,LAT,0.3333
C6,family_impact,COD,0.3333
C6,impl_exposure,build-a,0.3333
C6,impl_impact,build-a,0.3333
```

JSON is authoritative.

---

## 7. Type B semantics (v0.1.0)

### 7.1 Assumption

In v0.1.0, no alternative implementation paths are modeled. Any
component assigned to implementation X loses its required
cryptographic capabilities when X fails under whole_library.

This is a documented modeling assumption of the experiment. It is
not a claim about real systems. It is recorded here and in every
report's warnings field (a single warning line, once per report):
"v0.1.0 assumption: no alternative implementation paths modeled".

### 7.2 Formulas

```
Exposure(i) = |{c : implementation(c) = i}| / N

ImplImpact(i, whole_library) = |{c : implementation(c) = i}| / N
```

where N = total number of components, and the sets are over all
components in the configuration.

The two formulas produce the same numeric value in v0.1.0 because
of the §7.1 assumption. They remain distinct concepts:

· Exposure: fraction of components depending on i.
· Impact: fraction of components losing required capability
  when i fails.

The distinction becomes measurable in v0.2.0 when alternative
implementation paths are modeled.

### 7.3 Deferred scopes

· algorithm_module — deferred to v0.2.0.
· build_artifact — deferred to v0.2.0.

compute_impl_impact(..., scope=X) for deferred X raises
ValueError("scope not supported in v0.1.0: <name>").

---

## 8. Test plan (pytest)

### 8.1 Ground truth — C1 to C10

tests/fixtures/configs/C*.json loaded, validated, analyzed.
Compared to hard-coded expected dict.

Test ID Assertion
GT_C1 HHI = 1.0, Impact(LAT) = 1.0
GT_C2 HHI = 1.0, Impact(LAT) = 1.0
GT_C3 HHI = 1.0, Impact(COD) = 1.0
GT_C4 HHI = 1.0, Impact(LAT) = 1.0
GT_C5 HHI = 1.0, Impact(LAT) = 1.0
GT_C6 HHI = 5/9, Impact(LAT) = 1/3, Impact(COD) = 1/3
GT_C7 HHI = 5/9, Impact(LAT) = 1/3, Impact(HASH) = 1/3
GT_C8 HHI = 1/3, Impact per family = 1/3
GT_C9 Same as C8 + ImplExposure(shared) = 1.0 + ImplImpact(shared, whole_library) = 1.0
GT_C10 Same as C8 + ImplExposure per build = 1/3 + ImplImpact per build = 1/3

### 8.2 Independence tests

Test ID Assertion
IND_1 In C6, HHI ≠ Impact (diff = 5/9 − 1/3, tol 1e-9).
IND_2 C9 and C10 have identical Type A metrics.
IND_3 C9 and C10 have different Type B metrics.

### 8.3 Validation tests

Test ID Assertion
VAL_1 Unknown family → UNKNOWN_FAMILY.
VAL_2 Unknown algorithm → UNKNOWN_ALGORITHM.
VAL_3 SLH-DSA as kem primary → ALGORITHM_FUNCTION_MISMATCH.
VAL_4 SLH-DSA as kem substitute → ALGORITHM_FUNCTION_MISMATCH.
VAL_5 Empty primary → PRIMARY_MISSING.
VAL_6 Duplicate component IDs → DUPLICATE_COMPONENT_ID.
VAL_7 Duplicate requirement functions → DUPLICATE_REQUIREMENT.
VAL_8 Missing primary_family → PRIMARY_FAMILY_MISSING.
VAL_9 Missing primary_requirement → PRIMARY_REQUIREMENT_MISSING.
VAL_10 primary_requirement not found → PRIMARY_REQUIREMENT_NOT_FOUND.
VAL_11 primary_family inconsistent with primary algorithms → PRIMARY_FAMILY_INCONSISTENT.
VAL_12 Empty components → EMPTY_COMPONENTS.
VAL_13 Two families in primary_requirement → PRIMARY_FAMILY_INCONSISTENT (strengthened rule).

### 8.4 Edge case tests

Test ID Assertion
EDGE_1 Single component, single family: HHI = 1.0, Impact = 1.0.
EDGE_2 Three equal families: HHI = 1/3.
EDGE_3 Substitute in same family as primary: Impact unchanged.
EDGE_4 Substitute in different family: Impact decreases.
EDGE_5 compute_impl_impact(..., scope="algorithm_module") raises ValueError.
EDGE_6 compute_impl_impact(..., scope="build_artifact") raises ValueError.

### 8.5 CLI tests

Test ID Assertion
CLI_1 Valid config → exit 0, JSON on stdout.
CLI_2 Invalid config → exit 1, errors on stderr, no JSON.
CLI_3 Missing file → exit 2.
CLI_4 --pretty produces indented JSON.
CLI_5 --out-json writes JSON, stdout still valid JSON.
CLI_6 analyze-dir writes one JSON per config.

### 8.6 Taxonomy consistency tests

Test ID Assertion
TAX_1 TAXONOMY_VERSION in taxonomy.py matches docs/crypto_taxonomy.md.
TAX_2 Every algorithm in configs is in taxonomy.
TAX_3 Every algorithm's function binding matches the requirement it appears in.
TAX_4 The set of algorithms in taxonomy.py equals the set declared in docs/crypto_taxonomy.md.

---

## 9. Package layout

```
CryptoDiversity/
├── pyproject.toml
├── README.md
├── docs/
│   ├── crypto_taxonomy.md
│   └── tool_spec.md
├── src/
│   └── cryptodiversity/
│       ├── __init__.py
│       ├── taxonomy.py
│       ├── config.py
│       ├── validate.py
│       ├── metrics.py
│       ├── report.py
│       └── cli.py
├── tests/
│   ├── fixtures/
│   │   └── configs/
│   │       ├── C1.json … C10.json
│   │       └── invalid/
│   │           ├── unknown_family.json
│   │           ├── unknown_algorithm.json
│   │           ├── wrong_function_primary.json
│   │           ├── wrong_function_substitute.json
│   │           ├── empty_primary.json
│   │           ├── duplicate_component_id.json
│   │           ├── duplicate_requirement.json
│   │           ├── missing_primary_family.json
│   │           ├── missing_primary_requirement.json
│   │           ├── primary_requirement_not_found.json
│   │           ├── primary_family_inconsistent.json
│   │           ├── multi_family_primary.json
│   │           └── empty_components.json
│   ├── test_ground_truth.py
│   ├── test_independence.py
│   ├── test_validation.py
│   ├── test_edge_cases.py
│   ├── test_cli.py
│   └── test_taxonomy_consistency.py
└── reports/                   # git-ignored
```

---

## 10. What this tool does NOT do

· Does not fetch external data.
· Does not run real cryptanalysis.
· Does not decide whether a config is "secure".
· Does not support scopes other than whole_library in v0.1.0.
· Does not model alternative implementation paths in v0.1.0.
· Does not model multi-family primaries.
· Does not validate the taxonomy itself.

---

## 11. Version discipline

· TAXONOMY_VERSION and TAXONOMY_STATUS in taxonomy.py match
  docs/crypto_taxonomy.md.
· TOOL_VERSION follows semver.
· Any change to a family, algorithm, function binding, or metric
  requires:
  · a new version of crypto_taxonomy.md,
  · a new version of this tool spec,
  · a CHANGELOG entry.

---

## 12. Status

DRAFT v0.1.0-draft with five revisions applied:

1. has_alternative_implementation removed; ALT_IMPL_NOT_SUPPORTED removed; whole-library assumption explicit in §7.1 and reported in warnings.
2. Type B formulas explicit in §7.2; Exposure and Impact distinct concepts even when numerically equal in v0.1.0.
3. analyze() always populates implementation_impact (one entry per distinct impl); analyze_checked() added as safe alternative.
4. PRIMARY_FAMILY_INCONSISTENT strengthened: all primary algorithms in the primary_requirement must share one family, and it must equal primary_family. Multi-family primaries rejected.
5. Report produced only for valid configs; validation_status field removed; invalid configs return list[ValidationError].

Pending:

· Consistency check between this spec and crypto_taxonomy.md (algorithm names, families, function bindings, versions).
· Freeze as v0.1.0.
· Implementation.
· Re-verification against C1-C10 ground truth.
