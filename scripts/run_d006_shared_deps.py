#!/usr/bin/env python3
"""D-006: Shared Dependency Failure — Model Boundary Analysis.

All configurations use the v0.2.0-alpha model unchanged.
We compute two values per configuration:

- Impact_alpha(i): the model's Impact_B when implementations are
  treated as independent (the v0.2.0-alpha behavior).
- Impact_shared(i, dep): an analytical value computed outside the
  model, assuming a specific shared dependency `dep` fails and all
  implementations depending on it become unavailable.

The comparison shows how much the model can overestimate resilience
when implementations share a transitive dependency.

No changes are made to config.py, validate.py, metrics.py, or
report.py. The shared-dependency failure model is applied only in
this script.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cryptodiversity.config import load_config
from cryptodiversity.metrics import (
    compute_all_impl_exposures,
    compute_all_impl_impacts,
)
from cryptodiversity.validate import validate_config


FIXTURES = Path(__file__).parent.parent / "tests" / "fixtures" / "configs" / "v0.2.0"

CASES = {
    "D006_A": "d006_a_independent.json",
    "D006_B": "d006_b_shared.json",
    "D006_C": "d006_c_third_independent.json",
}

# Scenario: which implementations share which transitive dependency.
# These are declarations of the failure scenario, not part of the
# configuration schema.
SHARED_DEPS = {
    "D006_A": {},  # no shared dependencies
    "D006_B": {
        "common-crypto-core": ["Lib-A", "Lib-B"],
    },
    "D006_C": {
        "common-crypto-core": ["Lib-A", "Lib-B"],
        # Lib-C does not depend on common-crypto-core
    },
}

# Which dependency is assumed to fail in each case.
FAILED_DEP = {
    "D006_A": None,
    "D006_B": "common-crypto-core",
    "D006_C": "common-crypto-core",
}


def compute_impact_shared(cfg, failed_dep, shared_deps):
    """Analytical Impact_B under failure of `failed_dep`.

    Computed outside the model. An implementation path fails if its
    implementation depends on `failed_dep`.
    """
    if failed_dep is None:
        return None

    # Which implementations depend on the failed dependency?
    failed_impls = set(
        impl for impl, deps in shared_deps.items()
        if failed_dep in deps
    ) if False else set()

    # In SHARED_DEPS structure: {dep: [impls]}
    failed_impls = set(shared_deps.get(failed_dep, []))

    n = len(cfg.components)
    if n == 0:
        return {"implementation": failed_dep, "impact": 0.0,
                "incapable_components": []}

    incapable = []
    for c in cfg.components:
        capable = True
        for r in c.requirements:
            # A requirement is satisfiable if at least one path has an
            # implementation not in failed_impls.
            ok = any(
                p.implementation not in failed_impls
                for p in r.implementation_paths
            )
            if not ok:
                capable = False
                break
        if not capable:
            incapable.append(c.id)

    return {
        "implementation": failed_dep,
        "failed_implementations": sorted(failed_impls),
        "impact": len(incapable) / n,
        "incapable_components": incapable,
    }


def main():
    results = {}

    for case_id, filename in CASES.items():
        path = FIXTURES / filename
        cfg = load_config(path)
        errors = validate_config(cfg)
        if errors:
            print(f"ERROR: {case_id} has validation errors:")
            for e in errors:
                print(f"  [{e.code}] {e.location}: {e.message}")
            continue

        exposures = {impl: d["exposure"]
                     for impl, d in compute_all_impl_exposures(cfg).items()}
        impacts_alpha = {d["implementation"]: d["impact"]
                         for d in compute_all_impl_impacts(cfg)}

        failed_dep = FAILED_DEP[case_id]
        impact_shared = compute_impact_shared(
            cfg, failed_dep, SHARED_DEPS[case_id]
        )

        results[case_id] = {
            "n_components": len(cfg.components),
            "exposures": exposures,
            "impact_alpha": impacts_alpha,
            "failed_dependency": failed_dep,
            "impact_shared": impact_shared,
        }

    # --- Report ---
    print("=" * 74)
    print("D-006: Shared Dependency Failure — Model Boundary Analysis")
    print("=" * 74)
    print()

    for case_id, data in results.items():
        print(f"--- {case_id} (N={data['n_components']}) ---")
        print(f"  Exposure:        {data['exposures']}")
        print(f"  Impact_alpha:    {data['impact_alpha']}")
        print(f"  Failed dep:      {data['failed_dependency']}")
        print(f"  Impact_shared:   {data['impact_shared']}")
        print()

    print("=" * 74)
    print("Analysis")
    print("=" * 74)
    print()
    print("D006_A: no shared dependency.")
    print("        Impact_alpha(Lib-A) == Impact_shared (no dependency to fail).")
    print()
    print("D006_B: Lib-A and Lib-B share common-crypto-core.")
    print("        Impact_alpha(Lib-A): model sees Lib-B as independent fallback")
    print("                            -> resilience reported.")
    print("        Impact_shared: failure of common-crypto-core removes BOTH")
    print("                       Lib-A and Lib-B -> resilience disappears.")
    print()
    print("D006_C: Lib-A and Lib-B share a dependency; Lib-C is independent.")
    print("        Impact_alpha(Lib-A): model sees Lib-B and Lib-C as fallbacks.")
    print("        Impact_shared: failure of common-crypto-core removes Lib-A")
    print("                       and Lib-B, but Lib-C survives -> partial resilience.")
    print()

    # Save JSON
    out = Path(__file__).parent.parent / "reports" / "d006_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
