//! End-to-end checks of the minimal-cli binary through its public terminal
//! interface: normal invocation, flag behavior, help, and invalid input.

use std::process::{Command, Output};

fn run(args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_minimal-cli"))
        .args(args)
        .output()
        .expect("binary runs")
}

#[test]
fn greets_positional_name() {
    let out = run(&["World"]);
    assert!(
        out.status.success(),
        "stderr: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    // The framework renders a returned String without a trailing newline.
    assert_eq!(String::from_utf8_lossy(&out.stdout), "Hello, World!");
}

#[test]
fn shout_flag_uppercases_greeting() {
    let out = run(&["--shout", "World"]);
    assert!(
        out.status.success(),
        "stderr: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    assert_eq!(String::from_utf8_lossy(&out.stdout), "HELLO, WORLD!");
}

#[test]
fn help_is_displayed() {
    let out = run(&["--help"]);
    assert!(
        out.status.success(),
        "stderr: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    let stdout = String::from_utf8_lossy(&out.stdout);
    assert!(stdout.contains("Usage"), "help output was:\n{stdout}");
}

#[test]
fn missing_positional_is_invalid_input() {
    let out = run(&[]);
    assert!(!out.status.success());
    assert_eq!(out.status.code(), Some(2));
}

#[test]
fn short_shout_flag_matches_long_flag() {
    let out = run(&["-s", "World"]);
    assert!(out.status.success());
    assert_eq!(String::from_utf8_lossy(&out.stdout), "HELLO, WORLD!");
}

#[test]
fn version_is_displayed() {
    let out = run(&["--version"]);
    assert!(out.status.success());
    assert!(String::from_utf8_lossy(&out.stdout).contains("minimal-cli 0.1.0"));
}

#[test]
fn unknown_flag_is_invalid_input() {
    let out = run(&["--bogus", "World"]);
    assert_eq!(out.status.code(), Some(2));
    assert!(String::from_utf8_lossy(&out.stderr).contains("unexpected argument '--bogus'"));
}

#[test]
fn extra_positional_is_invalid_input() {
    let out = run(&["World", "Extra"]);
    assert_eq!(out.status.code(), Some(2));
}
