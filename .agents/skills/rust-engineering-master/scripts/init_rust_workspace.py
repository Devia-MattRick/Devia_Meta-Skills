#!/usr/bin/env python3
"""
init_rust_workspace.py — Scaffolding de proyecto/workspace Rust Edition 2024
con lints centralizados SSOT (`unsafe_code = "forbid"`, `unwrap_used = "deny"`, `pedantic`).
"""
import argparse
import sys
from pathlib import Path

WORKSPACE_CARGO_TOML = """[workspace]
resolver = "3"
members = ["crates/*"]

[workspace.package]
edition = "2024"
rust-version = "1.85"
version = "0.1.0"

[workspace.dependencies]
anyhow = "1"
serde = { version = "1", features = ["derive"] }
thiserror = "2"
tokio = { version = "1", features = ["full"] }
tracing = "0.1"
tracing-subscriber = { version = "0.3", features = ["env-filter", "json"] }

[workspace.lints.rust]
unsafe_code = "forbid"
ambiguous_negative_literals = "warn"
missing_debug_implementations = "warn"
redundant_imports = "warn"
redundant_lifetimes = "warn"
trivial_numeric_casts = "warn"
unused_lifetimes = "warn"

[workspace.lints.clippy]
pedantic = { level = "warn", priority = -1 }
unwrap_used = "deny"
expect_used = "warn"
indexing_slicing = "warn"
undocumented_unsafe_blocks = "deny"
cast_possible_truncation = "warn"
allow_attributes = "warn"
allow_attributes_without_reason = "warn"
large_futures = "warn"
todo = "warn"
"""

CORE_CARGO_TOML = """[package]
name = "{name}-core"
version.workspace = true
edition.workspace = true
rust-version.workspace = true

[dependencies]
thiserror.workspace = true
serde.workspace = true

[lints]
workspace = true
"""

CORE_LIB_RS = """//! Lógica de dominio pura (sin I/O ni efectos secundarios).

use thiserror::Error;

/// Errores de dominio del crate.
#[derive(Debug, Error)]
pub enum DomainError {
    /// Entrada inválida en frontera de dominio.
    #[error("entrada inválida: {0}")]
    InvalidInput(String),
}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Inicializa un workspace Rust Edition 2024 SSOT.")
    parser.add_argument("name", help="Nombre del proyecto (snake_case o kebab-case).")
    parser.add_argument("--dir", default=".", help="Directorio padre donde crear el proyecto.")
    args = parser.parse_args()

    root = Path(args.dir).resolve() / args.name
    if root.exists():
        print(f"ERROR: El directorio ya existe: {root}", file=sys.stderr)
        return 1

    core_src = root / "crates" / f"{args.name}-core" / "src"
    core_src.mkdir(parents=True, exist_ok=True)

    (root / "Cargo.toml").write_text(WORKSPACE_CARGO_TOML, encoding="utf-8")
    (root / "crates" / f"{args.name}-core" / "Cargo.toml").write_text(
        CORE_CARGO_TOML.format(name=args.name), encoding="utf-8"
    )
    (core_src / "lib.rs").write_text(CORE_LIB_RS, encoding="utf-8")

    print(f"Workspace Rust Edition 2024 inicializado en: {root}")
    print("Siguiente paso: cd al directorio y ejecuta `cargo check --workspace`")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
