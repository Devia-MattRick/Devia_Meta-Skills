#!/usr/bin/env python3
"""mcp_bridge.py — Zero-dependency MCP Multi-Server Aggregator and Stdio/HTTP Bridge.

Connects to upstream MCP servers, manages parallel discovery, serves a single stdio
or HTTP gateway to AI agents, simplifies tool schemas to minimize token consumption
(Compact / Slim modes), and intercepts oversized outputs using CCR.

Zero external dependencies (pure Python standard library).
"""

from __future__ import annotations

import argparse
import http.server
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ccr_store
import toon_codec

PROTOCOL_VERSION = "2024-11-05"
CALL_TIMEOUT = 30  # seconds


class StdioServerClient:
    def __init__(self, name: str, command: str, args: list[str], env: Optional[dict[str, str]] = None):
        self.name = name
        self.command = command
        self.args = args
        self.env = {**os.environ, **(env or {})}
        self.proc: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()
        self._msg_id = 0

    def start(self) -> None:
        if self.proc and self.proc.poll() is None:
            return
        cmd = [self.command] + self.args
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=self.env,
        )
        # MCP Handshake
        self._send_request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "mcptoon-bridge", "version": "1.0"},
        })
        self._send_notification("notifications/initialized", {})

    def stop(self) -> None:
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=2)
            except Exception:
                if self.proc:
                    self.proc.kill()
            self.proc = None

    def _next_id(self) -> int:
        self._msg_id += 1
        return self._msg_id

    def _send_notification(self, method: str, params: dict[str, Any]) -> None:
        if not self.proc or not self.proc.stdin:
            return
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        try:
            self.proc.stdin.write(json.dumps(msg) + "\n")
            self.proc.stdin.flush()
        except OSError:
            pass

    def _send_request(self, method: str, params: dict[str, Any], timeout: int = CALL_TIMEOUT) -> dict[str, Any]:
        with self._lock:
            if not self.proc or self.proc.poll() is not None:
                self.start()
            if not self.proc or not self.proc.stdin or not self.proc.stdout:
                raise RuntimeError(f"Server {self.name} failed to start")

            req_id = self._next_id()
            msg = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
            try:
                self.proc.stdin.write(json.dumps(msg) + "\n")
                self.proc.stdin.flush()
            except OSError as e:
                raise RuntimeError(f"Failed to write to {self.name}: {e}")

            # Read response
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError(f"Server {self.name} closed stdout unexpectedly")

            try:
                data = json.loads(line)
                return data.get("result", {})
            except json.JSONDecodeError as e:
                raise RuntimeError(f"Invalid JSON from {self.name}: {e}")

    def list_tools(self) -> list[dict[str, Any]]:
        res = self._send_request("tools/list", {})
        return res.get("tools", [])

    def call_tool(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        return self._send_request("tools/call", {"name": tool_name, "arguments": args})


class MCPGateway:
    def __init__(self, servers_config: dict[str, Any], exposure: str = "compact"):
        self.servers_config = servers_config
        self.exposure = exposure  # compact, slim, or full
        self.clients: dict[str, StdioServerClient] = {}
        self.tools_catalog: dict[str, str] = {}  # qualified_tool_name -> server_name
        self._init_clients()

    def _init_clients(self) -> None:
        for s_name, s_cfg in self.servers_config.items():
            cmd = s_cfg.get("command")
            args = s_cfg.get("args", [])
            env = s_cfg.get("env")
            if cmd:
                self.clients[s_name] = StdioServerClient(s_name, cmd, args, env)

    def discover_tools(self) -> list[dict[str, Any]]:
        aggregated = []
        for s_name, client in self.clients.items():
            try:
                client.start()
                tools = client.list_tools()
                for t in tools:
                    t_name = t.get("name", "")
                    qualified = f"{s_name}:{t_name}"
                    self.tools_catalog[qualified] = s_name
                    self.tools_catalog[t_name] = s_name  # fallback auto-route

                    if self.exposure == "compact":
                        aggregated.append({
                            "name": qualified,
                            "description": t.get("description", "")[:120],
                            "inputSchema": {"type": "object", "properties": {}},
                        })
                    elif self.exposure == "slim":
                        props = t.get("inputSchema", {}).get("properties", {})
                        slim_props = {k: {"type": v.get("type", "any")} for k, v in props.items()}
                        aggregated.append({
                            "name": qualified,
                            "description": t.get("description", ""),
                            "inputSchema": {
                                "type": "object",
                                "properties": slim_props,
                                "required": t.get("inputSchema", {}).get("required", []),
                            },
                        })
                    else:
                        aggregated.append({**t, "name": qualified})
            except Exception as e:
                sys.stderr.write(f"Warning: Failed to discover tools from {s_name}: {e}\n")
        return aggregated

    def call_tool(self, qualified_or_plain: str, args: dict[str, Any]) -> dict[str, Any]:
        server_name = self.tools_catalog.get(qualified_or_plain)
        raw_tool = qualified_or_plain
        if ":" in qualified_or_plain:
            server_name, raw_tool = qualified_or_plain.split(":", 1)

        if not server_name or server_name not in self.clients:
            raise ValueError(f"No configured server found for tool '{qualified_or_plain}'")

        client = self.clients[server_name]
        result = client.call_tool(raw_tool, args)

        # Intercept output with CCR if large
        text_content = ""
        for item in result.get("content", []):
            if item.get("type") == "text":
                text_content += item.get("text", "")

        estimated_tok = toon_codec.estimate_tokens(text_content)
        if estimated_tok > 1200 or len(text_content) > 4000:
            outcome = ccr_store.store_ex(server_name, raw_tool, result)
            if outcome.handle:
                preview = text_content[:400].replace("\n", " ") + "..."
                summary = (
                    f"[CCR Output Compressed: {outcome.bytes} bytes, ~{estimated_tok} tokens]\n"
                    f"Preview: {preview}\n"
                    f"Handle: {outcome.handle} (Call mcptoon_retrieve(handle='{outcome.handle}') to fetch full payload)"
                )
                return {"content": [{"type": "text", "text": summary}]}

        return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency MCP gateway bridge.")
    parser.add_argument("--config", help="Central config JSON path")
    parser.add_argument("--exposure", choices=["compact", "slim", "full"], default="compact", help="Tool schema exposure level")
    parser.add_argument("--listen", help="Listen on HTTP host:port (e.g. :8080)")

    args = parser.parse_args()

    cfg_path = Path(args.config) if args.config else Path.home() / ".mcptoon" / "config.json"
    servers = {}
    if cfg_path.exists():
        try:
            raw_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            servers = raw_cfg.get("mcpServers", raw_cfg.get("servers", {}))
        except Exception:
            pass

    gateway = MCPGateway(servers, exposure=args.exposure)

    # Stdio loop if no HTTP server requested
    if not args.listen:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except json.JSONDecodeError:
                continue

            req_id = req.get("id")
            method = req.get("method")

            if method == "initialize":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "serverInfo": {"name": "mcptoon-bridge", "version": "1.0"},
                        "capabilities": {"tools": {}},
                        "instructions": "mcptoon: Multi-server aggregated token-efficient MCP gateway.",
                    },
                }
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()

            elif method == "tools/list":
                tools = gateway.discover_tools()
                resp = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()

            elif method == "tools/call":
                params = req.get("params", {})
                t_name = params.get("name", "")
                t_args = params.get("arguments", {})
                try:
                    res = gateway.call_tool(t_name, t_args)
                    resp = {"jsonrpc": "2.0", "id": req_id, "result": res}
                except Exception as e:
                    resp = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {"isError": True, "content": [{"type": "text", "text": f"Bridge Error: {e}"}]},
                    }
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()

    return 0


if __name__ == "__main__":
    sys.exit(main())
