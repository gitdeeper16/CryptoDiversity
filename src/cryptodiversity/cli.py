"""CryptoDiversity — Command line interface.

Commands:
  validate PATH          Validate a single configuration.
  analyze PATH           Analyze a single configuration.
  analyze-dir DIR        Analyze all *.json configurations in a directory.

Exit codes:
  0  Success
  1  Validation failed (for at least one config)
  2  Input error (missing file/dir, JSON syntax error, format error)
  3  Internal error

Behavior:
  - The CLI validates each configuration BEFORE analysis.
  - If validation fails, errors go to stderr; no JSON is emitted.
  - All JSON output goes to stdout; all messages to stderr.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import List, Optional

from .config import ConfigFormatError, Scenario, load_config
from .report import Report, analyze, analyze_checked, report_to_csv_rows, report_to_json
from .validate import validate_config

__version__ = "0.1.0"


def _print_errors(errors, stream=None) -> None:
    if stream is None:
        stream = sys.stderr
    for e in errors:
        print(f"  [{e.code}] {e.location}: {e.message}", file=stream)


def _load_and_validate(path: Path):
    """Load and validate a single file. Returns (config, errors) or (None, None)
    with an exit code if loading failed structurally."""
    try:
        cfg = load_config(path)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return None, None, 2
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON in {path}: {e}", file=sys.stderr)
        return None, None, 2
    except ConfigFormatError as e:
        print(f"ERROR: invalid configuration format in {path}:", file=sys.stderr)
        for msg in e.messages:
            print(f"  {msg}", file=sys.stderr)
        return None, None, 2
    return cfg, validate_config(cfg), 0


def cmd_validate(args) -> int:
    path = Path(args.path)
    cfg, errors, code = _load_and_validate(path)
    if cfg is None:
        return code

    if errors:
        print(f"INVALID: {path} ({len(errors)} error(s))", file=sys.stderr)
        _print_errors(errors)
        return 1

    print(f"VALID: {path}", file=sys.stderr)
    return 0


def _write_csv(report: Report, csv_path: Path) -> None:
    rows = report_to_csv_rows(report)
    fieldnames = ["config_id", "metric", "key", "value"]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _load_scenario(path_str: str) -> Scenario:
    """Load a Scenario from a JSON file.

    Expected format:
        {"failed_implementations": [...], "failed_dependencies": [...]}
    Both fields are optional.
    """
    import json
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"Scenario file not found: {path_str}")
    with path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)
    if not isinstance(raw, dict):
        raise ConfigFormatError([f"scenario: expected object, got {type(raw).__name__}"])

    impls = raw.get("failed_implementations", [])
    deps = raw.get("failed_dependencies", [])
    if not isinstance(impls, list):
        raise ConfigFormatError([f"scenario.failed_implementations: expected list"])
    if not isinstance(deps, list):
        raise ConfigFormatError([f"scenario.failed_dependencies: expected list"])
    return Scenario(
        failed_implementations=list(impls),
        failed_dependencies=list(deps),
    )


def cmd_analyze(args) -> int:
    path = Path(args.path)
    cfg, errors, code = _load_and_validate(path)
    if cfg is None:
        return code

    if errors:
        print(f"INVALID: {path} ({len(errors)} error(s))", file=sys.stderr)
        _print_errors(errors)
        return 1

    scenario = _load_scenario(args.scenario) if args.scenario else None
    if scenario is not None:
        from .validate import validate_scenario
        scenario_errors = validate_scenario(cfg, scenario)
        if scenario_errors:
            print(f"INVALID SCENARIO: {args.scenario}", file=sys.stderr)
            _print_errors(scenario_errors)
            return 1

    report = analyze(
        cfg, scenario=scenario,
        with_bounds=args.with_bounds,
        with_correlation=args.with_correlation,
        with_quantum_exposure=args.with_quantum_exposure,
        with_temporal=args.with_temporal,
        with_schedule=args.with_schedule,
    )
    json_str = report_to_json(report, pretty=args.pretty)

    if args.out_json:
        out_path = Path(args.out_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json_str, encoding="utf-8")
        print(f"JSON written: {out_path}", file=sys.stderr)

    if args.out_csv:
        csv_path = Path(args.out_csv)
        _write_csv(report, csv_path)
        print(f"CSV written: {csv_path}", file=sys.stderr)

    if not args.out_json:
        # Only print to stdout if not writing to file
        print(json_str)

    return 0


def cmd_analyze_dir(args) -> int:
    in_dir = Path(args.dir)
    if not in_dir.exists() or not in_dir.is_dir():
        print(f"ERROR: directory not found: {in_dir}", file=sys.stderr)
        return 2

    json_files = sorted(in_dir.glob("*.json"))
    if not json_files:
        print(f"ERROR: no *.json files in {in_dir}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir) if args.out_dir else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for path in json_files:
        cfg, errors, code = _load_and_validate(path)
        if cfg is None:
            failed += 1
            continue
        if errors:
            print(f"INVALID: {path} ({len(errors)} error(s))", file=sys.stderr)
            _print_errors(errors)
            failed += 1
            continue

        report = analyze(cfg)
        json_str = report_to_json(report, pretty=args.pretty)

        if out_dir:
            out_path = out_dir / f"{report.configuration_id}.json"
            out_path.write_text(json_str, encoding="utf-8")
            print(f"JSON written: {out_path}", file=sys.stderr)

            if args.out_csv:
                csv_path = out_dir / f"{report.configuration_id}.csv"
                _write_csv(report, csv_path)
                print(f"CSV written: {csv_path}", file=sys.stderr)
        else:
            print(json_str)

    return 1 if failed > 0 else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cryptodiversity",
        description="Cryptographic Assumption Concentration analysis.",
    )
    p.add_argument("--version", action="version", version=f"cryptodiversity {__version__}")

    sub = p.add_subparsers(dest="command", required=True)

    # validate
    sp_validate = sub.add_parser("validate", help="Validate a single configuration")
    sp_validate.add_argument("path", help="Path to JSON configuration")
    sp_validate.set_defaults(func=cmd_validate)

    # analyze
    sp_analyze = sub.add_parser("analyze", help="Analyze a single configuration")
    sp_analyze.add_argument("path", help="Path to JSON configuration")
    sp_analyze.add_argument("--out-json", default=None, help="Write JSON to this path")
    sp_analyze.add_argument("--out-csv", default=None, help="Write CSV to this path")
    sp_analyze.add_argument("--scenario", default=None,
                            help="Path to a failure scenario JSON file")
    sp_analyze.add_argument("--with-bounds", action="store_true",
                            help="Include Impact_min and Impact_max (v0.3.0)")
    sp_analyze.add_argument("--with-correlation", action="store_true",
                            help="Include correlation group impacts (requires correlation_groups)")
    sp_analyze.add_argument("--with-quantum-exposure", action="store_true",
                            help="Include quantum resource exposure (requires quantum_budget)")
    sp_analyze.add_argument("--with-temporal", action="store_true",
                             help="Include temporal correlation analysis (v0.7.0)")
    sp_analyze.add_argument("--with-schedule", action="store_true",
                             help="Include migration schedule generation (v0.8.0)")
    sp_analyze.add_argument("--pretty", action="store_true", help="Indented JSON output")
    sp_analyze.set_defaults(func=cmd_analyze)

    # analyze-dir
    sp_dir = sub.add_parser("analyze-dir", help="Analyze all *.json in a directory")
    sp_dir.add_argument("dir", help="Directory containing *.json configurations")
    sp_dir.add_argument("--out-dir", default=None, help="Write reports here")
    sp_dir.add_argument("--out-csv", action="store_true", help="Also write CSV per config")
    sp_dir.add_argument("--pretty", action="store_true", help="Indented JSON output")
    sp_dir.set_defaults(func=cmd_analyze_dir)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as e:
        print(f"INTERNAL ERROR: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
