#!/usr/bin/env python3
"""sandbox_adapter.py — Zero-dependency Deterministic Execution Sandbox.

Implements the Tiered Data Plane of Programmatic Tool Calling (PTC):
1. Tier 1 (Hardened): Isolated WebAssembly (QuickJS WASM) with 64 MB heap limit,
   1 MB stack bound, and zero host syscalls (via scripts/wasm_runner.mjs).
2. Tier 0 (Portable Fallback): In-process restricted Python execution harness
   governed by ast_guard and safe_builtins.
3. Injects tool proxies routing method calls to MCP servers.
4. Concurrently records audit copies in ccr_store for oversized payloads (>1200 tokens).
5. Two-Phase Commit (2PC) Staging Context (.staging_*) with atomic commit and rollback hooks.

Pure Python standard library (zero external dependencies for Control Plane).
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any, Callable, NamedTuple, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ast_guard
import ccr_store
import sanitizer
import toon_codec


class ExecutionResult(NamedTuple):
    success: bool
    output: str
    ccr_handles: list[str]
    error: Optional[str]
    execution_ms: float
    runtime: str = "cpython-safe-ast"
    staged_files: list[str] = []

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "output": self.output,
            "ccr_handles": self.ccr_handles,
            "error": self.error,
            "execution_ms": round(self.execution_ms, 2),
            "runtime": self.runtime,
            "staged_files": self.staged_files,
        }


class StagingContext:
    """Two-Phase Commit (2PC) Staging Context isolating disk mutations with Anti-TOCTOU confinement."""

    def __init__(self, execution_id: Optional[str] = None):
        self.execution_id = execution_id or f"exec_{int(time.time() * 1000)}"
        self.staging_dir = Path(tempfile.gettempdir()) / f".staging_{self.execution_id}"
        self.staged_files: list[Path] = []
        self._committed = False

    def __enter__(self) -> StagingContext:
        self.staging_dir.mkdir(parents=True, exist_ok=True)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type is not None or not self._committed:
            self.rollback()

    def stage_file(self, relative_name: str, content: str | bytes) -> Path:
        if "\0" in relative_name:
            raise PermissionError("Null byte injection detected in staging path.")

        # Confinement check 1: normalize and reject parent traversal (Anti-TOCTOU)
        norm = os.path.normpath(relative_name)
        if os.path.isabs(norm) or norm.startswith("..") or (".." + os.sep) in norm:
            raise PermissionError(f"Path traversal escape detected: '{relative_name}'")

        target = (self.staging_dir / norm).resolve()
        staging_abs = self.staging_dir.resolve()

        # Confinement check 2: lexical enclosure within staging root
        try:
            target.relative_to(staging_abs)
        except ValueError:
            raise PermissionError(f"Target path escapes staging directory: '{relative_name}'")

        # Confinement check 3: symlink rejection
        if target.is_symlink() or os.path.islink(target):
            raise PermissionError("Symbolic links are strictly prohibited inside staging context.")

        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            target.write_text(content, encoding="utf-8")
        else:
            target.write_bytes(content)
        self.staged_files.append(target)
        return target

    def commit(self, destination_dir: Path) -> list[str]:
        dest_abs = destination_dir.resolve()
        if dest_abs.is_symlink() or os.path.islink(dest_abs):
            raise PermissionError("Destination directory cannot be a symbolic link.")

        dest_abs.mkdir(parents=True, exist_ok=True)
        promoted: list[str] = []

        staging_abs = self.staging_dir.resolve()
        for staged in self.staged_files:
            if staged.is_symlink() or os.path.islink(staged):
                raise PermissionError(f"Refusing to commit symbolic link: '{staged}'")

            rel = staged.relative_to(staging_abs)
            dest = (dest_abs / rel).resolve()

            # Verify destination stays strictly inside destination directory
            try:
                dest.relative_to(dest_abs)
            except ValueError:
                raise PermissionError(f"Committed file escapes destination directory: '{dest}'")

            if dest.is_symlink() or os.path.islink(dest):
                raise PermissionError(f"Destination target is a symbolic link: '{dest}'")

            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(staged), str(dest))
            promoted.append(str(dest))

        self._committed = True
        self.cleanup()
        return promoted

    def rollback(self) -> None:
        """Purge all staged files without touching destination files."""
        self.cleanup()

    def cleanup(self) -> None:
        if self.staging_dir.exists():
            shutil.rmtree(self.staging_dir, ignore_errors=True)


class ToolProxy:
    """Dynamic Proxy intercepting calls from the sandbox and dispatching to MCP."""

    def __init__(self, name: str, dispatcher: Callable[[str, dict[str, Any]], Any], ccr_collector: list[str]):
        self._name = name
        self._dispatcher = dispatcher
        self._ccr_collector = ccr_collector

    def __getattr__(self, method: str) -> Callable[..., Any]:
        def call_proxy(**kwargs: Any) -> Any:
            full_name = f"{self._name}.{method}" if self._name else method
            result = self._dispatcher(full_name, kwargs)

            # Check if output is huge; if so, trigger CCR background audit
            serialized = json.dumps(result, ensure_ascii=False) if isinstance(result, (dict, list)) else str(result)
            est_tokens = toon_codec.estimate_tokens(serialized)

            if est_tokens > 1200 or len(serialized) > 4000:
                outcome = ccr_store.store_ex("sandbox", full_name, result)
                if outcome.handle:
                    self._ccr_collector.append(outcome.handle)

            return result

        return call_proxy


class SandboxRuntime:
    """Safe execution sandbox managing memory, timeouts, pre-flight AST checks, and safe builtins."""

    def __init__(
        self,
        tools_dispatcher: Optional[Callable[[str, dict[str, Any]], Any]] = None,
        prefer_wasm: bool = True,
        strict_multi_tenant: bool = False,
        tool_contracts: Optional[dict[str, dict[str, Any]]] = None,
    ):
        self.tools_dispatcher = tools_dispatcher or (lambda name, args: {"status": "mock", "name": name, "args": args})
        self.prefer_wasm = prefer_wasm
        self.strict_multi_tenant = strict_multi_tenant
        self.tool_contracts = tool_contracts or {}
        self._wasm_available = self._check_wasm_runtime()

    @staticmethod
    def _truncate_output(raw_output: str, output_token_limit: int) -> str:
        """Enforces unified hard output ceiling across Tier 1 WASM and Tier 0 Python."""
        if not raw_output:
            return ""
        est_tokens = toon_codec.estimate_tokens(raw_output)
        if est_tokens > output_token_limit:
            max_chars = max(256, output_token_limit * 4)
            return f"{raw_output[:max_chars]}\n... [Output truncated to {output_token_limit} tokens]\n--- TRUNCATED ---"
        return raw_output

    def _check_wasm_runtime(self) -> bool:
        runner_path = SCRIPT_DIR / "wasm_runner.mjs"
        if not runner_path.exists():
            return False
        node_bin = shutil.which("node")
        if not node_bin:
            return False
        try:
            cmd = [node_bin, "--version"]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=2)
            return res.returncode == 0
        except (subprocess.SubprocessError, OSError):
            return False

    def detect_language(self, code: str) -> str:
        """Determines whether code is JavaScript/TypeScript or Python."""
        py_patterns = [
            r"^\s*def\s+\w+\(",
            r"^\s*import\s+\w+",
            r"^\s*from\s+\w+\s+import",
            r"^\s*elif\s+",
            r"print\(f[\"']",
            r"for\s+\w+\s+in\s+range\(",
            r"#\s*",
        ]
        js_patterns = [
            r"\bconst\s+\w+",
            r"\blet\s+\w+",
            r"\bvar\s+\w+",
            r"\bfunction\s+\w+",
            r"=>",
            r"console\.log\(",
            r"===|!==",
        ]

        js_score = sum(1 for p in js_patterns if re.search(p, code, re.MULTILINE))
        py_score = sum(1 for p in py_patterns if re.search(p, code, re.MULTILINE))

        if js_score > py_score:
            return "javascript"
        return "python"

    def run_script(
        self,
        code: str,
        timeout_sec: float = 5.0,
        output_token_limit: int = 4000,
        runtime_mode: str = "auto",  # auto, wasm, python
        strict_multi_tenant: Optional[bool] = None,
        enforce_hitl_veto: bool = False,
    ) -> ExecutionResult:
        lang = self.detect_language(code)
        use_wasm = False

        if runtime_mode == "wasm":
            use_wasm = True
        elif runtime_mode == "python":
            use_wasm = False
        elif runtime_mode == "auto":
            if lang == "javascript" and self._wasm_available:
                use_wasm = True

        target_lang = "javascript" if (use_wasm and self._wasm_available) else "python"
        target_runtime = "quickjs-wasm" if target_lang == "javascript" else "cpython-safe-ast"

        # Unified Pre-Flight AST / Lexical Inspection BEFORE branching to Tier 1 or Tier 0
        start_time = time.perf_counter()
        audit = ast_guard.inspect_code(
            code,
            tool_contracts=self.tool_contracts,
            fail_closed=enforce_hitl_veto,
            language=target_lang,
        )
        if not audit.allowed:
            elapsed = (time.perf_counter() - start_time) * 1000
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=f"Security Veto: {'; '.join(audit.violations)}",
                execution_ms=elapsed,
                runtime=target_runtime,
            )

        if enforce_hitl_veto and audit.requires_approval:
            elapsed = (time.perf_counter() - start_time) * 1000
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=f"HITL Approval Required: {'; '.join(audit.approvals_needed)}",
                execution_ms=elapsed,
                runtime=target_runtime,
            )

        is_multi_tenant = self.strict_multi_tenant if strict_multi_tenant is None else strict_multi_tenant
        if target_lang == "python" and is_multi_tenant:
            elapsed = (time.perf_counter() - start_time) * 1000
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=(
                    "Security Veto: Tier 0 in-process CPython fallback is restricted to single-tenant local execution. "
                    "Use Tier 1 WASM, Monty, or container+MicroVM isolation for multi-tenant workloads."
                ),
                execution_ms=elapsed,
                runtime="cpython-safe-ast",
            )

        if target_lang == "javascript":
            return self._run_wasm(code, timeout_sec, output_token_limit)
        return self._run_python(code, timeout_sec, output_token_limit)

    def _run_wasm(self, code: str, timeout_sec: float, output_token_limit: int) -> ExecutionResult:
        """Executes JavaScript/TypeScript inside Tier 1 QuickJS WebAssembly Sandbox."""
        runner_path = SCRIPT_DIR / "wasm_runner.mjs"
        timeout_ms = int(timeout_sec * 1000)
        max_output_chars = max(256, output_token_limit * 4)
        node_bin = shutil.which("node") or "node"

        cmd = [
            node_bin,
            str(runner_path),
            "--timeout",
            str(timeout_ms),
            "--max-output-chars",
            str(max_output_chars),
        ]
        try:
            proc = subprocess.run(
                cmd,
                input=code,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec + 2.0,
            )

            raw_stdout = proc.stdout.strip()
            if not raw_stdout:
                return ExecutionResult(
                    success=False,
                    output="",
                    ccr_handles=[],
                    error=proc.stderr.strip() or "Empty output from WASM runner",
                    execution_ms=timeout_ms,
                    runtime="quickjs-wasm",
                )

            try:
                data = json.loads(raw_stdout)
                bounded_output = self._truncate_output(data.get("output", ""), output_token_limit)
                return ExecutionResult(
                    success=data.get("success", False),
                    output=bounded_output,
                    ccr_handles=[],
                    error=data.get("error"),
                    execution_ms=data.get("execution_ms", 0.0),
                    runtime="quickjs-wasm",
                    staged_files=[],
                )
            except json.JSONDecodeError:
                return ExecutionResult(
                    success=proc.returncode == 0,
                    output=self._truncate_output(raw_stdout, output_token_limit),
                    ccr_handles=[],
                    error=proc.stderr.strip() if proc.returncode != 0 else None,
                    execution_ms=0.0,
                    runtime="quickjs-wasm",
                )

        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=f"WASM sandbox execution timed out after {timeout_sec}s",
                execution_ms=timeout_sec * 1000,
                runtime="quickjs-wasm",
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=f"WASM runner failure: {e}",
                execution_ms=0.0,
                runtime="quickjs-wasm",
            )

    def _run_python(self, code: str, timeout_sec: float, output_token_limit: int) -> ExecutionResult:
        """Executes Python inside Tier 0 Single-Tenant In-Process Safe AST Sandbox."""
        start_time = time.perf_counter()

        # Defense-in-depth re-check if _run_python is invoked directly
        audit = ast_guard.inspect_code(code, tool_contracts=self.tool_contracts, language="python")
        if not audit.allowed:
            elapsed = (time.perf_counter() - start_time) * 1000
            return ExecutionResult(
                success=False,
                output="",
                ccr_handles=[],
                error=f"Security Veto: {'; '.join(audit.violations)}",
                execution_ms=elapsed,
                runtime="cpython-safe-ast",
            )

        ccr_handles: list[str] = []

        safe_builtins = {
            "abs": abs,
            "all": all,
            "any": any,
            "bool": bool,
            "dict": dict,
            "enumerate": enumerate,
            "filter": filter,
            "float": float,
            "int": int,
            "isinstance": isinstance,
            "len": len,
            "list": list,
            "map": map,
            "max": max,
            "min": min,
            "print": print,
            "range": range,
            "round": round,
            "set": set,
            "sorted": sorted,
            "str": str,
            "sum": sum,
            "tuple": tuple,
            "zip": zip,
            "json": json,
        }

        proxy_root = ToolProxy("", self.tools_dispatcher, ccr_handles)
        staging = StagingContext()
        sandbox_globals: dict[str, Any] = {
            "__builtins__": safe_builtins,
            "tools": proxy_root,
            "api": proxy_root,
            "json": json,
            "toon": toon_codec,
            "sanitize": sanitizer.sanitize_text,
            "wrap_provenance": sanitizer.wrap_context_provenance,
            "mint_mrtr_state": ast_guard.mint_signed_request_state,
            "verify_mrtr_state": ast_guard.verify_and_consume_request_state,
            "stage_file": staging.stage_file,
        }

        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        deadline = time.perf_counter() + max(0.05, timeout_sec)

        def _wall_clock_trace(frame: Any, event: str, arg: Any) -> Any:
            if time.perf_counter() > deadline:
                raise TimeoutError(f"Tier 0 Python sandbox exceeded wall-clock timeout ({timeout_sec}s)")
            return _wall_clock_trace

        prev_trace = sys.gettrace()
        with staging:
            try:
                compiled = compile(code, "<sandbox>", "exec")
                sys.settrace(_wall_clock_trace)
                try:
                    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                        exec(compiled, sandbox_globals)
                finally:
                    sys.settrace(prev_trace)

                elapsed = (time.perf_counter() - start_time) * 1000
                bounded_output = self._truncate_output(stdout_buf.getvalue(), output_token_limit)

                return ExecutionResult(
                    success=True,
                    output=bounded_output,
                    ccr_handles=ccr_handles,
                    error=None,
                    execution_ms=elapsed,
                    runtime="cpython-safe-ast",
                    staged_files=[str(f) for f in staging.staged_files],
                )

            except Exception as e:
                elapsed = (time.perf_counter() - start_time) * 1000
                err_msg = f"{type(e).__name__}: {e}\n{traceback.format_exc(limit=2)}"
                return ExecutionResult(
                    success=False,
                    output=self._truncate_output(stdout_buf.getvalue(), output_token_limit),
                    ccr_handles=ccr_handles,
                    error=err_msg,
                    execution_ms=elapsed,
                    runtime="cpython-safe-ast",
                    staged_files=[],
                )


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency Tiered Programmatic Sandbox Runner.")
    parser.add_argument("code", help="Script code or file path")
    parser.add_argument("--timeout", type=float, default=5.0, help="CPU deadline timeout in seconds")
    parser.add_argument("--runtime", choices=["auto", "wasm", "python"], default="auto", help="Execution tier")
    parser.add_argument("--json", action="store_true", help="Output JSON result")

    args = parser.parse_args()

    content = args.code
    if os.path.exists(content):
        content = Path(content).read_text(encoding="utf-8")

    runtime = SandboxRuntime()
    result = runtime.run_script(content, timeout_sec=args.timeout, runtime_mode=args.runtime)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
        return 0 if result.success else 1

    print("==================================================")
    print("           SANDBOX EXECUTION REPORT               ")
    print("==================================================")
    print(f"Status:       {'SUCCESS' if result.success else 'FAILED'}")
    print(f"Runtime:      {result.runtime}")
    print(f"Latency:      {result.execution_ms:.2f} ms")
    if result.ccr_handles:
        print(f"CCR Audited:  {len(result.ccr_handles)} handles ({', '.join(result.ccr_handles)})")
    if result.staged_files:
        print(f"Staged 2PC:   {len(result.staged_files)} files")

    if result.output:
        print("\n[STDOUT OUTPUT]")
        print(result.output.strip())

    if result.error:
        print("\n[EXECUTION ERROR]")
        print(result.error.strip())

    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
