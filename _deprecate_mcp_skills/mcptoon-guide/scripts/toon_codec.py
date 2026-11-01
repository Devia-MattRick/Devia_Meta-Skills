#!/usr/bin/env python3
"""toon_codec.py — Zero-dependency TOON (Token-Oriented Object Notation) Codec and Benchmarker.

Conforms to TOON spec v4.1 / v1.1.
Zero external dependencies (pure Python standard library).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Optional

# Enable relative import of vendored _toon
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    from _toon.encoder import encode as _encode
    from _toon.decoder import decode as _decode
except ImportError:
    from mcptoon._toon.encoder import encode as _encode
    from mcptoon._toon.decoder import decode as _decode


def encode(value: Any, indent: int = 2, delimiter: str = ",") -> str:
    """Encode a Python/JSON structure into TOON format."""
    return _encode(value, {"indent": indent, "delimiter": delimiter})


def decode(text: str) -> Any:
    """Decode a TOON formatted string into Python objects."""
    return _decode(text)


def estimate_tokens(text: str) -> int:
    """Estimate token count for LLM BPE tokenizers without external dependencies.
    
    Heuristic calibrated against OpenAI cl100k_base / o200k_base:
    - Average ~3.7 - 4.0 chars per token for English prose / code.
    - Delimiter density adjustment for JSON / YAML.
    """
    if not text:
        return 0
    # Baseline character heuristic
    char_len = len(text)
    words = len(text.split())
    # Blend character count and whitespace tokenization
    estimated = math.ceil((char_len * 0.23) + (words * 0.15))
    return max(1, estimated)


def compare(data: Any) -> dict[str, Any]:
    """Compare JSON, TOON and Compact representations for a given data object."""
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    toon_str = encode(data)
    compact_json = json.dumps(data, separators=(",", ":"), ensure_ascii=False)

    json_tok = estimate_tokens(json_str)
    toon_tok = estimate_tokens(toon_str)
    compact_tok = estimate_tokens(compact_json)

    saved_vs_json = round((1.0 - (toon_tok / max(1, json_tok))) * 100, 1)

    return {
        "json": {
            "characters": len(json_str),
            "estimated_tokens": json_tok,
        },
        "toon": {
            "characters": len(toon_str),
            "estimated_tokens": toon_tok,
            "saving_vs_json_percent": saved_vs_json,
        },
        "compact_json": {
            "characters": len(compact_json),
            "estimated_tokens": compact_tok,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="TOON format encoder, decoder and token comparison tool.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Encode command
    enc_parser = subparsers.add_parser("encode", help="Encode JSON to TOON")
    enc_parser.add_argument("input", help="JSON string or file path")
    enc_parser.add_argument("--indent", type=int, default=2, help="Indentation spaces")

    # Decode command
    dec_parser = subparsers.add_parser("decode", help="Decode TOON to JSON")
    dec_parser.add_argument("input", help="TOON string or file path")

    # Compare command
    comp_parser = subparsers.add_parser("compare", help="Compare JSON vs TOON sizes and token savings")
    comp_parser.add_argument("input", help="JSON string or file path")

    # Estimate command
    est_parser = subparsers.add_parser("estimate", help="Estimate tokens for text")
    est_parser.add_argument("input", help="Text or file path")

    args = parser.parse_args()

    def get_content(raw: str) -> str:
        if os.path.exists(raw):
            return Path(raw).read_text(encoding="utf-8")
        return raw

    content = get_content(args.input)

    if args.command == "encode":
        data = json.loads(content)
        print(encode(data, indent=args.indent))
        return 0

    elif args.command == "decode":
        decoded = decode(content)
        print(json.dumps(decoded, indent=2, ensure_ascii=False))
        return 0

    elif args.command == "compare":
        data = json.loads(content)
        report = compare(data)
        print(json.dumps(report, indent=2))
        return 0

    elif args.command == "estimate":
        tokens = estimate_tokens(content)
        print(f"Characters: {len(content)} | Estimated tokens: {tokens}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
