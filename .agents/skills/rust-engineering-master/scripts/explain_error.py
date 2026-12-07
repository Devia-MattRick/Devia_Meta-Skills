#!/usr/bin/env python3
"""
explain_error.py — Diagnóstico rápido de errores del compilador Rust (E0xxx).
Consulta primero el Dictionary of Pain en references/03-error-handling-robustness-diagnostics.md
y hace fallback determinista a `rustc --explain <CODE>`.
"""
import re
import subprocess
import sys
from pathlib import Path


def lookup_dictionary(error_code: str) -> str | None:
    ref_path = (
        Path(__file__).resolve().parent.parent
        / "references"
        / "03-error-handling-robustness-diagnostics.md"
    )
    if not ref_path.exists():
        return None
    text = ref_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"^- \*\*`{re.escape(error_code)}`:.*?(?=\n- \*\*`E\d+|\n### |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(0).strip() if match else None


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"E\d{4}", sys.argv[1].upper()):
        print("Uso: python explain_error.py <E0xxx>  (ej. python explain_error.py E0502)", file=sys.stderr)
        return 2

    code = sys.argv[1].upper()
    entry = lookup_dictionary(code)
    if entry:
        print(f"=== Dictionary of Pain ({code}) ===\n")
        print(entry)
        return 0

    print(f"No encontrado en Dictionary of Pain. Consultando `rustc --explain {code}`...\n")
    try:
        res = subprocess.run(
            ["rustc", "--explain", code],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            lines = res.stdout.splitlines()
            print("\n".join(lines[:40]))
            if len(lines) > 40:
                print(f"\n... ({len(lines) - 40} líneas adicionales omitidas; ejecuta `rustc --explain {code}` para ver completo)")
            return 0
        print(res.stderr.strip() or f"Error ejecutando rustc --explain {code}", file=sys.stderr)
        return res.returncode
    except FileNotFoundError:
        print("ERROR: `rustc` no está disponible en PATH.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
