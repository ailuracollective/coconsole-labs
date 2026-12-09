//! Minimal declarative Coconsole application (Stage 03).
//!
//! One root `#[command]` with a positional name and a `--shout` flag,
//! composed through the public `Application` facade.

use std::process::ExitCode;

use coconsole::{command, Application};

#[command]
fn greet(#[arg] name: String, #[flag(short = 's')] shout: bool) -> String {
    let greeting = format!("Hello, {name}!");
    if shout {
        greeting.to_uppercase()
    } else {
        greeting
    }
}

fn main() -> ExitCode {
    Application::new("minimal-cli")
        .version("0.1.0")
        .root(greet::COMMAND)
        .expect("minimal-cli command metadata is valid")
        .run()
}
