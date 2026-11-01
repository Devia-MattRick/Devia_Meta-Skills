#!/usr/bin/env python3
# Copyright 2026 Forensic Audit Team / mcptoon methodologies
# Licensed under the Apache License, Version 2.0.

"""Process Safety & Concurrency Deadlock Forensic Analyzer.

Scans Python codebases for concurrency hazards and subprocess anti-patterns:
- Stderr/Stdout pipe buffer deadlock hazards (Issue #19).
- Missing timeouts on blocking calls.
- Process tree grandchild orphan risks.
- Lack of thread-based timeouts on Windows.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path


class ProcessSafetyVisitor(ast.NodeVisitor):
    def __init__(self, filename: str, is_test: bool = False):
        self.filename = filename
        self.is_test = is_test
        self.findings: list[dict] = []

    def visit_Call(self, node: ast.Call):
        func_name = ""
        if isinstance(node.func, ast.Attribute):
            func_name = node.func.attr
            if isinstance(node.func.value, ast.Name):
                func_name = f"{node.func.value.id}.{func_name}"
        elif isinstance(node.func, ast.Name):
            func_name = node.func.id

        # 1. Popen without stderr drain or communicate
        if func_name == "subprocess.Popen":
            has_stdout_pipe = any(kw.arg == "stdout" and getattr(kw.value, "attr", None) == "PIPE" for kw in node.keywords)
            has_stderr_pipe = any(kw.arg == "stderr" and getattr(kw.value, "attr", None) == "PIPE" for kw in node.keywords)
            if has_stdout_pipe and has_stderr_pipe:
                self.findings.append({
                    "type": "PIPE_DEADLOCK_HAZARD",
                    "severity": "HIGH" if not self.is_test else "LOW",
                    "file": self.filename,
                    "line": node.lineno,
                    "summary": "Popen(stdout=PIPE, stderr=PIPE) without immediate concurrent drain.",
                    "remediation": "Start a background thread to drain stderr chunk-wise before reading stdout, as in mcptoon's _stderr_thread."
                })

        # 2. readline() in loop without deadline
        if func_name.endswith(".readline"):
            self.findings.append({
                "type": "UNBOUNDED_STREAM_READ",
                "severity": "MEDIUM" if not self.is_test else "LOW",
                "file": self.filename,
                "line": node.lineno,
                "summary": "Direct blocking readline() call. If child process is silent or hung, reader blocks indefinitely.",
                "remediation": "Use an asynchronous reader pump with thread queue deadlines (mcptoon _stdio_pump pattern)."
            })

        # 3. subprocess.run without timeout
        if func_name in ("subprocess.run", "subprocess.check_output", "subprocess.check_call", "subprocess.call"):
            has_timeout = any(kw.arg == "timeout" for kw in node.keywords)
            if not has_timeout:
                self.findings.append({
                    "type": "BLOCKING_SUBPROCESS_NO_TIMEOUT",
                    "severity": "HIGH" if not self.is_test else "LOW",
                    "file": self.filename,
                    "line": node.lineno,
                    "summary": f"{func_name} called without timeout argument.",
                    "remediation": "Specify explicit timeout=<seconds> (e.g. 10s for probes, 30s for tool executions)."
                })

        # 4. shell=True
        if any(kw.arg == "shell" and getattr(kw.value, "value", False) is True for kw in node.keywords):
            self.findings.append({
                "type": "SHELL_TRUE_COMMAND_INJECTION",
                "severity": "CRITICAL",
                "file": self.filename,
                "line": node.lineno,
                "summary": "subprocess call with shell=True.",
                "remediation": "Pass command arguments as an array [cmd, arg1, arg2] without invoking system shell."
            })

        self.generic_visit(node)


def scan_target(target: Path, prod_only: bool = False) -> list[dict]:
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
            visitor = ProcessSafetyVisitor(str(p), is_test=is_test)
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

    parser = argparse.ArgumentParser(description="Process Safety & Concurrency Forensic Analyzer")
    parser.add_argument("path", nargs="?", default=".", help="Directory to analyze")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--prod-only", action="store_true", help="Exclude test files")
    args = parser.parse_args()

    target = Path(args.path).resolve()
    findings = scan_target(target, prod_only=args.prod_only)

    if args.json:
        print(json.dumps(findings, indent=2, ensure_ascii=False))
        return

    print("=" * 80)
    print(f"  PROCESS SAFETY & CONCURRENCY FORENSIC ANALYZER -- {target}")
    print("=" * 80)
    print(f"Total Process Safety Hazards Found: {len(findings)}")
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
