#!/usr/bin/env python3
"""ccr_store.py — Zero-dependency Context Collapse & Reference (CCR) Store.

Implements lazy loading for large MCP tool payloads. Payloads exceeding the
context budget are saved to a content-addressed local store, emitting a 12-character
handle into the conversation. The LLM can retrieve the original data via mcptoon_retrieve.

Zero external dependencies (pure Python standard library).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any, NamedTuple, Optional

STATUS_OK = "ok"
STATUS_BAD_HANDLE = "bad-handle"
STATUS_NEVER_STORED = "never-stored"
STATUS_EXPIRED = "expired"
STATUS_UNREADABLE = "unreadable"

RETRIEVE_STATUSES = (
    STATUS_OK,
    STATUS_BAD_HANDLE,
    STATUS_NEVER_STORED,
    STATUS_EXPIRED,
    STATUS_UNREADABLE,
)

REASON_TOO_BIG = "too-big"
REASON_UNSERIALISABLE = "unserialisable"
REASON_WRITE_FAILED = "write-failed"

DEFAULT_MAX_STORE_BYTES = 200_000_000  # 200 MB
NO_TTL = 0


class StoreOutcome(NamedTuple):
    handle: Optional[str]
    reason: Optional[str] = None
    bytes: int = 0


def get_store_dir() -> Path:
    override = os.environ.get("MCPTOON_CCR_DIR")
    if override:
        path = Path(override)
    else:
        home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
        path = Path(home) / ".mcptoon" / "ccr"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_max_store_bytes() -> int:
    raw = (os.environ.get("MCPTOON_CCR_MAX_BYTES") or "").strip()
    if raw:
        try:
            val = int(raw)
            if val > 0:
                return val
        except (ValueError, TypeError):
            pass
    return DEFAULT_MAX_STORE_BYTES


def get_ttl() -> int:
    raw = (os.environ.get("MCPTOON_CCR_TTL") or "").strip()
    if raw:
        try:
            return max(0, int(raw))
        except (ValueError, TypeError):
            pass
    return NO_TTL


def handle_for(server: str, tool: str, blob: str) -> str:
    raw = f"{server}:{tool}:{blob}".encode("utf-8", "replace")
    return hashlib.sha256(raw).hexdigest()[:12]


def evict_oldest_if_needed(store_dir: Path, incoming_bytes: int, max_bytes: int) -> None:
    try:
        entries = []
        total_size = incoming_bytes
        for p in store_dir.glob("*.json"):
            try:
                st = p.stat()
                entries.append((st.st_mtime, st.st_size, p))
                total_size += st.st_size
            except OSError:
                continue

        if total_size <= max_bytes:
            return

        entries.sort(key=lambda x: x[0])  # oldest first
        for _, size, path in entries:
            try:
                path.unlink(missing_ok=True)
                total_size -= size
                if total_size <= max_bytes:
                    break
            except OSError:
                continue
    except Exception:
        pass


def store(server: str, tool: str, original: Any) -> Optional[str]:
    outcome = store_ex(server, tool, original)
    return outcome.handle


def store_ex(server: str, tool: str, original: Any) -> StoreOutcome:
    try:
        blob = json.dumps(original, ensure_ascii=False)
    except (TypeError, ValueError):
        return StoreOutcome(handle=None, reason=REASON_UNSERIALISABLE, bytes=0)

    blob_bytes = blob.encode("utf-8")
    payload_size = len(blob_bytes)
    handle = handle_for(server, tool, blob)
    store_dir = get_store_dir()
    max_bytes = get_max_store_bytes()

    if payload_size > max_bytes:
        return StoreOutcome(handle=None, reason=REASON_TOO_BIG, bytes=payload_size)

    file_path = store_dir / f"{handle}.json"
    if file_path.exists():
        try:
            file_path.touch()
            return StoreOutcome(handle=handle, reason=None, bytes=payload_size)
        except OSError:
            pass

    evict_oldest_if_needed(store_dir, payload_size, max_bytes)

    meta = {
        "handle": handle,
        "server": server,
        "tool": tool,
        "stored_at": int(time.time()),
        "size_bytes": payload_size,
        "payload": original,
    }

    try:
        temp_path = store_dir / f"{handle}.tmp.{os.getpid()}"
        temp_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        temp_path.replace(file_path)
        return StoreOutcome(handle=handle, reason=None, bytes=payload_size)
    except OSError:
        return StoreOutcome(handle=None, reason=REASON_WRITE_FAILED, bytes=payload_size)


def retrieve_status(handle: str) -> tuple[str, Optional[Any]]:
    if not handle or not isinstance(handle, str) or len(handle) < 6:
        return STATUS_BAD_HANDLE, None

    store_dir = get_store_dir()
    file_path = store_dir / f"{handle}.json"

    if not file_path.exists():
        return STATUS_NEVER_STORED, None

    ttl = get_ttl()
    try:
        st = file_path.stat()
        if ttl > 0 and (time.time() - st.st_mtime) > ttl:
            file_path.unlink(missing_ok=True)
            return STATUS_EXPIRED, None

        raw = file_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        return STATUS_OK, data.get("payload")
    except OSError:
        return STATUS_UNREADABLE, None
    except (json.JSONDecodeError, ValueError):
        return STATUS_UNREADABLE, None


def retrieve(handle: str) -> Optional[Any]:
    status, payload = retrieve_status(handle)
    return payload if status == STATUS_OK else None


def list_stored() -> list[dict[str, Any]]:
    store_dir = get_store_dir()
    items = []
    for p in sorted(store_dir.glob("*.json")):
        try:
            st = p.stat()
            handle = p.stem
            raw = p.read_text(encoding="utf-8")
            meta = json.loads(raw)
            items.append({
                "handle": handle,
                "server": meta.get("server", "unknown"),
                "tool": meta.get("tool", "unknown"),
                "size_bytes": meta.get("size_bytes", st.st_size),
                "stored_at": meta.get("stored_at", int(st.st_mtime)),
            })
        except Exception:
            continue
    return items


def main() -> int:
    parser = argparse.ArgumentParser(description="Context Collapse & Reference (CCR) local store manager.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # store command
    s_parser = subparsers.add_parser("store", help="Store payload and get a handle")
    s_parser.add_argument("payload", help="JSON string or file path")
    s_parser.add_argument("--server", default="generic", help="Server name")
    s_parser.add_argument("--tool", default="generic_tool", help="Tool name")

    # retrieve command
    r_parser = subparsers.add_parser("retrieve", help="Retrieve payload by handle")
    r_parser.add_argument("handle", help="12-character CCR handle")

    # status command
    st_parser = subparsers.add_parser("status", help="Check status of a handle")
    st_parser.add_argument("handle", help="12-character CCR handle")

    # list command
    subparsers.add_parser("list", help="List all stored handles")

    # prune command
    p_parser = subparsers.add_parser("prune", help="Prune entries exceeding max bytes")
    p_parser.add_argument("--max-mb", type=int, default=200, help="Maximum store size in MB")

    args = parser.parse_args()

    if args.command == "store":
        raw = args.payload
        if os.path.exists(raw):
            raw = Path(raw).read_text(encoding="utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = raw
        outcome = store_ex(args.server, args.tool, data)
        if outcome.handle:
            print(json.dumps({"handle": outcome.handle, "bytes": outcome.bytes}, indent=2))
            return 0
        print(f"Error: store failed ({outcome.reason})", file=sys.stderr)
        return 1

    elif args.command == "retrieve":
        status, payload = retrieve_status(args.handle)
        if status == STATUS_OK:
            if isinstance(payload, (dict, list)):
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print(payload)
            return 0
        print(f"Error: {status}", file=sys.stderr)
        return 1

    elif args.command == "status":
        status, _ = retrieve_status(args.handle)
        print(status)
        return 0 if status == STATUS_OK else 1

    elif args.command == "list":
        items = list_stored()
        print(json.dumps(items, indent=2))
        return 0

    elif args.command == "prune":
        store_dir = get_store_dir()
        evict_oldest_if_needed(store_dir, 0, args.max_mb * 1024 * 1024)
        print("Pruning complete.")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
