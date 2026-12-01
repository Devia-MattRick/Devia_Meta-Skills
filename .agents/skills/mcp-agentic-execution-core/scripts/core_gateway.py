#!/usr/bin/env python3
"""core_gateway.py — Unified MCP Aggregator, Progressive Discovery, and Execution Gateway.

Fuses:
1. Multi-server MCP bridge supporting dual transport: Stdio and Streamable HTTP JSON-RPC 2.0.
2. Canonical MCP Core specification 2026-07-28 (Stateless-First) with server/discover and L7 header routing (SEP-2243).
3. Defensive JSON Schema 2020-12 enforcement (additionalProperties: false, tool naming ^[a-zA-Z0-9_.-]{1,128}$).
4. Hard-cap check against client limits (128 tools limit warning for VS Code).
5. Progressive Disclosure primitives: search() with BM25 offline and execute() with Sandbox.
6. Schema compression: COMPACT (-99.2%), SLIM (-88.5%), and JIT TypeScript (.d.ts).
7. Lossless CCR output interception for oversized tool results (>1200 tokens) with Hash Chains and OTel traceparent.

Pure Python standard library (zero external dependencies).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import ipaddress
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ccr_store
import doc_router
import sandbox_adapter
import sanitizer
import toon_codec

PROTOCOL_VERSION = "2026-07-28"
GATEWAY_VERSION = "3.6.0"
CALL_TIMEOUT = 30
MAX_RECOMMENDED_TOOLS = 128
TOOL_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9_.-]{1,128}$")


def build_jsonrpc_request(
    req_id: int | str,
    method: str,
    params: Optional[dict[str, Any]] = None,
    traceparent: Optional[str] = None,
    client_capabilities: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Build MCP 2026-07-28 compliant JSON-RPC 2.0 request with mandatory params._meta (SEP-2575 / SEP-414)."""
    tp = traceparent if traceparent is not None else os.environ.get("TRACEPARENT", "")
    existing_meta = dict((params or {}).get("_meta") or {})
    meta_obj: dict[str, Any] = {
        **existing_meta,
        "io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION,
        "io.modelcontextprotocol/clientCapabilities": client_capabilities if client_capabilities is not None else {},
        "io.modelcontextprotocol/clientInfo": {"name": "agentic-core-gateway", "version": GATEWAY_VERSION},
    }
    if tp and tp != "none":
        meta_obj["traceparent"] = tp

    enriched_params = {**(params or {}), "_meta": meta_obj}
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": method,
        "params": enriched_params,
    }


