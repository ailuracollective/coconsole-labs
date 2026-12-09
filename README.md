# Coconsole Labs

Independent consumer applications that exercise [Coconsole](https://github.com/ailuracollective/coconsole)'s public API across the framework's development stages. Each Lab is an integration probe: when using Coconsole hurts, that friction is reported back to the framework — never hidden behind an application-level workaround. See [CONTRIBUTING.md](CONTRIBUTING.md) for the mandatory framework-first process.

This repository is **not** a second implementation of Coconsole. Framework code lives in the Coconsole repository; only consumer applications and repository tooling live here.

## Labs

| Lab                                             | Coconsole stages                                 | Issue |
| ----------------------------------------------- | ------------------------------------------------ | ----- |
| [minimal-cli](labs/minimal-cli/README.md)       | `03-declarative-commands-and-parsing` (min = target) | [#2](https://github.com/ailuracollective/coconsole-labs/issues/2) |

## Repository layout

```text
labs/<lab-name>/        One independent consumer application per directory
docs/lab-template/      Copy-me template for a new Lab
scripts/                Repository tooling (Lab discovery and validation)
.github/workflows/      Contribution policy gate and Lab validation CI
.ailura/                Organization standards (issues, labels, conventions)
```

Each Lab is independently buildable and testable: it owns its dependencies, lockfiles, and build artifacts inside its own directory. Nothing under `labs/<lab-name>/` may be shared with, or depend on, another Lab.

## Lab metadata convention

Every Lab declares itself in `labs/<lab-name>/lab.toml`. CI discovers Labs by this file — a directory without one is not a Lab.

| Field                          | Required | Meaning                                                                 |
| ------------------------------ | -------- | ----------------------------------------------------------------------- |
| `name`                         | yes      | Kebab-case; must match the directory name.                              |
| `summary`                      | yes      | One-line description of the application.                                |
| `minimum_coconsole_stage`      | no       | Earliest Coconsole stage the Lab runs against (plan file stem, below). |
| `target_coconsole_stage`       | no       | Stage the complete Lab aims to exercise (plan file stem, below).       |
| `capabilities`                 | no       | List of Coconsole capabilities the Lab exercises.                       |
| `[verification] commands`      | yes      | Non-empty list of shell commands that build/test this Lab.              |

A stage value is the stem of a plan file in the Coconsole repository, without the `.md` suffix — for example `03-declarative-commands-and-parsing` names [`plan/03-declarative-commands-and-parsing.md`](https://github.com/ailuracollective/coconsole/blob/main/plan/03-declarative-commands-and-parsing.md). Omitting a stage field means the Lab requires no stage for that bound (only valid for repository-level work, not for applications).

Each Lab also carries a `README.md` with these sections, which CI checks: `## Purpose`, `## Coconsole stages` (repeating the declared minimum/target stems and linking the exact plan entries), `## Capabilities`, and `## Verification` (the same commands declared in `lab.toml`, documented for humans).

Unknown keys in `lab.toml` are rejected: extending the convention means updating `scripts/validate-labs.py` and this document in the same change.

## Adding a Lab

1. Copy `docs/lab-template/` to `labs/<lab-name>/` and rename/replace every placeholder.
2. Fill in `lab.toml`, including `[verification] commands` that really build and test the Lab from its own directory.
3. Write the Lab `README.md` sections described above.
4. Run the validator locally (below) until it passes.

## Validation

Repository-level validation discovers every `labs/*/lab.toml`, checks the metadata and README convention above, and then runs each Lab's verification commands **inside that Lab's directory**, so dependencies and build state stay isolated per Lab:

```shell
python3 scripts/validate-labs.py                  # metadata + run Lab commands
python3 scripts/validate-labs.py --skip-commands  # metadata only
python3 -m unittest discover -s scripts -p "test_*.py" -v  # validator tests
```

Zero Labs is a valid state: before the first Lab lands, the validator passes after reporting that no Labs were found. The `Validate labs` workflow (`.github/workflows/validate.yml`) runs the validator tests and this validation on every push to `main` and every pull request. The separate contribution-policy workflow enforces the organization issue/PR contract and does not build Lab code.

## Framework-first development

Every development friction — missing capability, unexpected behavior, integration limitation, proposed workaround — must be checked against the [Coconsole master plan](https://github.com/ailuracollective/coconsole/tree/main/plan) before work continues. Already planned: link the exact plan entry and issue, do not duplicate. Not planned: open a focused issue in [ailuracollective/coconsole](https://github.com/ailuracollective/coconsole/issues) with evidence and the originating Lab, and treat a blocking gap as the highest-priority work before dependent Lab work resumes. Labs must not compensate for framework gaps with manual command registration, manual factories, private framework access, or a parallel API. The full rules are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Issues and labels

Issues follow the organization contract in [`.ailura/standards/guides/issues.md`](.ailura/standards/guides/issues.md) and the templates under `.github/ISSUE_TEMPLATE/`. Labels use the canonical `type:`, `status:`, `complexity:`, `scope:`, `priority:`, `ai:`, and `release:` families defined in `.github/labels.yml`; no issue is marked `status:ready` until scope, dependencies, acceptance criteria, priority, and exactly one complexity label are verified.
