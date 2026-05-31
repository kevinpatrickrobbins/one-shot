#!/usr/bin/env python3
"""Validate a one-shot run-state.json file.

Usage: python validate_run_state.py <path-to-run-state.json>
Exits 0 and prints OK on success; exits 1 with the first error otherwise.
"""
import json
import sys

STAGES = ["init", "prd", "stack_infra", "contracts", "design", "tickets",
          "implement", "code_audit", "remediate", "finish"]
STATUSES = {"pending", "in_progress", "done", "flagged", "blocked"}


def validate(path: str) -> list[str]:
    errors: list[str] = []
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"could not load JSON: {exc}"]

    if data.get("schema_version") != 1:
        errors.append(f"schema_version must be 1, got {data.get('schema_version')!r}")

    stages = data.get("stages")
    if not isinstance(stages, dict):
        return errors + ["'stages' must be an object"]

    missing = [s for s in STAGES if s not in stages]
    if missing:
        errors.append(f"missing stage keys: {missing}")
    extra = [s for s in stages if s not in STAGES]
    if extra:
        errors.append(f"unexpected stage keys: {extra}")

    for name, stage in stages.items():
        if not isinstance(stage, dict) or "status" not in stage:
            errors.append(f"stage {name!r} must be an object with a 'status'")
            continue
        if stage["status"] not in STATUSES:
            errors.append(f"stage {name!r} has invalid status {stage['status']!r}")

    budget = data.get("budget", {})
    if not isinstance(budget.get("max_gate_retries"), int):
        errors.append("budget.max_gate_retries must be an int")
    if not isinstance(budget.get("max_remediation_cycles"), int):
        errors.append("budget.max_remediation_cycles must be an int")

    cur = data.get("current_stage")
    if cur is None:
        errors.append("'current_stage' is required")
    elif cur not in STAGES:
        errors.append(f"current_stage {cur!r} is not one of {STAGES}")

    for field in ("concept", "target_dir"):
        if not isinstance(data.get(field), str):
            errors.append(f"{field!r} must be a string (may be empty in the template)")

    flags = data.get("flags")
    if not isinstance(flags, list):
        errors.append("'flags' must be an array")
    else:
        for i, flag in enumerate(flags):
            if not isinstance(flag, dict):
                errors.append(f"flags[{i}] must be an object")
                continue
            for key in ("id", "stage", "issue", "severity"):
                if key not in flag:
                    errors.append(f"flags[{i}] missing key {key!r}")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python validate_run_state.py <run-state.json>")
        return 2
    errors = validate(sys.argv[1])
    if errors:
        for e in errors:
            print(f"INVALID: {e}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
