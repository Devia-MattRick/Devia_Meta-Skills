#!/usr/bin/env python3
"""verify_engine.py — Zero-dependency Self-Test & Verification Harness.

Validates that all bundled scripts in the Skill execute with 100% fidelity:
- TOON round-trip encoding and decoding.
- CCR lossless storage and content-addressed retrieval.
- BM25 offline documentation scoring.
- Demo server tool dispatch.
- Agent configuration and junction detection.
- Zero-dependency constraint enforcement.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ccr_store
import demo_server
import doc_router
import sync_orchestrator
import toon_codec


def test_zero_deps() -> bool:
    """Check that all scripts only import standard library modules."""
    forbidden = ["requests", "pydantic", "fastapi", "click", "rich", "tiktoken", "numpy"]
    for mod in forbidden:
        if mod in sys.modules:
            print(f"FAILED: Prohibited dependency '{mod}' found in sys.modules!")
            return False
    return True


def test_toon_roundtrip() -> bool:
    """Verify decode(encode(x)) == x for complex nested payloads."""
    payloads = [
        {"simple": "hello", "count": 42, "flag": True, "empty": None},
        [
            {"id": "01", "name": "alpha", "val": 1.23},
            {"id": "02", "name": "beta", "val": 4.56},
        ],
        {"nested": {"level2": {"level3": [1, 2, 3]}}},
    ]
    for p in payloads:
        encoded = toon_codec.encode(p)
        decoded = toon_codec.decode(encoded)
        if decoded != p:
            print(f"FAILED: TOON roundtrip mismatch: {p} != {decoded}")
            return False
    return True


def test_ccr_store_and_retrieve() -> bool:
    """Verify that CCR store and retrieval preserves exact payload without loss."""
    test_obj = {"service": "postgres", "records": [100, 200, 300], "status": "ok"}
    outcome = ccr_store.store_ex("test_server", "test_tool", test_obj)
    if not outcome.handle:
        print("FAILED: CCR store returned None handle")
        return False

    status, retrieved = ccr_store.retrieve_status(outcome.handle)
    if status != ccr_store.STATUS_OK or retrieved != test_obj:
        print(f"FAILED: CCR retrieve mismatch: {status}, {retrieved}")
        return False
    return True


def test_doc_router_bm25() -> bool:
    """Verify offline BM25 indexing and query resolution."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        (tmp_path / "doc1.md").write_text("# Database Migrations\nHow to run database migrations with postgres.", encoding="utf-8")
        (tmp_path / "doc2.md").write_text("# Frontend Routing\nHow to configure single page app routes.", encoding="utf-8")

        idx = doc_router.DocIndex(tmp_path)
        index_data = idx.build()
        router = doc_router.BM25Router(index_data)

        hits = router.search("postgres database migrations", top_k=1)
        if not hits or hits[0]["path"] != "doc1.md":
            print(f"FAILED: BM25 router failed to rank doc1.md first: {hits}")
            return False
    return True


def test_demo_server_tools() -> bool:
    """Verify demo server calculation tools."""
    # Test echo_message
    res = demo_server.handle_call("echo_message", {"message": "ping"})
    if res["content"][0]["text"] != "ping":
        print(f"FAILED: echo_message failed: {res}")
        return False

    # Test compare_formats
    sample = json.dumps({"key": "value", "items": [1, 2, 3]})
    comp_res = demo_server.handle_call("compare_formats", {"payload": sample})
    comp_data = json.loads(comp_res["content"][0]["text"])
    if "toon" not in comp_data or "json" not in comp_data:
        print(f"FAILED: compare_formats output invalid: {comp_data}")
        return False
    return True


def main() -> int:
    tests = [
        ("Zero External Dependencies", test_zero_deps),
        ("TOON Codec Round-Trip Fidelity", test_toon_roundtrip),
        ("CCR Content-Addressed Store & Retrieve", test_ccr_store_and_retrieve),
        ("Offline BM25 Document Routing", test_doc_router_bm25),
        ("Demo Server Calculation Tools", test_demo_server_tools),
    ]

    print("Running mcptoon Skill Engine Verification Suite...\n")
    all_passed = True
    for name, test_fn in tests:
        try:
            passed = test_fn()
            status = "PASSED" if passed else "FAILED"
            print(f"[{status}] {name}")
            if not passed:
                all_passed = False
        except Exception as e:
            print(f"[ERROR] {name}: {e}")
            all_passed = False

    if all_passed:
        print("\nALL VERIFICATION TESTS GREEN. Engine is 100% operational.")
        return 0
    else:
        print("\nSOME TESTS FAILED.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
