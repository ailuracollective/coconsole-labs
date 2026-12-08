# Contributing to Coconsole Labs

Coconsole Labs contains independent consumer applications used to exercise Coconsole's public API across the framework's development stages. These applications must expose real integration friction rather than conceal missing framework capabilities.

## Framework-first development and friction handling

Every development friction, missing capability, unexpected behavior, integration limitation, or workaround considered while building or maintaining a Lab MUST be checked against the authoritative Coconsole development plan before implementation proceeds.

1. Inspect the relevant stage and substage in the [Coconsole development plan](https://github.com/ailuracollective/coconsole/tree/main/plan), including its scope, acceptance criteria, dependencies, and linked issues.
2. If the finding is already planned, link the exact stage/substage and issue in the Lab's tracking issue or pull request. Respect its stated dependencies; do not open duplicate framework work.
3. If the finding is not planned, open a focused issue in [ailuracollective/coconsole](https://github.com/ailuracollective/coconsole/issues) before proceeding. Include observed behavior, expected behavior, a minimal reproduction or evidence, the affected Lab, and the missing framework outcome.
4. Treat an unplanned framework gap that blocks the current Lab as the highest-priority work in that development stream. Pause the dependent Lab work until the framework issue is resolved or an explicit project decision establishes a valid alternative. Do not silently defer the gap behind unrelated Lab features.
5. If the issue is planned but its acceptance criteria do not cover the observed friction, report the uncovered gap and request plan refinement rather than assuming it is included.

A Lab must never hide a framework deficiency by introducing a parallel manual command-registration API, manual service/factory registration, private framework access, or another workaround that contradicts the approved public contract. Application-level behavior may use ordinary consumer libraries, but framework capabilities must be exercised through Coconsole's supported public API.

## Issue and label conventions

All new issues MUST follow the organization issue contract in [ailuracollective/standards](https://github.com/ailuracollective/standards), especially the required Context, Goal, Scope, and Acceptance criteria sections; canonical title prefixes; type labels; one applicable complexity label; and one priority label. Label definitions are CLI-generated and must not be hand-authored or synchronized through a custom workflow. Generate the consolidated .github/labels.yml through the Ailura Standards CLI adoption process and reconcile remote labels with `ailura standards sync`.

Do not mark work ready merely because an issue exists. Use the repository's review/readiness workflow and apply `status:ready` only after scope, dependencies, acceptance criteria, priority, and complexity are verified. Do not use `ai:trigger` as a substitute for review.

## Lab-to-framework traceability

Each Lab must declare its minimum and target Coconsole stages and link the exact plan entries. When a Lab discovers a framework issue, link both sides: the Lab issue or PR must reference the Coconsole issue, and the Coconsole issue must identify the originating Lab. Keep framework implementation in the Coconsole repository and consumer-specific behavior in this repository.

## Adding a Lab

A Lab lives at `labs/<lab-name>/` and declares itself in `lab.toml` (name, summary, minimum/target Coconsole stage stems, and `[verification] commands`); its `README.md` must carry the Purpose, Coconsole stages, Capabilities, and Verification sections documented in the root README's "Lab metadata convention". Start from [`docs/lab-template/`](docs/lab-template/). CI discovers Labs by `lab.toml` and runs each Lab's verification commands inside its own directory — see "Validation" in the root README. `python3 scripts/validate-labs.py` runs the same check locally.
