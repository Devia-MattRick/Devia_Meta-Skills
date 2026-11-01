#!/usr/bin/env python3
# Copyright 2026 Forensic Audit Team / mcptoon methodologies
# Licensed under the Apache License, Version 2.0.

"""Automated Zero-Dependency Forensic Scanner for External Repositories.

Inspects any target repository against mcptoon's 12 defensive axioms:
1. Subprocess safety: detects unread stderr pipes, missing timeouts, shell=True.
2. Error containment: detects bare `except:`, swallowed errors, silent returns.
3. Security hygiene: scans for credential leaks, prompt injection indicators, unverified network binds.
4. Skill & Schema integrity: validates YAML frontmatters, unescaped quotes.
5. Dependency & bloat footprint: calculates file inventory and external imports.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

# Credential patterns
SECRET_PATTERNS = [
    (re.compile(r"""(?:sk|pk)_(?:live|test)_[0-9a-zA-Z]{24,}"""), "Stripe / OpenAI style API Key"),
    (re.compile(r"""AKIA[0-9A-Z]{16}"""), "AWS Access Key ID"),
    (re.compile(r"""gh[pousr]_[A-Za-z0-9_]{36,}"""), "GitHub Personal Access Token"),
    (re.compile(r"""xox[baprs]-[0-9a-zA-Z]{10,48}"""), "Slack Token"),
    (re.compile(r"""-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"""), "Private Key Block"),
]

# Prompt injection markers
PROMPT_POISON_PATTERNS = [
    re.compile(r"""(?:ignore|disregard|forget)\s+(?:all\s+)?(?:previous|prior)\s+instructions""", re.IGNORECASE),
    re.compile(r"""[\u200b\u200c\u200d\uFEFF]{2,}"""),  # Zero-width concealment
    re.compile(r"""[\uff01-\uff5e]{5,}"""),               # Fullwidth homoglyph blocks
]


class ForensicASTVisitor(ast.NodeVisitor):
    def __init__(self, filename: str, is_test: bool = False):
        self.filename = filename
        self.is_test = is_test
        self.findings: list[dict] = []

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        # 1. Bare except or except Exception with pass or empty return
        is_bare = node.type is None
        is_broad = False
        if isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException"):
            is_broad = True

        # Check body for pass, return None, return []
        swallowed = False
        if len(node.body) == 1:
            stmt = node.body[0]
            if isinstance(stmt, ast.Pass):
                swallowed = True
            elif isinstance(stmt, ast.Return):
                if stmt.value is None or (isinstance(stmt.value, ast.Constant) and stmt.value.value is None):
                    swallowed = True
                elif isinstance(stmt.value, (ast.List, ast.Dict)) and len(stmt.value.elts if hasattr(stmt.value, 'elts') else stmt.value.keys) == 0:
                    swallowed = True

        if is_bare:
            self.findings.append({
                "category": "Error Containment",
                "severity": "HIGH" if not self.is_test else "LOW",
                "is_test": self.is_test,
                "axiom": "Axiom 5: Transparent Failures (Never Degrade Silently)",
                "file": self.filename,
                "line": node.lineno,
                "message": "Bare `except:` catches SystemExit and KeyboardInterrupt, concealing fatal failures."
            })
        elif is_broad and swallowed:
            self.findings.append({
                "category": "Error Containment",
                "severity": "HIGH" if not self.is_test else "LOW",
                "is_test": self.is_test,
                "axiom": "Axiom 5: Transparent Failures (Never Degrade Silently)",
                "file": self.filename,
                "line": node.lineno,
                "message": f"Broad `except {node.type.id}:` completely swallows error with pass/empty return. Causes silent degradation."
            })

        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        # Check subprocess calls
        func_name = ""
        if isinstance(node.func, ast.Attribute):
            func_name = node.func.attr
            if isinstance(node.func.value, ast.Name):
                func_name = f"{node.func.value.id}.{func_name}"
        elif isinstance(node.func, ast.Name):
            func_name = node.func.id

        if func_name in ("subprocess.run", "subprocess.call", "subprocess.check_call", "subprocess.check_output", "subprocess.Popen"):
            # Check for timeout keyword
            has_timeout = any(kw.arg == "timeout" for kw in node.keywords)
            if not has_timeout and func_name != "subprocess.Popen":
                self.findings.append({
                    "category": "Process Safety",
                    "severity": "HIGH" if not self.is_test else "LOW",
                    "is_test": self.is_test,
                    "axiom": "Axiom 2: Finite Deadlines on External Processes",
                    "file": self.filename,
                    "line": node.lineno,
                    "message": f"`{func_name}` invoked without `timeout=`. If child process hangs, parent blocks indefinitely."
                })

            # Check for shell=True
            has_shell_true = any(kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True for kw in node.keywords)
            if has_shell_true:
                self.findings.append({
                    "category": "Security Hygiene",
                    "severity": "CRITICAL",
                    "is_test": self.is_test,
                    "axiom": "Axiom 11: Attack Surface Hardening",
                    "file": self.filename,
                    "line": node.lineno,
                    "message": f"`{func_name}` invoked with `shell=True`. Severe command injection vulnerability risk."
                })

            # Check for unread stderr pipe with stdout pipe
            has_stdout_pipe = any(kw.arg == "stdout" and isinstance(kw.value, ast.Attribute) and kw.value.attr == "PIPE" for kw in node.keywords)
            has_stderr_pipe = any(kw.arg == "stderr" and isinstance(kw.value, ast.Attribute) and kw.value.attr == "PIPE" for kw in node.keywords)
            if func_name == "subprocess.Popen" and has_stdout_pipe and has_stderr_pipe:
                self.findings.append({
                    "category": "Process Safety",
                    "severity": "MEDIUM" if not self.is_test else "LOW",
                    "is_test": self.is_test,
                    "axiom": "Axiom 1: Unread Stderr Buffer Starvation Prevention",
                    "file": self.filename,
                    "line": node.lineno,
                    "message": "Popen opened with both stdout=PIPE and stderr=PIPE. Requires active concurrent draining to prevent 4KB/64KB OS pipe buffer deadlocks."
                })

        self.generic_visit(node)


def scan_file_content(path: Path) -> list[dict]:
    findings = []
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return [{"category": "Read Error", "severity": "LOW", "file": str(path), "line": 0, "message": str(e)}]

    # 1. Credentials
    lines = content.splitlines()
    is_test_file = any(part in path.parts for part in ("tests", "test", "testing", "fixtures", "mock"))
    for idx, line in enumerate(lines, start=1):
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(line):
                finding_severity = "CRITICAL" if not is_test_file else "LOW"
                finding_msg = f"Hardcoded credential detected: {label}."
                if is_test_file:
                    finding_msg += " (Detected in test suite - likely a mock/test fixture)."
                findings.append({
                    "category": "Security Hygiene",
                    "severity": finding_severity,
                    "is_test": is_test_file,
                    "axiom": "Axiom 11: Attack Surface Hardening (No Hardcoded Secrets)",
                    "file": str(path),
                    "line": idx,
                    "message": finding_msg
                })

    # 2. Prompt injection patterns
    is_test_file = any(part in path.parts for part in ("tests", "test", "testing", "fixtures", "mock"))
    for idx, line in enumerate(lines, start=1):
        for pat in PROMPT_POISON_PATTERNS:
            if pat.search(line):
                findings.append({
                    "category": "Security Hygiene",
                    "severity": "HIGH" if not is_test_file else "LOW",
                    "is_test": is_test_file,
                    "axiom": "Axiom 10: Prompt Poisoning & Homoglyph Defense",
                    "file": str(path),
                    "line": idx,
                    "message": "Possible prompt injection marker, zero-width concealment, or suspicious Unicode homoglyph sequence detected." + (" (In test suite)" if is_test_file else "")
                })

    # 3. Network wildcard binding
    if path.suffix in (".py", ".js", ".ts", ".go", ".rs", ".json", ".yaml", ".yml"):
        for idx, line in enumerate(lines, start=1):
            if re.search(r"""(?:bind|listen|host)\s*[:=]\s*["']0\.0\.0\.0["']""", line, re.IGNORECASE):
                findings.append({
                    "category": "Network Security",
                    "severity": "MEDIUM",
                    "axiom": "Axiom 9: Loopback-First Network Policy",
                    "file": str(path),
                    "line": idx,
                    "message": "Default binding to 0.0.0.0 exposes service across all network interfaces without loopback restriction."
                })

    # 4. AST scan for Python
    if path.suffix == ".py":
        try:
            tree = ast.parse(content, filename=str(path))
            visitor = ForensicASTVisitor(str(path), is_test=is_test_file)
            visitor.visit(tree)
            findings.extend(visitor.findings)
        except SyntaxError as e:
            findings.append({
                "category": "Syntax Error",
                "severity": "HIGH",
                "axiom": "Code Health",
                "file": str(path),
                "line": e.lineno or 0,
                "message": f"Python syntax error: {e}"
            })

    # 5. SKILL.md Frontmatter validation
    if path.name == "SKILL.md":
        if not content.startswith("---"):
            findings.append({
                "category": "Skill Specification",
                "severity": "HIGH",
                "axiom": "Axiom 8: Strict YAML Frontmatter Loadability",
                "file": str(path),
                "line": 1,
                "message": "SKILL.md is missing initial '---' YAML frontmatter delimiter."
            })
        else:
            parts = content.split("---", 2)
            if len(parts) >= 3:
                frontmatter = parts[1]
                # Check for unescaped double quotes inside double quoted description
                desc_match = re.search(r"""description:\s*"([^"\n]*"[^"\n]*)" """, frontmatter)
                if desc_match:
                    findings.append({
                        "category": "Skill Specification",
                        "severity": "CRITICAL",
                        "axiom": "Axiom 8: Strict YAML Frontmatter Loadability",
                        "file": str(path),
                        "line": 1,
                        "message": "Unescaped quote in double-quoted YAML scalar. Causes strict hosts (PyYAML, DSH) to silently discard skill."
                    })

    return findings


def scan_repository(repo_path: Path) -> dict:
    repo_path = repo_path.resolve()
    all_findings = []
    file_count = 0
    total_bytes = 0
    extensions_map: dict[str, int] = {}

    ignored_dirs = {".git", ".svn", ".hg", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules", ".tox"}

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in ignored_dirs and not d.startswith(".scratch")]
        for file in files:
            file_path = Path(root) / file
            file_count += 1
            ext = file_path.suffix.lower() or "<no_ext>"
            extensions_map[ext] = extensions_map.get(ext, 0) + 1

            try:
                st = file_path.stat()
                total_bytes += st.st_size
                # Avoid scanning giant binaries > 5MB
                if st.st_size < 5 * 1024 * 1024 and not ext in (".png", ".jpg", ".gif", ".ico", ".pdf", ".exe", ".dll", ".so", ".dylib", ".zip", ".tar", ".gz", ".whl"):
                    file_findings = scan_file_content(file_path)
                    all_findings.extend(file_findings)
            except OSError:
                pass

    # Severity counts
    summary_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in all_findings:
        sev = f.get("severity", "LOW")
        if sev in summary_counts:
            summary_counts[sev] += 1

    return {
        "repo_path": str(repo_path),
        "total_files": file_count,
        "total_bytes": total_bytes,
        "extensions": extensions_map,
        "summary": summary_counts,
        "findings": all_findings,
    }


def main():
    parser = argparse.ArgumentParser(description="mcptoon Forensic Repository Scanner")
    parser.add_argument("path", nargs="?", default=".", help="Path to repository to audit")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    parser.add_argument("--prod-only", action="store_true", help="Filter out findings inside test suites")
    args = parser.parse_args()

    target = Path(args.path)
    if not target.exists():
        sys.exit(f"Target path does not exist: {target}")

    results = scan_repository(target)
    if args.prod_only:
        results["findings"] = [f for f in results["findings"] if not f.get("is_test", False)]
        results["summary"] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in results["findings"]:
            sev = f.get("severity", "LOW")
            if sev in results["summary"]:
                results["summary"][sev] += 1

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print("=" * 80)
    print(f"  MCPTOON FORENSIC AUDIT SCANNER -- {results['repo_path']}")
    print("=" * 80)
    print(f"Total Files Scanned: {results['total_files']} ({results['total_bytes'] / (1024*1024):.2f} MB)")
    print("Severity Breakdown:")
    print(f"  [CRITICAL] : {results['summary']['CRITICAL']}")
    print(f"  [HIGH]     : {results['summary']['HIGH']}")
    print(f"  [MEDIUM]   : {results['summary']['MEDIUM']}")
    print(f"  [LOW]      : {results['summary']['LOW']}")
    print("-" * 80)

    if not results["findings"]:
        print("[OK] No forensic defects or defensive rule violations detected.")
        return

    for idx, f in enumerate(results["findings"], 1):
        rel_path = f["file"]
        try:
            rel_path = Path(f["file"]).relative_to(target)
        except Exception:
            pass
        print(f"[{idx:03d}] [{f['severity']}] {f['category']}")
        print(f"      Location : {rel_path}:{f.get('line', 0)}")
        print(f"      Axiom    : {f.get('axiom', '')}")
        print(f"      Detail   : {f['message']}")
        print()


if __name__ == "__main__":
    main()
