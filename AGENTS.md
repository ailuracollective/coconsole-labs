# Coconsole Labs — contributor and agent instructions

This repository hosts independent consumer applications that exercise Coconsole's public API across the framework's development stages.

## Organization standards

Read [.ailura/agents/organization-conventions.md](.ailura/agents/organization-conventions.md) before changing repository files. The canonical issue/PR contract is [.ailura/standards/contract.toml](.ailura/standards/contract.toml); issue-writing guidance is [.ailura/standards/guides/issues.md](.ailura/standards/guides/issues.md). Use the issue and pull-request templates under .github/. The installed gate is [.github/workflows/policy.yml](.github/workflows/policy.yml).

## Repository scope

Each Lab is a separate consumer application. Keep application-specific code and dependencies isolated; do not turn this repository into a second implementation of Coconsole.

## Framework-first development

For every development friction, missing capability, unexpected behavior, integration limitation, or proposed workaround:

1. Inspect the authoritative Coconsole plan at https://github.com/ailuracollective/coconsole/tree/main/plan, including relevant stages, substages, acceptance criteria, dependencies, and linked issues.
2. If the friction is already planned, link the exact plan entry and issue; do not duplicate the framework work.
3. If it is not planned, open a focused issue in https://github.com/ailuracollective/coconsole/issues with reproduction/evidence, expected framework outcome, affected Lab, and originating Lab issue/PR.
4. An unplanned framework gap blocking a Lab is the highest-priority work in that development stream. Pause dependent Lab work until the framework issue is resolved or an explicit project decision authorizes a different path.
5. Never conceal a framework gap with manual command registration, manual service/factory registration, private framework access, or another workaround that contradicts Coconsole's approved declarative public API.

## Labels and issue readiness

Use only the canonical label families: type:, status:, complexity:, scope:, priority:, ai:, and release:. Do not hand-author a label manifest or a custom label-sync workflow. The local .github/labels.yml is the consolidated label manifest; generate/update it through the Ailura CLI Standards adoption workflow and synchronize remote labels with ailura standards sync. The CLI is the source of label reconciliation, not ad-hoc scripts.

Every issue follows the canonical template and title prefix. Triage starts at status:needs-review. Do not set status:ready until scope, dependencies, acceptance criteria, priority, and exactly one complexity label are verified. Priority and complexity are independent. ai: labels are owned by automation; do not use them as human status labels.

## Development and validation

Each Lab must document its purpose, minimum and target Coconsole stages, capabilities exercised, setup, and verification commands in its own README. Keep each Lab independently buildable and testable. Add repository-specific CI only when its actual commands and checks are known.
The Lab layout and metadata convention (`labs/<lab-name>/lab.toml`, stage fields as Coconsole plan file stems, required README sections) is defined in the root README; start new Labs from `docs/lab-template/`. Repository-level validation is `python3 scripts/validate-labs.py` (discovers `labs/*/lab.toml`, validates metadata and READMEs, runs each Lab's `[verification] commands` inside its own directory; `--skip-commands` for metadata only). The `Validate labs` workflow runs the validator tests plus this validation; zero Labs is a valid state until the first Lab lands.

## Completion requirements

- All issue and PR changes follow the installed Ailura templates and conventions.
- Every framework friction has been checked against the Coconsole plan and either linked to existing planned work or raised as a new framework issue.
- No Lab bypasses the supported public API to compensate for missing framework behavior.
- Each Lab's documented verification commands pass before its work is considered complete.
