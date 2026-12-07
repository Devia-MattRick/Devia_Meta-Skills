#!/usr/bin/env python3
"""
rust_audit_gate.py — Quality Gate local de ingeniería y seguridad para proyectos Rust.
Ejecuta controles de formato, Clippy, tests (nextest/cargo test), supply chain (cargo-deny/audit)
y escaneo estático de patrones prohibidos (`unwrap()` en src/, `unsafe` sin `// SAFETY:`, `ring` en Cargo.lock).
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run_cmd(label: str, cmd: list[str], cwd: Path) -> bool:
    print(f"\n[GATE] {label}: {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=cwd, check=False)
    ok = res.returncode == 0
    print(f"  -> {'PASS' if ok else 'FAIL'} (exit={res.returncode})")
    return ok


def static_scan(root: Path) -> list[str]:
    findings: list[str] = []
    for rs_file in root.rglob("*.rs"):
        if "target" in rs_file.parts or "tests" in rs_file.parts:
            continue
        lines = rs_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        in_test_mod = False
        for idx, line in enumerate(lines, start=1):
            if "#[cfg(test)]" in line:
                in_test_mod = True
            if in_test_mod:
                continue
            if ".unwrap()" in line and not line.strip().startswith("//"):
                findings.append(f"[unwrap_used] {rs_file.relative_to(root)}:{idx}: {line.strip()}")
            if re.search(r"\bunsafe\s*\{", line):
                prev = lines[idx - 2] if idx >= 2 else ""
                if "SAFETY:" not in prev and "SAFETY:" not in line:
                    findings.append(f"[undocumented_unsafe] {rs_file.relative_to(root)}:{idx}: falta comentario `// SAFETY:`")

    lock_file = root / "Cargo.lock"
    if lock_file.exists():
        lock_text = lock_file.read_text(encoding="utf-8", errors="ignore")
        if 'name = "ring"' in lock_text:
            findings.append("[deprecated_crypto] Cargo.lock contiene `ring` (deprecado en rustls 0.23.48; evaluar migración a `aws-lc-rs`).")

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Quality Gate local para repositorios Rust.")
    parser.add_argument("path", nargs="?", default=".", help="Ruta raíz del proyecto/workspace Rust.")
    parser.add_argument("--skip-tests", action="store_true", help="Omitir ejecución de tests.")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not (root / "Cargo.toml").exists():
        print(f"ERROR: No se encontró Cargo.toml en {root}", file=sys.stderr)
        return 2

    all_ok = True
    all_ok &= run_cmd("Formato (rustfmt)", ["cargo", "fmt", "--all", "--", "--check"], root)
    all_ok &= run_cmd(
        "Linting (clippy)",
        ["cargo", "clippy", "--workspace", "--all-targets", "--all-features", "--", "-D", "warnings"],
        root,
    )

    if not args.skip_tests:
        if shutil.which("cargo-nextest"):
            all_ok &= run_cmd("Tests (cargo-nextest)", ["cargo", "nextest", "run", "--workspace"], root)
        else:
            all_ok &= run_cmd("Tests (cargo test)", ["cargo", "test", "--workspace"], root)

    if shutil.which("cargo-deny"):
        all_ok &= run_cmd("Supply Chain (cargo-deny)", ["cargo", "deny", "check"], root)
    elif shutil.which("cargo-audit"):
        all_ok &= run_cmd("Vulnerabilidades (cargo-audit)", ["cargo", "audit"], root)
    else:
        print("\n[INFO] Ni `cargo-deny` ni `cargo-audit` instalados; omitiendo chequeo de advisories.")

    print("\n[GATE] Escaneo estático SSOT (unwrap / unsafe / ring):")
    findings = static_scan(root)
    if findings:
        for f in findings:
            print(f"  ! {f}")
        all_ok = False
    else:
        print("  -> PASS (0 hallazgos)")

    print(f"\n=== RESULTADO FINAL: {'PASS' if all_ok else 'FAIL'} ===")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
