#!/usr/bin/env python3
"""Validate the EGFR slice sample against the atlas sample schema.

Checks, for every study in sample-data/egfr_first_line_sample.json:
  - required fields exist at study / cohort / arm / result level
  - hazard-ratio results carry a coherent 95% CI (ci_low <= value <= ci_high)
  - every result names a public source and a locator
  - no internal curation fields (notes, archive source ids) leak into the sample

Usage:  python3 scripts/validate_sample.py [path-to-sample.json]
Exit code 0 = valid, 1 = problems found (each printed on its own line).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "sample-data" / "egfr_first_line_sample.json"

STUDY_FIELDS = ("study_id", "name", "sponsor", "phase", "status", "enrollment")
COHORT_FIELDS = ("cohort_id", "label", "gene", "variant", "line", "arms", "results")
ARM_FIELDS = ("arm_id", "label", "role", "regimen")
RESULT_FIELDS = ("endpoint", "value", "value_type", "source", "source_locator")
FORBIDDEN_KEYS = {"notes", "sourceId", "source_id_internal", "display_decisions"}


def check_keys(obj: dict, fields: tuple, where: str, errors: list) -> None:
    for f in fields:
        if f not in obj or obj[f] in (None, "", []):
            errors.append(f"{where}: missing or empty field '{f}'")


def scan_forbidden(obj, where: str, errors: list) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_KEYS:
                errors.append(f"{where}: forbidden internal field '{k}' present")
            scan_forbidden(v, f"{where}.{k}", errors)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            scan_forbidden(v, f"{where}[{i}]", errors)


def validate(path: Path) -> list:
    errors: list = []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data.get("_readme"):
        errors.append("root: missing '_readme' slice disclaimer")
    studies = data.get("studies")
    if not studies:
        errors.append("root: 'studies' is missing or empty")
        return errors
    for entry in studies:
        study = entry.get("study", {})
        name = study.get("name", "<unnamed>")
        check_keys(study, STUDY_FIELDS, f"study {name}", errors)
        cohort = entry.get("cohort", {})
        check_keys(cohort, COHORT_FIELDS, f"study {name} cohort", errors)
        for arm in cohort.get("arms", []):
            check_keys(arm, ARM_FIELDS, f"study {name} arm {arm.get('arm_id')}", errors)
        for res in cohort.get("results", []):
            where = f"study {name} result {res.get('endpoint')}"
            check_keys(res, RESULT_FIELDS, where, errors)
            if str(res.get("endpoint", "")).startswith("hr"):
                lo, hi, val = res.get("ci_low"), res.get("ci_high"), res.get("value")
                if lo is None or hi is None:
                    errors.append(f"{where}: HR result without confidence interval")
                elif not (lo <= val <= hi):
                    errors.append(f"{where}: value {val} outside CI [{lo}, {hi}]")
                if not res.get("ci_level"):
                    errors.append(f"{where}: HR result without ci_level")
    scan_forbidden(data, "root", errors)
    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    errors = validate(path)
    if errors:
        print(f"INVALID: {path} ({len(errors)} problem(s))")
        for e in errors:
            print(f"  - {e}")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    n_results = sum(len(s["cohort"]["results"]) for s in data["studies"])
    print(f"OK: {path.name} — {len(data['studies'])} studies, {n_results} results, schema valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
