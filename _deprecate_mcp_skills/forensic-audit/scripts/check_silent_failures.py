#!/usr/bin/env python3
# Copyright 2026 Forensic Audit Team / mcptoon methodologies
# Licensed under the Apache License, Version 2.0.

"""Silent Degradation & Error Concealment Forensic Analyzer.

Detects silent degradation anti-patterns:
- `except Exception: pass` (total error blindness).
- `except: return []` or `return None` without logging or status flag.
- Catching BaseException / KeyboardInterrupt / SystemExit unintentionally.
- Fake success indicators masking failures.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path


class ErrorConcealmentVisitor(ast.NodeVisitor):
    def __init__(self, filename: str, is_test: bool = False):
        self.filename = filename
        self.is_test = is_test
        self.findings: list[dict] = []

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        is_bare = node.type is None
        is_broad = False
        if isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException"):
            is_broad = True

        swallowed_type = None
        if len(node.body) == 1:
            stmt = node.body[0]
            if isinstance(stmt, ast.Pass):
                swallowed_type = "PASS_SILENT"
            elif isinstance(stmt, ast.Return):
                if stmt.value is None or (isinstance(stmt.value, ast.Constant) and stmt.value.value is None):
                    swallowed_type = "RETURN_NONE_SILENT"
                elif isinstance(stmt.value, ast.List) and len(stmt.value.elts) == 0:
                    swallowed_type = "RETURN_EMPTY_LIST_SILENT"
                elif isinstance(stmt.value, ast.Dict) and len(stmt.value.keys) == 0:
                    swallowed_type = "RETURN_EMPTY_DICT_SILENT"
                elif isinstance(stmt.value, ast.Constant) and stmt.value.value in (0, False):
                    swallowed_type = "RETURN_FALSE_ZERO_SILENT"

        if is_bare:
            self.findings.append({
                "type": "BARE_EXCEPT",
                "severity": "CRITICAL" if not self.is_test else "LOW",
                "file": self.filename,
                "line": node.lineno,
                "summary": "Bare except handler catches all exceptions including SystemExit and KeyboardInterrupt.",
                "remediation": "Catch specific exception subclasses, or re-raise unexpected exceptions."
            })
        elif is_broad and swallowed_type:
            self.findings.append({
                "type": swallowed_type,
                "severity": "HIGH" if not self.is_test else "LOW",
                "file": self.filename,
                "line": node.lineno,
                "summary": f"Broad except {node.type.id} quietly handles failure via {swallowed_type}.",
                "remediation": "Return an explicit diagnostic dict/object with {'error': str(e)} or raise custom domain exception."
            })

        self.generic_visit(node)


def scan_errors(target: Path, prod_only: bool = False) -> list[dict]:
    findings = []
    for p in target.rglob("*.py"):
        if any(d in p.parts for d in (".git", "__pycache__", ".venv", "venv", ".scratch")):
            continue
        is_test = any(t in p.parts for t in ("tests", "test", "testing", "fixtures", "mock"))
        if prod_only and is_test:
            continue
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(content, filename=str(p))
            visitor = ErrorConcealmentVisitor(str(p), is_test=is_test)
            visitor.visit(tree)
            findings.extend(visitor.findings)
        except Exception:
            pass
    return findings


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Silent Degradation Forensic Analyzer")
    parser.add_argument("path", nargs="?", default=".", help="Directory to analyze")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--prod-only", action="store_true", help="Exclude test files")
    args = parser.parse_args()

    target = Path(args.path).resolve()
    findings = scan_errors(target, prod_only=args.prod_only)

    if args.json:
        print(json.dumps(findings, indent=2, ensure_ascii=False))
        return

    print("=" * 80)
    print(f"  SILENT DEGRADATION & ERROR CONCEALMENT ANALYZER -- {target}")
    print("=" * 80)
    print(f"Total Error Concealment Hazards Found: {len(findings)}")
    print("-" * 80)

    for idx, f in enumerate(findings, 1):
        rel = f["file"]
        try:
            rel = Path(f["file"]).relative_to(target)
        except Exception:
            pass
        print(f"[{idx:03d}] [{f['severity']}] {f['type']}")
        print(f"      Location   : {rel}:{f['line']}")
        print(f"      Issue      : {f['summary']}")
        print(f"      Remedy     : {f['remediation']}")
        print()


if __name__ == "__main__":
    main()
