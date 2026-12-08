"""Tests for scripts/validate-labs.py.

Run with: python3 -m unittest discover -s scripts -p "test_*.py" -v
"""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("validate-labs.py")
_spec = importlib.util.spec_from_file_location("validate_labs", SCRIPT)
validate_labs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_labs)

GOOD_README = """# Demo Lab

## Purpose

Demo purpose.

## Coconsole stages

Minimum: 03-declarative-commands-and-parsing. Target: 03-declarative-commands-and-parsing.

## Capabilities

Demo capability.

## Verification

Run the declared commands.
"""


def good_toml(**overrides):
    lines = [
        'name = "demo-lab"',
        'summary = "Demo lab"',
        'minimum_coconsole_stage = "03-declarative-commands-and-parsing"',
        'target_coconsole_stage = "03-declarative-commands-and-parsing"',
        "",
        "[verification]",
        "commands = ['true']",
    ]
    return "\n".join(lines) + "\n"


def make_lab(root, name="demo-lab", toml=None, readme=GOOD_README):
    lab = Path(root) / "labs" / name
    lab.mkdir(parents=True)
    (lab / "lab.toml").write_text(toml if toml is not None else good_toml())
    if readme is not None:
        (lab / "README.md").write_text(readme)
    return lab


class ValidateLabMetadata(unittest.TestCase):
    def test_valid_lab_has_no_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp)
            self.assertEqual(validate_labs.validate_lab(lab), [])

    def test_missing_labs_directory_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_labs.discover(Path(tmp)), [])

    def test_name_must_match_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, toml=good_toml().replace('"demo-lab"', '"other"'))
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("name" in e for e in errors), errors)

    def test_invalid_stage_format_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, toml=good_toml().replace(
                '"03-declarative-commands-and-parsing"', '"Stage 03"', 1))
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("minimum_coconsole_stage" in e for e in errors), errors)

    def test_omitted_stages_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            toml = "\n".join(
                line for line in good_toml().splitlines()
                if "coconsole_stage" not in line
            ) + "\n"
            lab = make_lab(tmp, toml=toml,
                           readme=GOOD_README.replace(
                               "03-declarative-commands-and-parsing", "none"))
            self.assertEqual(validate_labs.validate_lab(lab), [])

    def test_missing_verification_commands_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            toml = good_toml().replace("commands = ['true']", "commands = []")
            lab = make_lab(tmp, toml=toml)
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("verification" in e for e in errors), errors)

    def test_unknown_key_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, toml=good_toml() + "bogus = 1\n")
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("bogus" in e for e in errors), errors)

    def test_missing_readme_section_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, readme=GOOD_README.replace("## Capabilities", "## Features"))
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("Capabilities" in e for e in errors), errors)

    def test_stage_must_appear_in_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, readme=GOOD_README.replace(
                "03-declarative-commands-and-parsing", "some-stage"))
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("README" in e for e in errors), errors)

    def test_missing_readme_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, readme=None)
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("README.md" in e for e in errors), errors)


class RunCommands(unittest.TestCase):
    def test_commands_run_inside_lab_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp)
            cmd = f"{sys.executable} -c \"open('marker.txt','w').write('ok')\""
            results = validate_labs.run_commands(lab, [cmd])
            self.assertEqual(results, [])
            self.assertEqual((lab / "marker.txt").read_text(), "ok")

    def test_failing_command_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp)
            results = validate_labs.run_commands(lab, ["false"])
            self.assertEqual(len(results), 1)
            self.assertIn("false", results[0])


class Main(unittest.TestCase):
    def test_main_zero_labs_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_labs.main(["--root", tmp]), 0)

    def test_main_invalid_lab_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_lab(tmp, readme=None)
            self.assertEqual(validate_labs.main(["--root", tmp]), 1)


class VerifierProbes(unittest.TestCase):
    """Probes added from independent verification of issue #1."""

    def test_unknown_verification_key_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = make_lab(tmp, toml=good_toml() + "[verification.extra]\nx = 1\n")
            errors = validate_labs.validate_lab(lab)
            self.assertTrue(any("extra" in e for e in errors), errors)

    def test_main_failing_command_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_lab(tmp, toml=good_toml().replace(
                "commands = ['true']", "commands = ['false']"))
            self.assertEqual(validate_labs.main(["--root", tmp]), 1)

    def test_directory_without_manifest_not_discovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "labs" / "stray").mkdir(parents=True)
            self.assertEqual(validate_labs.discover(Path(tmp)), [])


if __name__ == "__main__":
    unittest.main()
