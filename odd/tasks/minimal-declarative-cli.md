# Minimal declarative CLI reference application (issue #2)

Objective: smallest runnable Lab demonstrating the canonical declarative Coconsole command (Stage 03 only).
Branch: `feat/minimal-declarative-cli` (stacked on `chore/establish-repo-conventions-validation`, PR #12).
Delivery: single work-unit commit; PR strategy decided at publish time (stacked on #12 until it merges).
Test runner: `cargo test` inside `labs/minimal-cli/`; repo validation via `scripts/validate-labs.py`.

## Specs

- S1 (Goal): "Provide the smallest independently runnable application that demonstrates the canonical way to compose and execute a declarative Coconsole command."
- S2 (Scope): "Create a standalone example with a root command or one simple command, representative positional input and a flag where supported, and concise usage documentation."
- S3 (Acceptance): "The application builds against the supported Coconsole revision; its command can be invoked from the terminal; help and invalid-input behavior are demonstrated; all application command declarations use the public declarative API; README identifies Stage 03 as the minimum framework stage."
- S4 (Stages): "**Minimum:** Stage 03 — Declarative Commands & Parsing. **Target:** Stage 03. No later stage is required."
- S5 (Non-goals): "Adding persistence, complex services, interactive prompts, or application-specific abstractions."
- S6 (Constraints): "Keep the example intentionally small and avoid features not yet available in the framework."
- S7 (Dependencies): "Blocked by: #1 for the repository structure and application metadata convention. Blocks: #3–#10 as the canonical minimal composition example."

Framework evidence (verified 2026-12-08): `coconsole` crate re-exports `command`, `Application`, `RootApplication`; canonical root shape is `Application::new(name).root(cmd::COMMAND)` with `#[command]` companions using `#[arg]`/`#[flag]` (see framework `crates/coconsole/tests/sync_execution.rs`). Remote `main` was `45b56f8d499e2060860248db9ddfa0e155d198319b08904b7093ee53bf3217f4` at scaffold time; the Lab now pins `32f1b855b7a2ac8c36f82fef76fec63ea4dc7d87b2b55b8b9a014bb2c3c2d1f5` via submodule + path dependency (`publish = false` upstream, no release; see L4/L6). Plan file still says "Status: planned" while the facade/tests exist — if building against the pinned revision exposes friction, file it in `ailuracollective/coconsole` per AGENTS.md instead of working around it.

## Tasks

- T1 (S1–S7, inline): Scaffold `labs/minimal-cli` (Cargo.toml pinned to supported Coconsole rev, `src/main.rs` single root `#[command]` with one positional + one flag, integration tests for invoke/help/invalid-input), `lab.toml` + README per repo convention. RED first (tests before `main.rs`), then GREEN; `cargo fmt`; repo validator passes. Done: `cargo test` 8 passed (4 original + 4 verifier probes), `python3 scripts/validate-labs.py` → `OK minimal-cli`, independent verifier PASS S1–S7. Commit: this work unit (`feat: add minimal declarative CLI reference application`).

## Log

- L1 (user, verbatim): "Ahora implementa la issue 2"
- L2: Issue #1 conventions are implemented in PR #12 (draft, unmerged); this work stacks on that branch. Route: direct inline (single understood work unit after API discovery); no Writer trigger reason.
- L3: Friction found building against the pinned revision: the Coconsole repository uses SHA-256 object format, which Cargo's libgit2 cannot fetch ("unknown remote object format 'sha256'"). Filed as ailuracollective/coconsole#251 with evidence; user decision: publishing is planned later, this case does not block #2. Lab workaround: scoped `.cargo/config.toml` with `net.git-fetch-with-cli = true`, documented in the Lab README. No framework API bypassed.
- L4: `net.git-fetch-with-cli` proved insufficient (comment on ailuracollective/coconsole#251): Cargo initializes its bare git DB as SHA-1, so fetch negotiation fails ("mismatched algorithms: client sha1; server sha256") even via system git, and `GIT_DEFAULT_OBJECT_FORMAT=sha256` does not change Cargo's init. Decision: consume Coconsole as a pinned submodule (`labs/minimal-cli/coconsole` @ 45b56f8) + path dependency; CI checkout now uses `submodules: true`. Superseded when Coconsole is published.
- L5: Independent verification PASS (S1–S7, no blockers). Its 4 durable probes (short flag, --version, unknown flag, extra positional) were added to `tests/cli.rs`; suite now 8 passed. Advisory fixed in same unit: root README Labs table. Framework renders returned String without trailing newline (pinned by tests).
- L6: User decision: install the new upstream version from GitHub now; the SHA-1/SHA-256 fetch error is accepted until Coconsole is published to crates.io in the future. Submodule bumped 45b56f8 → 32f1b85 (includes upstream fix ailuracollective/coconsole#254: native String returns now newline-terminated). Lab tests updated to the new rendering (8 passed); help descriptions still blank (ailuracollective/coconsole#253 open). Cargo.lock unchanged.
- L7: CI friction (this repository is also a SHA-256 object-format repo): actions/checkout failed three ways in sequence — protocol-v2 fetch of the PR merge SHA ("couldn't find remote ref"), fetch by branch ref after checkout's SHA-1 `git init` ("mismatched algorithms: client sha1; server sha256"), and submodule initialization with the same mismatch. Fixes in `.github/workflows/validate.yml`: pre-step `git config --global init.defaultObjectFormat sha256`, checkout by branch ref instead of merge SHA, and explicit `git submodule update --init --recursive` (clone honors remote format). Result: `Validate lab layout and commands` green end-to-end on PR #13. Tradeoff: CI tests the PR head commit, not the synthetic merge result.
