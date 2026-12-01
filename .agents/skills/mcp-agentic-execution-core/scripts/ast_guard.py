#!/usr/bin/env python3
"""ast_guard.py — Zero-dependency Pre-Flight AST Inspector, HITL Guard & MRTR Cryptographic State.

Performs static analysis on agent-generated code before execution and manages
Human-in-the-Loop Multi-Round-Trip Requests (MRTR, SEP-2322):
1. Vetoes prohibited primitives (eval, exec, compile, os, subprocess, fs escapes).
2. Detects dangerous dynamic metaprogramming (getattr, __subclasses__, __globals__).
3. Enforces Egress Zero-Trust by flagging private IP ranges (anti-SSRF RFC 1918).
4. Classifies mutative/destructive method invocations for Human-in-the-Loop (HITL) approval.
5. Issues and cryptographically verifies HMAC-SHA256 requestState tokens binding user,
   tool, and exact canonical argument hashes (ahash) with single-use replay protection.

Pure Python standard library (zero external dependencies).
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import hmac
import json
import os
import re
import sys
import time
from typing import Any, NamedTuple

PROHIBITED_BUILTINS = frozenset({
    "eval",
    "exec",
    "compile",
    "__import__",
    "breakpoint",
    "exit",
    "quit",
    "input",  # Mitigates Python 2/3 eval injection (VULN-SAST-010)
})

PROHIBITED_MODULES = frozenset({
    "os",
    "sys",
    "subprocess",
    "shutil",
    "socket",
    "ctypes",
    "signal",
    "threading",
    "multiprocessing",
    "importlib",
    "posix",
    "nt",
})

PROHIBITED_ATTRIBUTES = frozenset({
    "__subclasses__",
    "__bases__",
    "__globals__",
    "__code__",
    "__closure__",
    "__builtins__",
    "__class__",
    "__reduce__",
    "__reduce_ex__",
})

# Hardened mutative/destructive pattern (mitigates VULN-ARCH-006 verb evasion)
MUTATIVE_PATTERNS = re.compile(
    r"(?:^|[_.:])(delete|drop|remove|truncate|cancel|destroy|terminate|reboot|shutdown|transfer|purge|revoke|block|patch|kill|apply|run|post|put|overwrite|wipe|format|reset|modify|execute)(?:$|[_.:])",
    re.IGNORECASE,
)
DESTRUCTIVE_PATTERNS = MUTATIVE_PATTERNS  # Backward-compatibility alias

# Known safe read-only method prefixes for fail-closed policy evaluation
READ_ONLY_PREFIXES = frozenset({
    "get", "read", "list", "search", "describe", "inspect", "check",
    "estimate", "find", "query", "count", "verify", "fetch", "show", "view", "diff"
})

PRIVATE_IP_PATTERN = re.compile(
    r"\b(127\.\d+\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+|192\.168\.\d+\.\d+|169\.254\.\d+\.\d+|localhost)\b",
    re.IGNORECASE,
)

# MRTR Cryptographic Configuration
DEFAULT_MRTR_SECRET = os.environ.get("MCP_MRTR_SECRET", "agentic-core-mrtr-secret-canonical-32b").encode("utf-8")
DEFAULT_TTL_SECONDS = 300
_CONSUMED_NONCES: set[str] = set()


class AuditResult(NamedTuple):
    allowed: bool
    requires_approval: bool
    violations: list[str]
    approvals_needed: list[str]
    call_graph: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "allowed": self.allowed,
            "requires_approval": self.requires_approval,
            "violations": self.violations,
            "approvals_needed": self.approvals_needed,
            "call_graph": self.call_graph,
        }


class CodeVisitor(ast.NodeVisitor):
    def __init__(
        self,
        registered_tools: list[str] | None = None,
        tool_contracts: dict[str, dict[str, Any]] | None = None,
        fail_closed: bool = False,
    ):
        self.violations: list[str] = []
        self.approvals_needed: list[str] = []
        self.call_graph: list[str] = []
        self.registered_tools = frozenset(registered_tools or [])
        self.tool_contracts = tool_contracts or {}
        self.fail_closed = fail_closed

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            base_mod = alias.name.split(".")[0]
            if base_mod in PROHIBITED_MODULES:
                self.violations.append(f"Prohibited module import: '{alias.name}' at line {node.lineno}")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module:
            base_mod = node.module.split(".")[0]
            if base_mod in PROHIBITED_MODULES:
                self.violations.append(f"Prohibited from-import module: '{node.module}' at line {node.lineno}")
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id in PROHIBITED_BUILTINS:
            self.violations.append(f"Prohibited builtin invocation or reference: '{node.id}' at line {node.lineno}")
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr in PROHIBITED_ATTRIBUTES:
            self.violations.append(f"Prohibited reflective metaprogramming: '.{node.attr}' at line {node.lineno}")
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str):
            if PRIVATE_IP_PATTERN.search(node.value):
                self.violations.append(
                    f"Egress Zero-Trust violation (Anti-SSRF RFC 1918 private target '{node.value}') at line {node.lineno}"
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        call_name = ""
        if isinstance(node.func, ast.Name):
            call_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            call_name = f"{self._resolve_attr(node.func.value)}.{node.func.attr}"

        if call_name:
            self.call_graph.append(call_name)
            _classify_call(call_name, node.lineno, self.tool_contracts, self.fail_closed, self.approvals_needed)

        self.generic_visit(node)

    def _resolve_attr(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._resolve_attr(node.value)}.{node.attr}"
        return "<?>"


JS_PROHIBITED_IDENTIFIERS = frozenset({
    "eval",
    "Function",
    "WebAssembly",
    "__proto__",
    "__log",
    "require",
    "process",
    "child_process",
})

JS_PROHIBITED_CHAINS = (
    "Reflect.construct",
    "Object.setPrototypeOf",
    "Object.defineProperty",
    "globalThis.eval",
    "globalThis.Function",
    "globalThis.__log",
)


def _classify_call(
    call_name: str,
    lineno: int,
    tool_contracts: dict[str, dict[str, Any]],
    fail_closed: bool,
    approvals_needed: list[str],
) -> None:
    """Shared Contract-First + Mutative + Fail-Closed HITL classifier for Python & JS."""
    contract = tool_contracts.get(call_name)
    if contract:
        if (
            contract.get("is_mutating")
            or contract.get("requires_approval")
            or contract.get("risk_level") in ("HIGH", "CRITICAL")
            or contract.get("side_effects")
        ):
            approvals_needed.append(
                f"Contract-declared mutating operation: '{call_name}()' at line {lineno}"
            )
    elif MUTATIVE_PATTERNS.search(call_name):
        approvals_needed.append(
            f"Destructive/mutative operation detected: '{call_name}()' at line {lineno}"
        )
    elif fail_closed and (call_name.startswith("tools.") or call_name.startswith("api.")):
        method_part = call_name.split(".")[-1]
        if not any(method_part.lower().startswith(p) for p in READ_ONLY_PREFIXES):
            approvals_needed.append(
                f"Unverified external call requiring approval (Fail-Closed): '{call_name}()' at line {lineno}"
            )


def _scan_js_tokens(source_code: str) -> tuple[list[tuple[str, str, int]], list[tuple[str, int]]]:
    """Deterministic state-machine lexer for JS/TS extracting code tokens & string literals."""
    tokens: list[tuple[str, str, int]] = []  # (kind, value, line)
    strings: list[tuple[str, int]] = []
    i = 0
    n = len(source_code)
    line = 1

    while i < n:
        ch = source_code[i]
        if ch == "\n":
            line += 1
            i += 1
            continue
        if ch.isspace():
            i += 1
            continue
        # Line comment
        if ch == "/" and i + 1 < n and source_code[i + 1] == "/":
            end = source_code.find("\n", i)
            i = n if end == -1 else end
            continue
        # Block comment
        if ch == "/" and i + 1 < n and source_code[i + 1] == "*":
            end = source_code.find("*/", i + 2)
            if end == -1:
                break
            line += source_code[i:end + 2].count("\n")
            i = end + 2
            continue
        # String or template literal
        if ch in ("'", '"', "`"):
            quote = ch
            start_line = line
            i += 1
            buf: list[str] = []
            while i < n:
                c = source_code[i]
                if c == "\\" and i + 1 < n:
                    buf.append(source_code[i:i + 2])
                    if source_code[i + 1] == "\n":
                        line += 1
                    i += 2
                    continue
                if c == "\n":
                    line += 1
                if quote == "`" and c == "$" and i + 1 < n and source_code[i + 1] == "{":
                    # Recurse-scan template interpolation expression inside ${...}
                    i += 2
                    depth = 1
                    expr_start = i
                    while i < n and depth > 0:
                        if source_code[i] == "{":
                            depth += 1
                        elif source_code[i] == "}":
                            depth -= 1
                            if depth == 0:
                                break
                        elif source_code[i] == "\n":
                            line += 1
                        i += 1
                    sub_tokens, sub_strings = _scan_js_tokens(source_code[expr_start:i])
                    for kind, val, _ in sub_tokens:
                        tokens.append((kind, val, start_line))
                    for sval, _ in sub_strings:
                        strings.append((sval, start_line))
                    i += 1
                    continue
                if c == quote:
                    i += 1
                    break
                buf.append(c)
                i += 1
            strings.append(("".join(buf), start_line))
            tokens.append(("STR", "", start_line))
            continue
        # Identifier / keyword
        if ch.isalpha() or ch in ("_", "$"):
            start = i
            while i < n and (source_code[i].isalnum() or source_code[i] in ("_", "$")):
                i += 1
            tokens.append(("ID", source_code[start:i], line))
            continue
        # Punctuation
        tokens.append(("PUNCT", ch, line))
        i += 1

    return tokens, strings


def inspect_js_code(
    source_code: str,
    registered_tools: list[str] | None = None,
    tool_contracts: dict[str, dict[str, Any]] | None = None,
    fail_closed: bool = False,
) -> AuditResult:
    """Deterministic Pre-Flight Lexical/Call-Chain Inspector for Tier 1 JS/TS scripts."""
    _ = registered_tools
    contracts = tool_contracts or {}
    violations: list[str] = []
    approvals_needed: list[str] = []
    call_graph: list[str] = []

    tokens, strings = _scan_js_tokens(source_code)

    # 1. Anti-SSRF RFC 1918 check on all string/template literals
    for s_val, s_line in strings:
        if PRIVATE_IP_PATTERN.search(s_val):
            violations.append(
                f"Egress Zero-Trust violation (Anti-SSRF RFC 1918 private target '{s_val}') at line {s_line}"
            )

    # 2. Scan identifier chains, dynamic import(), constructor.constructor, and calls
    idx = 0
    t_len = len(tokens)
    while idx < t_len:
        kind, val, lineno = tokens[idx]
        if kind == "ID":
            # Build dotted chain (a.b.c)
            chain = [val]
            look = idx
            while look + 2 < t_len and tokens[look + 1][1] == "." and tokens[look + 2][0] == "ID":
                chain.append(tokens[look + 2][1])
                look += 2
            dotted = ".".join(chain)

            # Check prohibited identifiers (as root or standalone) and chains
            if val in JS_PROHIBITED_IDENTIFIERS:
                violations.append(f"Prohibited JS identifier/primitive: '{val}' at line {lineno}")
            elif any(dotted == ch or dotted.startswith(ch + ".") for ch in JS_PROHIBITED_CHAINS):
                violations.append(f"Prohibited JS reflective/prototype chain: '{dotted}' at line {lineno}")
            elif "constructor" in chain and len(chain) >= 2:
                violations.append(f"Prohibited JS prototype-chain escape: '{dotted}' at line {lineno}")
            elif val == "import" and look + 1 < t_len and tokens[look + 1][1] == "(":
                violations.append(f"Prohibited dynamic import() at line {lineno}")

            # Check call invocation: dotted(...)
            if look + 1 < t_len and tokens[look + 1][1] == "(":
                call_graph.append(dotted)
                _classify_call(dotted, lineno, contracts, fail_closed, approvals_needed)

            idx = look + 1
            continue
        idx += 1

    return AuditResult(
        allowed=len(violations) == 0,
        requires_approval=len(approvals_needed) > 0,
        violations=violations,
        approvals_needed=approvals_needed,
        call_graph=call_graph,
    )


def inspect_code(
    source_code: str,
    registered_tools: list[str] | None = None,
    tool_contracts: dict[str, dict[str, Any]] | None = None,
    fail_closed: bool = False,
    language: str = "auto",
) -> AuditResult:
    """Inspect Python or JS/TS source code for security violations and HITL checkpoints."""
    if language == "javascript":
        return inspect_js_code(
            source_code,
            registered_tools=registered_tools,
            tool_contracts=tool_contracts,
            fail_closed=fail_closed,
        )
    if language == "auto":
        js_markers = sum(
            1
            for p in (r"\bconst\s+\w+", r"\blet\s+\w+", r"=>", r"console\.log\(", r"===|!==", r"\bnew\s+Function\b")
            if re.search(p, source_code)
        )
        py_markers = sum(
            1
            for p in (r"^\s*def\s+\w+\(", r"^\s*import\s+\w+", r"^\s*from\s+\w+\s+import", r"^\s*elif\s+")
            if re.search(p, source_code, re.MULTILINE)
        )
        if js_markers > py_markers:
            return inspect_js_code(
                source_code,
                registered_tools=registered_tools,
                tool_contracts=tool_contracts,
                fail_closed=fail_closed,
            )

    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        return AuditResult(
            allowed=False,
            requires_approval=False,
            violations=[f"SyntaxError parsing code: {e}"],
            approvals_needed=[],
            call_graph=[],
        )

    visitor = CodeVisitor(
        registered_tools=registered_tools,
        tool_contracts=tool_contracts,
        fail_closed=fail_closed,
    )
    visitor.visit(tree)

    allowed = len(visitor.violations) == 0
    requires_approval = len(visitor.approvals_needed) > 0

    return AuditResult(
        allowed=allowed,
        requires_approval=requires_approval,
        violations=visitor.violations,
        approvals_needed=visitor.approvals_needed,
        call_graph=visitor.call_graph,
    )


# --- MRTR (SEP-2322) Cryptographic State & Single-Use Enforcement ---

def canonicalize_arguments(args: dict[str, Any]) -> str:
    """Serializes arguments in strict sorted deterministic JSON."""
    return json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_args_hash(args: dict[str, Any]) -> str:
    """Calculates SHA-256 digest of canonicalized arguments."""
    canonical = canonicalize_arguments(args)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def mint_signed_request_state(
    user_id: str,
    tool_name: str,
    args: dict[str, Any],
    nonce: str | None = None,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    secret: bytes | None = None,
) -> str:
    """Mints an HMAC-SHA256 requestState token binding user, tool, args hash, and expiration."""
    signing_secret = secret or DEFAULT_MRTR_SECRET
    issued_nonce = nonce or hashlib.sha256(os.urandom(16)).hexdigest()
    args_hash = compute_args_hash(args)

    payload = {
        "uid": user_id,
        "tool": tool_name,
        "ahash": args_hash,
        "nonce": issued_nonce,
        "exp": int(time.time()) + ttl_seconds,
    }
    raw_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    signature = hmac.new(signing_secret, raw_json.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{raw_json}|{signature}"


def verify_and_consume_request_state(
    token: str,
    expected_user_id: str,
    expected_tool: str,
    current_args: dict[str, Any],
    secret: bytes | None = None,
    nonce_store: set[str] | None = None,
) -> dict[str, Any]:
    """Validates signature, expiration, parameter immutability (ahash), and single-use invariant."""
    signing_secret = secret or DEFAULT_MRTR_SECRET
    store = nonce_store if nonce_store is not None else _CONSUMED_NONCES

    try:
        raw_json, signature = token.rsplit("|", 1)
    except ValueError as exc:
        raise PermissionError("Malformed requestState token structure.") from exc

    expected_sig = hmac.new(signing_secret, raw_json.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected_sig):
        raise PermissionError("Invalid cryptographic HMAC signature on requestState.")

    payload = json.loads(raw_json)

    # 1. Expiration check
    if int(time.time()) > payload.get("exp", 0):
        raise PermissionError("Human consent has expired. Please re-initiate the action.")

    # 2. Identity and Tool binding
    if payload.get("uid") != expected_user_id:
        raise PermissionError(f"User misbinding: expected '{expected_user_id}', token has '{payload.get('uid')}'.")
    if payload.get("tool") != expected_tool:
        raise PermissionError(f"Tool misbinding: expected '{expected_tool}', token has '{payload.get('tool')}'.")

    # 3. Argument immutability check
    current_hash = compute_args_hash(current_args)
    if payload.get("ahash") != current_hash:
        raise PermissionError("Parameter tampering detected: arguments were altered after human approval.")

    # 4. Single-Use enforcement (Anti-Replay)
    nonce = payload.get("nonce", "")
    if not nonce:
        raise PermissionError("Missing nonce in requestState token.")
    if nonce in store:
        raise PermissionError("Replay attack detected: this requestState token has already been consumed.")

    store.add(nonce)
    return payload


def create_input_required_result(
    req_id: str | int,
    user_id: str,
    tool_name: str,
    args: dict[str, Any],
    prompt_message: str,
    requested_schema: dict[str, Any] | None = None,
    secret: bytes | None = None,
) -> dict[str, Any]:
    """Generates standard MCP MRTR (SEP-2322) InputRequiredResult with signed state."""
    state_token = mint_signed_request_state(user_id=user_id, tool_name=tool_name, args=args, secret=secret)
    schema = requested_schema or {
        "type": "object",
        "properties": {
            "approved": {
                "type": "boolean",
                "description": f"Authorize execution of {tool_name} with specified parameters.",
            },
            "notes": {
                "type": "string",
                "description": "Operator justification or audit notes.",
            },
        },
        "required": ["approved"],
        "additionalProperties": False,
    }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {
            "resultType": "input_required",
            "requestState": state_token,
            "inputRequests": {
                "confirm_action": {
                    "method": "elicitation/create",
                    "params": {
                        "mode": "form",
                        "message": prompt_message,
                        "requestedSchema": schema,
                    },
                }
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency AST Pre-flight, HITL Guard & MRTR Cryptography.")
    parser.add_argument("source", nargs="?", help="Python source file path or string to inspect")
    parser.add_argument("--json", action="store_true", help="Output JSON result")
    parser.add_argument("--test-mrtr", action="store_true", help="Run self-test of MRTR cryptographic state")

    args = parser.parse_args()

    if args.test_mrtr:
        test_args = {"action": "delete_all", "target": "orders"}
        token = mint_signed_request_state("user_101", "db.delete", test_args)
        verified = verify_and_consume_request_state(token, "user_101", "db.delete", test_args)
        print("MRTR self-test PASSED: Token verified and consumed.")
        # Second attempt must fail (Single-use)
        try:
            verify_and_consume_request_state(token, "user_101", "db.delete", test_args)
            print("FAILED: Replay attack was not prevented!")
            return 1
        except PermissionError:
            print("MRTR replay defense PASSED: Second attempt rejected.")
            return 0

    if not args.source:
        parser.print_help()
        return 0

    content = args.source
    try:
        with open(args.source, "r", encoding="utf-8") as f:
            content = f.read()
    except (OSError, FileNotFoundError):
        pass

    result = inspect_code(content)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
        return 0 if result.allowed else 1

    print("==================================================")
    print("           AST PRE-FLIGHT AUDIT REPORT            ")
    print("==================================================")
    print(f"Status:             {'PASSED' if result.allowed else 'FAILED'}")
    print(f"Approval Required:  {'YES (HITL Triggered)' if result.requires_approval else 'NO'}")
    print(f"Calls Identified:   {len(result.call_graph)} ({', '.join(result.call_graph[:5])}...)")

    if result.violations:
        print("\n[CRITICAL VIOLATIONS]")
        for v in result.violations:
            print(f"  ❌ {v}")

    if result.approvals_needed:
        print("\n[HITL APPROVALS MANDATORY]")
        for a in result.approvals_needed:
            print(f"  ⚠️ {a}")

    return 0 if result.allowed else 1


if __name__ == "__main__":
    sys.exit(main())