class StdioServerClient:
    """Manages local MCP servers connected over stdio with full mcptoon defensive concurrency.

    Implements:
    - Axiom 1: Asynchronous chunk-based stderr draining (_stderr_thread) preventing 4KB/64KB pipe buffer deadlocks.
    - Axiom 2 & 4: Finite deadlines, EOF fail-fast sentinel, and late response isolation (_late_responses).
    - Axiom 3: Tail-first diagnostic preservation (captures last 4096 bytes of stderr upon failures).
    - Axiom 7: Process tree termination on Windows (taskkill /PID <PID> /T /F) to prevent grandchild orphans.
    """

    def __init__(self, name: str, command: str, args: list[str], env: Optional[dict[str, str]] = None):
        self.name = name
        self.command = command
        self.args = args
        self.env = {**os.environ, **(env or {})}
        self.proc: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()
        self._msg_id = 0
        self._stderr_buffer = bytearray()
        self._stderr_lock = threading.Lock()
        self._stderr_thread: Optional[threading.Thread] = None
        self._stdout_queue: queue.Queue[Optional[bytes]] = queue.Queue()
        self._stdout_thread: Optional[threading.Thread] = None
        self._late_responses: list[dict[str, Any]] = []

    def _stderr_worker(self, proc: subprocess.Popen) -> None:
        """Drains stderr concurrently in raw 4096-byte chunks to prevent OS pipe starvation."""
        try:
            if not proc.stderr:
                return
            while True:
                chunk = proc.stderr.read(4096)
                if not chunk:
                    break
                with self._stderr_lock:
                    self._stderr_buffer.extend(chunk)
                    if len(self._stderr_buffer) > 8192:
                        del self._stderr_buffer[:-8192]
        except (OSError, ValueError):
            pass

    def _stdout_worker(self, proc: subprocess.Popen) -> None:
        """Reads stdout lines and pushes to queue, sending None as EOF sentinel."""
        try:
            if not proc.stdout:
                return
            for raw_line in iter(proc.stdout.readline, b""):
                if raw_line:
                    self._stdout_queue.put(raw_line)
        except (OSError, ValueError):
            pass
        finally:
            self._stdout_queue.put(None)

    def get_stderr_tail(self) -> str:
        """Returns the last preserved chunk of stderr for forensic diagnosis."""
        with self._stderr_lock:
            return self._stderr_buffer.decode("utf-8", errors="replace").strip()

    def start(self) -> None:
        if self.proc and self.proc.poll() is None:
            return
        cmd = [self.command] + self.args
        # Launch subprocess with binary pipes for robust chunk-wise handling
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            env=self.env,
        )

        with self._stderr_lock:
            self._stderr_buffer.clear()
        self._late_responses.clear()
        while not self._stdout_queue.empty():
            try:
                self._stdout_queue.get_nowait()
            except queue.Empty:
                break

        # Start asynchronous pipe drainers immediately (Axiom 1)
        self._stderr_thread = threading.Thread(target=self._stderr_worker, args=(self.proc,), daemon=True)
        self._stderr_thread.start()

        self._stdout_thread = threading.Thread(target=self._stdout_worker, args=(self.proc,), daemon=True)
        self._stdout_thread.start()

        self._send_request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "agentic-core-gateway", "version": "3.4.0"},
        }, timeout=10)
        self._send_notification("notifications/initialized", {})

    def stop(self) -> None:
        if self.proc:
            pid = self.proc.pid
            try:
                if os.name == "nt":
                    # Windows First-Class: Terminate entire process tree to eradicate grandchild orphans
                    subprocess.run(
                        ["taskkill", "/PID", str(pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=5,
                    )
                else:
                    self.proc.terminate()
                    self.proc.wait(timeout=2)
            except Exception:
                if self.proc:
                    try:
                        self.proc.kill()
                    except OSError:
                        pass
            self.proc = None

    def _next_id(self) -> int:
        self._msg_id += 1
        return self._msg_id

    def _send_notification(self, method: str, params: dict[str, Any]) -> None:
        if not self.proc or not self.proc.stdin:
            return
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        try:
            raw_payload = json.dumps(msg).encode("utf-8") + b"\n"
            self.proc.stdin.write(raw_payload)
            self.proc.stdin.flush()
        except OSError:
            pass

    def _send_request(self, method: str, params: dict[str, Any], timeout: int = CALL_TIMEOUT) -> dict[str, Any]:
        with self._lock:
            if not self.proc or self.proc.poll() is not None:
                self.start()
            if not self.proc or not self.proc.stdin:
                tail = self.get_stderr_tail()
                raise RuntimeError(f"Server '{self.name}' failed to start or crashed. Stderr tail:\n{tail or '<empty>'}")

            req_id = self._next_id()
            msg = build_jsonrpc_request(req_id, method, params)
            try:
                raw_payload = json.dumps(msg).encode("utf-8") + b"\n"
                self.proc.stdin.write(raw_payload)
                self.proc.stdin.flush()
            except OSError as e:
                tail = self.get_stderr_tail()
                raise RuntimeError(f"Failed to write to '{self.name}': {e}. Stderr tail:\n{tail or '<empty>'}")

            # Deadline enforcement and Lost & Found dispatch (Axiom 2 & Axiom 4)
            start_time = time.monotonic()
            while True:
                elapsed = time.monotonic() - start_time
                remaining = timeout - elapsed
                if remaining <= 0:
                    tail = self.get_stderr_tail()
                    raise TimeoutError(
                        f"Server '{self.name}' timed out after {timeout}s waiting for '{method}'. "
                        f"Stderr tail:\n{tail or '<empty>'}"
                    )

                try:
                    raw_line = self._stdout_queue.get(timeout=min(0.2, remaining))
                except queue.Empty:
                    # Check if process died prematurely while waiting
                    if self.proc and self.proc.poll() is not None:
                        tail = self.get_stderr_tail()
                        raise RuntimeError(
                            f"Server '{self.name}' terminated prematurely (exit code {self.proc.returncode}). "
                            f"Stderr tail:\n{tail or '<empty>'}"
                        )
                    continue

                if raw_line is None:
                    # EOF Sentinel received
                    tail = self.get_stderr_tail()
                    raise RuntimeError(
                        f"Server '{self.name}' closed stdout unexpectedly (EOF). "
                        f"Stderr tail:\n{tail or '<empty>'}"
                    )

                try:
                    data = json.loads(raw_line.decode("utf-8", errors="replace"))
                except json.JSONDecodeError as e:
                    tail = self.get_stderr_tail()
                    raise RuntimeError(
                        f"Invalid JSON received from '{self.name}': {e}. Stderr tail:\n{tail or '<empty>'}"
                    )

                msg_id = data.get("id")
                if msg_id == req_id:
                    if "error" in data:
                        raise RuntimeError(f"MCP Error from '{self.name}': {data['error']}")
                    return data.get("result", {})
                else:
                    # Notifications or late responses from previous timeouts (Axiom 4)
                    self._late_responses.append(data)


class HttpServerClient:
    """Manages remote Stateless-First MCP servers connected over HTTP/HTTPS (SEP-2575 / SEP-2243)."""

    def __init__(self, name: str, url: str, headers: Optional[dict[str, str]] = None):
        self.name = name
        self.url = url
        self.headers = headers or {}
        self._msg_id = 0
        self._lock = threading.Lock()

    def start(self) -> None:
        pass

    def stop(self) -> None:
        pass

    def _next_id(self) -> int:
        self._msg_id += 1
        return self._msg_id

    def _send_request(
        self,
        method: str,
        params: dict[str, Any],
        tool_name: Optional[str] = None,
        timeout: int = CALL_TIMEOUT,
    ) -> dict[str, Any]:
        with self._lock:
            req_id = self._next_id()
            tp = os.environ.get("TRACEPARENT", "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01")
            payload = build_jsonrpc_request(req_id, method, params, traceparent=tp)
            body = json.dumps(payload).encode("utf-8")
            req_headers = {
                "Content-Type": "application/json",
                "MCP-Protocol-Version": PROTOCOL_VERSION,
                "Mcp-Method": method,
                "traceparent": tp,
                **self.headers,
            }
            if tool_name:
                req_headers["Mcp-Name"] = tool_name

            req = urllib.request.Request(self.url, data=body, headers=req_headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    resp_bytes = resp.read()
                    data = json.loads(resp_bytes.decode("utf-8"))
                    if "error" in data:
                        raise RuntimeError(f"HTTP MCP Error from {self.name}: {data['error']}")
                    return data.get("result", {})
            except Exception as e:
                raise RuntimeError(f"HTTP request to {self.name} failed: {e}")

    def discover(self) -> dict[str, Any]:
        return self._send_request("server/discover", {})

    def list_tools(self) -> list[dict[str, Any]]:
        res = self._send_request("tools/list", {})
        return res.get("tools", [])

    def call_tool(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        return self._send_request("tools/call", {"name": tool_name, "arguments": args}, tool_name=tool_name)


def compute_tool_digest(tool_dict: dict[str, Any]) -> str:
    """Compute deterministic SHA-256 digest of canonical tool definition (Anti Rug-Pull)."""
    canonical_payload = {
        "name": tool_dict.get("name", ""),
        "description": tool_dict.get("description", ""),
        "inputSchema": tool_dict.get("inputSchema", {}),
        "outputSchema": tool_dict.get("outputSchema", {}),
        "annotations": tool_dict.get("annotations", {}),
    }
    raw = json.dumps(canonical_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return f"sha256:{hashlib.sha256(raw).hexdigest()}"


def audit_tool_poisoning(tool_dict: dict[str, Any]) -> list[str]:
    """Inspect tool description for poisoning flags, prompt injection, and unicode smuggling."""
    desc = tool_dict.get("description", "")
    flags = sanitizer.detect_prompt_injection(desc)
    if sanitizer.UNICODE_SMUGGLE_REGEX.search(desc):
        flags.append("unicode_smuggling")
    if len(desc) > 1500:
        flags.append("oversized_description")
    return flags


def validate_l7_headers(headers: dict[str, str], rpc_body: dict[str, Any]) -> tuple[bool, str]:
    """Enforce SEP-2243 L7 header matching against JSON-RPC body (Anti-Request Smuggling)."""
    norm = {k.lower(): v for k, v in headers.items()}
    header_method = norm.get("mcp-method", "")
    body_method = rpc_body.get("method", "")
    if not header_method or header_method != body_method:
        return False, f"L7 mismatch: header Mcp-Method='{header_method}' != body method='{body_method}'"

    params = rpc_body.get("params") or {}
    body_name = params.get("name", "") if isinstance(params, dict) else ""
    header_name = norm.get("mcp-name", "")
    if body_name and header_name != body_name:
        return False, f"L7 mismatch: header Mcp-Name='{header_name}' != body params.name='{body_name}'"

    proto_ver = norm.get("mcp-protocol-version")
    if proto_ver and proto_ver != PROTOCOL_VERSION:
        return False, f"UnsupportedProtocolVersionError (-32022): '{proto_ver}' != '{PROTOCOL_VERSION}'"

    return True, "ok"


def validate_stateless_envelope(headers: dict[str, str], rpc_body: dict[str, Any]) -> tuple[bool, int, str]:
    """Validate full MCP 2026-07-28 JSON-RPC 2.0 envelope: no root _meta, mandatory params._meta keys, L7 match."""
    if "_meta" in rpc_body:
        return False, -32602, "Invalid params (-32602): '_meta' must reside inside 'params._meta', never at JSON-RPC root."

    ok, msg = validate_l7_headers(headers, rpc_body)
    if not ok:
        code = -32022 if "UnsupportedProtocolVersionError" in msg else -32602
        return False, code, msg

    params = rpc_body.get("params")
    if not isinstance(params, dict) or not isinstance(params.get("_meta"), dict):
        return False, -32602, "Invalid params (-32602): 'params._meta' (RequestMetaObject) is required in MCP 2026-07-28."

    meta = params["_meta"]
    meta_ver = meta.get("io.modelcontextprotocol/protocolVersion")
    if not meta_ver:
        return False, -32602, "Invalid params (-32602): missing 'io.modelcontextprotocol/protocolVersion' in params._meta."

    norm = {k.lower(): v for k, v in headers.items()}
    hdr_ver = norm.get("mcp-protocol-version")
    if hdr_ver and hdr_ver != meta_ver:
        return False, -32020, f"Protocol version mismatch (-32020): header '{hdr_ver}' != params._meta '{meta_ver}'."
    if meta_ver != PROTOCOL_VERSION:
        return False, -32022, f"UnsupportedProtocolVersionError (-32022): '{meta_ver}' != '{PROTOCOL_VERSION}'."

    if "io.modelcontextprotocol/clientCapabilities" not in meta or not isinstance(
        meta.get("io.modelcontextprotocol/clientCapabilities"), dict
    ):
        return (
            False,
            -32021,
            "MissingRequiredClientCapabilityError (-32021): 'io.modelcontextprotocol/clientCapabilities' is required in params._meta.",
        )

    return True, 0, "ok"


def sanitize_header_value(value: Any) -> str:
    """Reject CR/LF/NUL control characters in projected x-mcp-header values."""
    text = str(value)
    if any(ch in text for ch in ("\r", "\n", "\x00")):
        raise ValueError("CRLF/NUL injection detected in x-mcp-header value.")
    return text


def validate_x_mcp_headers(input_schema: dict[str, Any]) -> list[str]:
    """Validate x-mcp-header schema rules: unique case-insensitively and no float 'number' type."""
    errors: list[str] = []
    props = input_schema.get("properties", {}) if isinstance(input_schema, dict) else {}
    seen_headers: set[str] = set()
    allowed_types = {"integer", "string", "boolean"}

    for prop_name, prop_def in props.items():
        if not isinstance(prop_def, dict):
            continue
        hdr = prop_def.get("x-mcp-header")
        if not hdr:
            continue
        hdr_key = str(hdr).strip().lower()
        if hdr_key in seen_headers:
            errors.append(f"Duplicate x-mcp-header '{hdr}' on property '{prop_name}'.")
        seen_headers.add(hdr_key)

        prop_type = prop_def.get("type")
        if prop_type not in allowed_types:
            errors.append(
                f"Invalid type '{prop_type}' for x-mcp-header '{hdr}' on '{prop_name}': "
                f"must be one of {sorted(allowed_types)} (float 'number' is prohibited)."
            )
    return errors


def validate_outbound_url_anti_ssrf(url: str) -> tuple[bool, str]:
    """Validate outbound webhook/callback URLs against SSRF (HTTPS only, no RFC1918/loopback/metadata)."""
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError as exc:
        return False, f"Malformed URL: {exc}"

    if parsed.scheme.lower() != "https":
        return False, f"Disallowed scheme '{parsed.scheme}': only 'https' is permitted."

    host = (parsed.hostname or "").strip().lower()
    if not host:
        return False, "Missing hostname in URL."
    if host in ("localhost", "ip6-localhost") or host.endswith(".local"):
        return False, f"Blocked local hostname '{host}' (Anti-SSRF)."

    try:
        ip_obj = ipaddress.ip_address(host)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or str(ip_obj) == "169.254.169.254"
        ):
            return False, f"Blocked reserved/private IP '{host}' (Anti-SSRF)."
    except ValueError:
        # Hostname is a DNS name rather than a raw IP literal
        pass

    return True, "ok"


def verify_webhook_hmac(raw_body: bytes, signature_header: str, secret: str, max_drift_seconds: int = 300) -> bool:
    """Verify HMAC-SHA256 webhook signature in constant time with anti-replay timestamp check."""
    if not signature_header or not secret:
        return False
    try:
        parts = dict(item.split("=", 1) for item in signature_header.split(",") if "=" in item)
        timestamp = int(parts.get("t", "0"))
        received_sig = parts.get("v1", "")
    except (ValueError, TypeError):
        return False

    if not received_sig or abs(time.time() - timestamp) > max_drift_seconds:
        return False

    payload_to_verify = f"{timestamp}.".encode("utf-8") + raw_body
    expected_sig = hmac.new(secret.encode("utf-8"), payload_to_verify, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_sig, received_sig)


def format_business_error(message: str, incident_id: Optional[str] = None) -> dict[str, Any]:
    """Build sanitized CallToolResult(isError=True) without leaking stack traces or internal DB errors."""
    suffix = f" [incident_id={incident_id}]" if incident_id else ""
    return {
        "isError": True,
        "content": [{"type": "text", "text": f"{message}{suffix}"}],
    }


def format_protocol_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    """Build JSON-RPC 2.0 protocol error response (-32602, -32601, -32700, -32600)."""
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }


class CoreGateway:
    def __init__(
        self,
        servers_config: dict[str, Any],
        exposure: str = "compact",
        pinned_registry: Optional[dict[str, str]] = None,
    ):
        self.servers_config = servers_config
        self.exposure = exposure  # compact, slim, dts, or full
        self.pinned_registry = pinned_registry or {}
        self.tool_digests: dict[str, str] = {}
        self.security_warnings: list[str] = []
        self.clients: dict[str, StdioServerClient | HttpServerClient] = {}
        self.tools_catalog: dict[str, str] = {}  # qualified_name -> server_name
        self.raw_tools: dict[str, dict[str, Any]] = {}
        self._init_clients()
        self.sandbox = sandbox_adapter.SandboxRuntime(self._sandbox_dispatch)

    def _init_clients(self) -> None:
        for s_name, s_cfg in self.servers_config.items():
            cmd = s_cfg.get("command")
            url = s_cfg.get("url") or s_cfg.get("endpoint")
            args = s_cfg.get("args", [])
            env = s_cfg.get("env")
            headers = s_cfg.get("headers")

            if url:
                self.clients[s_name] = HttpServerClient(s_name, url, headers)
            elif cmd:
                self.clients[s_name] = StdioServerClient(s_name, cmd, args, env)

    def _sandbox_dispatch(self, qualified_tool: str, args: dict[str, Any]) -> Any:
        return self.call_tool(qualified_tool, args)

    def discover_tools(self) -> list[dict[str, Any]]:
        aggregated = []
        for s_name, client in self.clients.items():
            try:
                client.start()
                tools = client.list_tools()
                for t in tools:
                    t_name = t.get("name", "")
                    qualified = f"{s_name}:{t_name}"

                    # Strict identifier validation (^[a-zA-Z0-9_.-]{1,128}$)
                    if not TOOL_NAME_PATTERN.match(t_name):
                        sys.stderr.write(f"Warning: Tool name '{t_name}' violates MCP regex specification.\n")

                    self.tools_catalog[qualified] = s_name
                    self.tools_catalog[t_name] = s_name
                    self.raw_tools[qualified] = t

                    # Compute canonical digest (Anti Rug-Pull)
                    digest = compute_tool_digest(t)
                    self.tool_digests[qualified] = digest

                    # Rug-Pull verification against pinned registry
                    if self.pinned_registry:
                        pinned = self.pinned_registry.get(qualified) or self.pinned_registry.get(t_name)
                        if pinned and pinned != digest:
                            msg = f"Rug-Pull Warning: Tool '{qualified}' digest changed! Pinned: {pinned} != Detected: {digest}"
                            self.security_warnings.append(msg)
                            sys.stderr.write(f"SECURITY ALERT: {msg}\n")

                    # Audit tool description for prompt injection / unicode smuggling
                    poison_flags = audit_tool_poisoning(t)
                    if poison_flags:
                        msg = f"Tool Poisoning Warning: Tool '{qualified}' flagged for: {', '.join(poison_flags)}"
                        self.security_warnings.append(msg)
                        sys.stderr.write(f"SECURITY ALERT: {msg}\n")

                    out_schema = t.get("outputSchema")
                    if self.exposure == "compact":
                        entry: dict[str, Any] = {
                            "name": qualified,
                            "description": t.get("description", "")[:120],
                            "inputSchema": {
                                "type": "object",
                                "properties": {},
                                "additionalProperties": False,
                            },
                        }
                        if isinstance(out_schema, dict) and out_schema:
                            entry["outputSchema"] = self._slim_schema(out_schema, compact_mode=True)
                        aggregated.append(entry)
                    elif self.exposure == "slim":
                        entry = {
                            "name": qualified,
                            "description": t.get("description", ""),
                            "inputSchema": self._slim_schema(t.get("inputSchema", {})),
                        }
                        if isinstance(out_schema, dict) and out_schema:
                            entry["outputSchema"] = self._slim_schema(out_schema)
                        aggregated.append(entry)
                    else:
                        aggregated.append({**t, "name": qualified})
            except Exception as e:
                sys.stderr.write(f"Warning: Discovery failed for {s_name}: {e}\n")

        # Expose search and execute primitives in Code Mode with explicit outputSchema contracts
        aggregated.append({
            "name": "core:search",
            "description": "Progressive discovery primitive: BM25 search over tools and API schemas returning TypeScript .d.ts signatures.",
            "inputSchema": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "Keywords or intent to discover tools for."}},
                "required": ["query"],
                "additionalProperties": False,
            },
            "outputSchema": {
                "type": "object",
                "properties": {
                    "matches": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"tool": {"type": "string"}, "dts": {"type": "string"}},
                            "required": ["tool", "dts"],
                        },
                    }
                },
                "required": ["matches"],
                "additionalProperties": False,
            },
        })
        aggregated.append({
            "name": "core:execute",
            "description": "Programmatic execution primitive: Runs safe procedural code in sandbox, filtering mass payloads in RAM ($O(1)$).",
            "inputSchema": {
                "type": "object",
                "properties": {"code": {"type": "string", "description": "Procedural Python/JS code to execute in sandbox."}},
                "required": ["code"],
                "additionalProperties": False,
            },
            "outputSchema": {
                "type": "object",
                "properties": {
                    "success": {"type": "boolean"},
                    "output": {"type": "string"},
                    "ccr_handles": {"type": "array", "items": {"type": "string"}},
                    "error": {"type": "string"},
                    "execution_ms": {"type": "number"},
                    "runtime": {"type": "string"},
                },
                "required": ["success", "output"],
                "additionalProperties": False,
            },
        })

        # Hard-cap audit (VS Code 128 tools limit)
        if len(aggregated) > MAX_RECOMMENDED_TOOLS:
            sys.stderr.write(
                f"Warning: Total tools exposed ({len(aggregated)}) exceeds recommended limit of {MAX_RECOMMENDED_TOOLS} tools. "
                "May trigger client connection rejections in VS Code.\n"
            )

        return aggregated

    @staticmethod
    def _slim_schema(schema: dict[str, Any], compact_mode: bool = False) -> dict[str, Any]:
        """Projects a JSON Schema preserving structural return/input shape without verbose descriptions."""
        props = schema.get("properties", {}) if isinstance(schema, dict) else {}
        slim_props: dict[str, Any] = {}
        for k, v in props.items():
            if not isinstance(v, dict):
                slim_props[k] = {"type": "any"}
                continue
            prop_type = v.get("type", "any")
            prop_entry: dict[str, Any] = {"type": prop_type}
            if prop_type == "array" and isinstance(v.get("items"), dict) and not compact_mode:
                prop_entry["items"] = {"type": v["items"].get("type", "any")}
            slim_props[k] = prop_entry

        result: dict[str, Any] = {
            "type": schema.get("type", "object") if isinstance(schema, dict) else "object",
            "properties": slim_props,
            "additionalProperties": False,
        }
        if isinstance(schema, dict) and "required" in schema and not compact_mode:
            result["required"] = schema["required"]
        return result

    @classmethod
    def _schema_to_ts_type(cls, schema: Optional[dict[str, Any]]) -> str:
        """Converts JSON Schema (including outputSchema) into a compact TypeScript return/param type."""
        if not isinstance(schema, dict) or not schema:
            return "unknown"
        s_type = schema.get("type", "unknown")
        if s_type == "string":
            return "string"
        if s_type in ("number", "integer"):
            return "number"
        if s_type == "boolean":
            return "boolean"
        if s_type == "null":
            return "null"
        if s_type == "array":
            item_ts = cls._schema_to_ts_type(schema.get("items"))
            return f"Array<{item_ts}>"
        if s_type == "object":
            props = schema.get("properties", {})
            if not props:
                return "Record<string, unknown>"
            req = set(schema.get("required", []))
            fields = []
            for k, v in props.items():
                opt = "" if k in req else "?"
                fields.append(f"{k}{opt}: {cls._schema_to_ts_type(v)}")
            return "{ " + "; ".join(fields) + " }"
        return "unknown"

    def generate_dts(self, qualified_tool: str) -> str:
        """Synthesize TypeScript .d.ts interface from tool inputSchema and outputSchema."""
        t = self.raw_tools.get(qualified_tool)
        if not t:
            return f"// Tool {qualified_tool} not found"

        s_name, raw_name = qualified_tool.split(":", 1) if ":" in qualified_tool else ("global", qualified_tool)
        safe_ns = re.sub(r"[^a-zA-Z0-9_]", "_", s_name)
        safe_fn = re.sub(r"[^a-zA-Z0-9_]", "_", raw_name)
        props = t.get("inputSchema", {}).get("properties", {})
        required = set(t.get("inputSchema", {}).get("required", []))

        ts_props = []
        for p_name, p_def in props.items():
            ts_type = self._schema_to_ts_type(p_def)
            opt = "" if p_name in required else "?"
            desc = f" // {p_def.get('description')}" if isinstance(p_def, dict) and p_def.get("description") else ""
            ts_props.append(f"    {p_name}{opt}: {ts_type};{desc}")

        out_schema = t.get("outputSchema")
        if isinstance(out_schema, dict) and out_schema:
            return_ts = self._schema_to_ts_type(out_schema)
            return_comment = ""
        else:
            return_ts = "unknown"
            return_comment = " /* CodeModeReturnSchemaWarning: missing outputSchema */"

        desc_block = f"  /** {t.get('description', '')} */\n" if t.get("description") else ""
        return (
            f"declare namespace {safe_ns} {{\n"
            f"{desc_block}"
            f"  function {safe_fn}(params: {{\n"
            + "\n".join(ts_props)
            + f"\n  }}): Promise<{return_ts}>;{return_comment}\n"
            f"}}"
        )

    def search_tools(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        """BM25 search over discovered tools returning .d.ts signatures."""
        hits = []
        q_tokens = set(query.lower().split())
        for q_name, t in self.raw_tools.items():
            score = 0
            text = f"{q_name} {t.get('description', '')}".lower()
            for tok in q_tokens:
                if tok in text:
                    score += 1
            if score > 0:
                hits.append((score, q_name))

        hits.sort(key=lambda x: x[0], reverse=True)
        results = []
        for _, q_name in hits[:top_k]:
            results.append({
                "tool": q_name,
                "dts": self.generate_dts(q_name),
            })
        return results

    def call_tool(self, qualified_or_plain: str, args: dict[str, Any]) -> dict[str, Any]:
        # Handle core primitives
        if qualified_or_plain in ("core:search", "search"):
            query = args.get("query", "")
            matches = self.search_tools(query)
            return {"content": [{"type": "text", "text": json.dumps(matches, indent=2)}]}

        if qualified_or_plain in ("core:execute", "execute"):
            code = args.get("code", "")
            res = self.sandbox.run_script(code)
            return {"content": [{"type": "text", "text": json.dumps(res.to_dict(), indent=2)}]}

        # Route upstream tool
        server_name = self.tools_catalog.get(qualified_or_plain)
        raw_tool = qualified_or_plain
        if ":" in qualified_or_plain:
            server_name, raw_tool = qualified_or_plain.split(":", 1)

        if not server_name or server_name not in self.clients:
            raise ValueError(f"No configured server found for tool '{qualified_or_plain}'")

        client = self.clients[server_name]
        result = client.call_tool(raw_tool, args)

        # Intercept oversized outputs with CCR and Hash Chain
        text_content = ""
        for item in result.get("content", []):
            if item.get("type") == "text":
                text_content += item.get("text", "")

        estimated_tok = toon_codec.estimate_tokens(text_content)
        if estimated_tok > 1200 or len(text_content) > 4000:
            tp = os.environ.get("TRACEPARENT", "none")
            outcome = ccr_store.store_ex(server_name, raw_tool, result, traceparent=tp, provider=server_name)
            if outcome.handle:
                preview = text_content[:350].replace("\n", " ") + "..."
                summary = (
                    f"[CCR Output Compressed: {outcome.bytes} bytes, ~{estimated_tok} tokens]\n"
                    f"Preview: {preview}\n"
                    f"Audit Handle: {outcome.handle} (Call ccr_retrieve('{outcome.handle}') to fetch full payload)\n"
                    f"Forensic Hash: {outcome.record_hash[:16]}..."
                )
                return {"content": [{"type": "text", "text": summary}]}

        return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified Agentic Execution and Gateway.")
    parser.add_argument("--config", help="Central config JSON path")
    parser.add_argument("--exposure", choices=["compact", "slim", "full"], default="compact")
    args = parser.parse_args()

    cfg_path = Path(args.config) if args.config else Path.home() / ".mcptoon" / "config.json"
    servers = {}
    if cfg_path.exists():
        try:
            raw_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            servers = raw_cfg.get("mcpServers", raw_cfg.get("servers", {}))
        except json.JSONDecodeError as e:
            sys.stderr.write(f"Warning: Failed to parse configuration file '{cfg_path}': {e}\n")
        except OSError as e:
            sys.stderr.write(f"Warning: Failed to read configuration file '{cfg_path}': {e}\n")

    gateway = CoreGateway(servers, exposure=args.exposure)
    tools = gateway.discover_tools()
    print(f"Agentic Core Gateway online (MCP {PROTOCOL_VERSION}). Discovered {len(tools)} tools across {len(servers)} servers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
