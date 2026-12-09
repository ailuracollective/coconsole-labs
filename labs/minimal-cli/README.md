# minimal-cli

## Purpose

The smallest Lab: one runnable consumer application that shows the canonical way to compose and execute a declarative Coconsole command — a root `#[command]` with a positional argument and a flag, run through the public `Application` facade. It is the composition baseline for Labs #3–#10.

```shell
$ minimal-cli World
Hello, World!
$ minimal-cli --shout World
HELLO, WORLD!
$ minimal-cli --help
Usage: minimal-cli [OPTIONS] <name>
...
```

## Coconsole stages

- Minimum: `03-declarative-commands-and-parsing` — [Stage 03: Declarative Commands & Parsing](https://github.com/ailuracollective/coconsole/blob/main/plan/03-declarative-commands-and-parsing.md)
- Target: `03-declarative-commands-and-parsing`

No later stage is required. The framework is consumed at a pinned revision (see below); nothing outside the Stage 03 public API is used — no DI/services, persistence, runtime lifecycle, or interactive prompts.

### Supported revision and known friction

Coconsole is consumed through the `coconsole/` git submodule of this Lab, pinned at `32f1b855b7a2ac8c36f82fef76fec63ea4dc7d87b2b55b8b9a014bb2c3c2d1f5`, and referenced by path (`coconsole = { path = "coconsole/crates/coconsole" }`). A plain cargo git dependency does not work today: the Coconsole repository uses the SHA-256 git object format, while Cargo initializes its git database as SHA-1, so fetching fails with `mismatched algorithms: client sha1; server sha256` (even with `net.git-fetch-with-cli`). Tracked in [ailuracollective/coconsole#251](https://github.com/ailuracollective/coconsole/issues/251); publishing Coconsole later will supersede the submodule. No framework API is bypassed either way.

## Capabilities

- Declarative root command: `#[command]` companion selected with `Application::new("minimal-cli").root(greet::COMMAND)`.
- Positional argument: required `<name>` (`#[arg]`).
- Boolean flag: `--shout` / `-s` (`#[flag(short = 's')]`).
- Built-in `--help` and `--version`.
- Invalid input (e.g. missing `<name>`) exits with code 2 and a usage error; the handler never runs.

## Verification

Setup (once, after cloning this repository):

```shell
git submodule update --init labs/minimal-cli/coconsole
```

Commands (same list as `[verification] commands` in `lab.toml`; CI runs them from this directory):

```shell
cargo test --quiet
cargo run --quiet -- --help
```

The integration tests in `tests/cli.rs` drive the compiled binary: greeting output, `--shout` behavior, `--help` display, and invalid-input exit code 2.
