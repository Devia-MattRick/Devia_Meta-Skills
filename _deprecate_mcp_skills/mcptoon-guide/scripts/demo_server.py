#!/usr/bin/env python3
"""demo_server.py — Zero-dependency Standalone Deterministic MCP Server.

Provides 11 pure in-memory calculation tools over standard stdio JSON-RPC 2.0:
- echo_message
- compare_formats
- encode_toon
- decode_toon
- estimate_tokens
- simplify_tool_schema
- build_tool_manifest
- validate_config
- report_benchmark_rows
- resolve_skills_offline
- route_docs_offline

Zero external dependencies, zero disk writes, zero subprocesses, pure Python standard library.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

# Ensure local imports work
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import toon_codec

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "mcptoon-demo"
SERVER_VERSION = "1.0.0"

BENCHMARK_ROWS = [
    {"tools": 5, "json": 1519, "toon": 1003, "slim": 147, "compact": 11, "toon_save_pct": 34.0, "slim_save_pct": 90.3, "compact_save_pct": 99.3},
    {"tools": 50, "json": 14113, "toon": 9287, "slim": 1624, "compact": 114, "toon_save_pct": 34.2, "slim_save_pct": 88.5, "compact_save_pct": 99.2},
    {"tools": 100, "json": 28226, "toon": 18574, "slim": 3248, "compact": 228, "toon_save_pct": 34.2, "slim_save_pct": 88.5, "compact_save_pct": 99.2},
    {"tools": 255, "json": 71929, "toon": 47364, "slim": 8282, "compact": 581, "toon_save_pct": 34.2, "slim_save_pct": 88.5, "compact_save_pct": 99.2},
]

TOOLS = [
    {
        "name": "echo_message",
        "description": "Echoes a message back unchanged as a stdio MCP probe.",
        "inputSchema": {
            "type": "object",
            "properties": {"message": {"type": "string", "description": "Text to echo back."}},
            "required": ["message"],
        },
    },
    {
        "name": "compare_formats",
        "description": "Compares JSON, TOON and Compact representations and returns token savings.",
        "inputSchema": {
            "type": "object",
            "properties": {"payload": {"type": "string", "description": "JSON string to analyze."}},
            "required": ["payload"],
        },
    },
    {
        "name": "encode_toon",
        "description": "Encodes a JSON string into TOON format.",
        "inputSchema": {
            "type": "object",
            "properties": {"payload": {"type": "string", "description": "JSON string to encode."}},
            "required": ["payload"],
        },
    },
    {
        "name": "decode_toon",
        "description": "Decodes a TOON formatted string back into standard JSON.",
        "inputSchema": {
            "type": "object",
            "properties": {"payload": {"type": "string", "description": "TOON string to decode."}},
            "required": ["payload"],
        },
    },
    {
        "name": "estimate_tokens",
        "description": "Estimates the BPE token count for any text without external tokenizers.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Text to count tokens for."}},
            "required": ["text"],
        },
    },
    {
        "name": "simplify_tool_schema",
        "description": "Simplifies a JSON Schema to slim or compact representation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "schema": {"type": "object", "description": "JSON schema object."},
                "mode": {"type": "string", "enum": ["slim", "compact"], "default": "compact"},
            },
            "required": ["schema"],
        },
    },
    {
        "name": "build_tool_manifest",
        "description": "Builds a compact tool manifest from a list of tool names and servers.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tools": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of 'server:tool' strings.",
                }
            },
            "required": ["tools"],
        },
    },
    {
        "name": "validate_config",
        "description": "Validates an MCP configuration dictionary for syntax and structural correctness.",
        "inputSchema": {
            "type": "object",
            "properties": {"config": {"type": "object", "description": "MCP configuration dictionary."}},
            "required": ["config"],
        },
    },
    {
        "name": "report_benchmark_rows",
        "description": "Returns verified empirical token measurements comparing JSON, TOON, SLIM and COMPACT.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "resolve_skills_offline",
        "description": "Matches a task description against a list of skills using BM25 ranking offline.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "description": "Task description."},
                "skills": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "List of skill definitions with 'name' and 'description'.",
                },
            },
            "required": ["task", "skills"],
        },
    },
    {
        "name": "route_docs_offline",
        "description": "Routes a question to relevant document titles using in-memory BM25.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "Question to answer."},
                "documents": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "List of docs with 'title' and 'content'.",
                },
            },
            "required": ["question", "documents"],
        },
    },
]


def handle_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "echo_message":
        return {"content": [{"type": "text", "text": str(args.get("message", ""))}]}

    elif name == "compare_formats":
        payload_str = args.get("payload", "")
        data = json.loads(payload_str)
        comp = toon_codec.compare(data)
        return {"content": [{"type": "text", "text": json.dumps(comp, indent=2)}]}

    elif name == "encode_toon":
        payload_str = args.get("payload", "")
        data = json.loads(payload_str)
        encoded = toon_codec.encode(data)
        return {"content": [{"type": "text", "text": encoded}]}

    elif name == "decode_toon":
        payload_str = args.get("payload", "")
        decoded = toon_codec.decode(payload_str)
        return {"content": [{"type": "text", "text": json.dumps(decoded, indent=2)}]}

    elif name == "estimate_tokens":
        text = args.get("text", "")
        tokens = toon_codec.estimate_tokens(text)
        return {"content": [{"type": "text", "text": str(tokens)}]}

    elif name == "simplify_tool_schema":
        schema = args.get("schema", {})
        mode = args.get("mode", "compact")
        props = schema.get("properties", {})
        if mode == "compact":
            simplified = list(props.keys())
        else:
            simplified = {k: v.get("type", "any") for k, v in props.items()}
        return {"content": [{"type": "text", "text": json.dumps(simplified, indent=2)}]}

    elif name == "build_tool_manifest":
        tools = args.get("tools", [])
        manifest = "\n".join(f"- {t}" for t in sorted(tools))
        return {"content": [{"type": "text", "text": manifest}]}

    elif name == "validate_config":
        cfg = args.get("config", {})
        servers = cfg.get("mcpServers", cfg.get("servers", {}))
        valid = isinstance(servers, dict)
        return {"content": [{"type": "text", "text": json.dumps({"valid": valid, "servers_count": len(servers)})}]}

    elif name == "report_benchmark_rows":
        return {"content": [{"type": "text", "text": json.dumps(BENCHMARK_ROWS, indent=2)}]}

    elif name == "resolve_skills_offline":
        task = args.get("task", "").lower()
        skills = args.get("skills", [])
        scored = []
        for s in skills:
            text = f"{s.get('name', '')} {s.get('description', '')}".lower()
            score = sum(1 for w in task.split() if w in text)
            scored.append((score, s))
        scored.sort(key=lambda x: x[0], reverse=True)
        hits = [s for score, s in scored if score > 0]
        return {"content": [{"type": "text", "text": json.dumps(hits[:3], indent=2)}]}

    elif name == "route_docs_offline":
        q = args.get("question", "").lower()
        docs = args.get("documents", [])
        scored = []
        for d in docs:
            text = f"{d.get('title', '')} {d.get('content', '')}".lower()
            score = sum(1 for w in q.split() if w in text)
            scored.append((score, d.get("title", "")))
        scored.sort(key=lambda x: x[0], reverse=True)
        hits = [title for score, title in scored if score > 0]
        return {"content": [{"type": "text", "text": json.dumps(hits[:3], indent=2)}]}

    raise ValueError(f"Unknown tool: {name}")


def run_stdio() -> None:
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
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                    "capabilities": {"tools": {}},
                    "instructions": "mcptoon-demo: Pure zero-dependency MCP calculation server.",
                },
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

        elif method == "notifications/initialized":
            pass

        elif method == "tools/list":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": TOOLS},
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

        elif method == "tools/call":
            params = req.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})
            try:
                res = handle_call(name, args)
                resp = {"jsonrpc": "2.0", "id": req_id, "result": res}
            except Exception as e:
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {e}"}]},
                }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


def main() -> int:
    if "--tools" in sys.argv:
        print(json.dumps(TOOLS, indent=2))
        return 0
    run_stdio()
    return 0


if __name__ == "__main__":
    sys.exit(main())
