#!/usr/bin/env python3
"""Discover and validate every Lab in this repository.

A Lab is a directory under labs/ containing a lab.toml metadata file.
This script validates the metadata and the Lab README, then runs each
Lab's declared verification commands inside that Lab's own directory,
so Labs never share dependencies or build state.

Usage:
    python3 scripts/validate-labs.py [--root DIR] [--skip-commands]

Zero Labs is a valid state (repository setup before the first Lab).
Exit code 0 means every discovered Lab passed; 1 means a failure.
"""

import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
STAGE_RE = re.compile(r"^[0-9]{2}-[a-z0-9]+(-[a-z0-9]+)*$")

TOP_LEVEL_KEYS = {
    "name",
    "summary",
    "minimum_coconsole_stage",
    "target_coconsole_stage",
    "capabilities",
    "verification",
}
VERIFICATION_KEYS = {"commands"}
REQUIRED_README_SECTIONS = ["Purpose", "Coconsole stages", "Capabilities", "Verification"]


def discover(root):
    """Return Lab directories (those containing lab.toml) under root/labs."""
    labs_dir = Path(root) / "labs"
    if not labs_dir.is_dir():
        return []
    return sorted(p.parent for p in labs_dir.glob("*/lab.toml"))


def load_metadata(lab_dir):
    """Parse lab.toml; return (data, error_message_or_None)."""
    path = Path(lab_dir) / "lab.toml"
    if not path.is_file():
        return None, f"missing lab.toml in {lab_dir}"
    try:
        with path.open("rb") as fh:
            return tomllib.load(fh), None
    except tomllib.TOMLDecodeError as exc:
        return None, f"invalid TOML in lab.toml: {exc}"


def check_stage(field, value, errors):
    if value is None:
        return
    if not isinstance(value, str) or not STAGE_RE.match(value):
        errors.append(
            f"{field} must be null or a Coconsole plan file stem "
            f"(e.g. \"03-declarative-commands-and-parsing\"), got {value!r}"
        )


def validate_lab(lab_dir):
    """Return a list of validation errors for one Lab ([] means valid)."""
    lab_dir = Path(lab_dir)
    errors = []
    data, error = load_metadata(lab_dir)
    if error:
        return [error]

    for key in sorted(set(data) - TOP_LEVEL_KEYS):
        errors.append(f"unknown top-level key in lab.toml: {key!r}")

    name = data.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name or ""):
        errors.append(f"name must be kebab-case, got {name!r}")
    elif name != lab_dir.name:
        errors.append(
            f"name {name!r} does not match directory name {lab_dir.name!r}"
        )

    summary = data.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append("summary must be a non-empty string")

    # Stage fields are optional: omitting one means no stage is required.
    for field in ("minimum_coconsole_stage", "target_coconsole_stage"):
        if field in data:
            check_stage(field, data[field], errors)

    capabilities = data.get("capabilities", [])
    if not isinstance(capabilities, list) or not all(
        isinstance(c, str) and c.strip() for c in capabilities
    ):
        errors.append("capabilities must be a list of non-empty strings")

    verification = data.get("verification")
    if not isinstance(verification, dict):
        errors.append("verification must be a table with a commands list")
    else:
        for key in sorted(set(verification) - VERIFICATION_KEYS):
            errors.append(f"unknown verification key in lab.toml: {key!r}")
        commands = verification.get("commands")
        if (
            not isinstance(commands, list)
            or not commands
            or not all(isinstance(c, str) and c.strip() for c in commands)
        ):
            errors.append("verification.commands must be a non-empty list of commands")

    readme_path = lab_dir / "README.md"
    if not readme_path.is_file():
        errors.append(f"missing README.md in {lab_dir}")
    else:
        readme = readme_path.read_text(encoding="utf-8")
        headings = {
            line.lstrip("#").strip().lower()
            for line in readme.splitlines()
            if line.startswith("##")
        }
        for section in REQUIRED_README_SECTIONS:
            if section.lower() not in headings:
                errors.append(
                    f"README.md is missing required section: ## {section}"
                )
        for field in ("minimum_coconsole_stage", "target_coconsole_stage"):
            stage = data.get(field)
            if isinstance(stage, str) and stage not in readme:
                errors.append(
                    f"{field} {stage!r} does not appear in README.md"
                )
    return errors


def declared_commands(lab_dir):
    data, error = load_metadata(Path(lab_dir))
    if error or not isinstance(data, dict):
        return []
    verification = data.get("verification") or {}
    return list(verification.get("commands") or [])


def run_commands(lab_dir, commands):
    """Run commands inside lab_dir; return a list of failure messages."""
    failures = []
    for command in commands:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=lab_dir,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
            detail = "; ".join(tail)
            failures.append(
                f"command failed ({command!r}): exit {proc.returncode} {detail}".strip()
            )
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    default_root = Path(__file__).resolve().parent.parent
    parser.add_argument("--root", default=str(default_root),
                        help="repository root containing labs/ (default: repo root)")
    parser.add_argument("--skip-commands", action="store_true",
                        help="validate metadata only; do not run verification commands")
    args = parser.parse_args(argv)

    root = Path(args.root)
    labs = discover(root)
    if not labs:
        print(f"No Labs found under {root / 'labs'}; nothing to validate.")
        return 0

    failed = False
    for lab_dir in labs:
        errors = validate_lab(lab_dir)
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL {lab_dir.name}: {error}")
            continue
        if args.skip_commands:
            print(f"OK {lab_dir.name} (metadata only)")
            continue
        failures = run_commands(lab_dir, declared_commands(lab_dir))
        if failures:
            failed = True
            for failure in failures:
                print(f"FAIL {lab_dir.name}: {failure}")
        else:
            print(f"OK {lab_dir.name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
