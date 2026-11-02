#!/usr/bin/env python3
"""
Semantic String Harvester (string_harvester.py)
Part of universal-reverse-engineer skill.
Zero-dependency, pure Python 3 standard library.
Extracts ASCII & UTF-16 strings and classifies endpoints, paths, keys, and tokens.
"""

import sys
import os
import re
import json
from pathlib import Path

# Common regular expressions for semantic extraction
RE_PATTERNS = {
    "url": re.compile(r'https?://[a-zA-Z0-9_\-\.:]+(?:/[a-zA-Z0-9_\-\./\?%&=#~]*)?'),
    "api_endpoint": re.compile(r'/(?:api|v[0-9]|rest|graphql|auth|webhook|oauth)/[a-zA-Z0-9_\-\./]+'),
    "ipv4": re.compile(r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b'),
    "uuid": re.compile(r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b'),
    "file_path_posix": re.compile(r'/(?:bin|etc|lib|usr|var|app|src|home|opt)/[a-zA-Z0-9_\-\./]+'),
    "file_path_win": re.compile(r'[a-zA-Z]:\\(?:[a-zA-Z0-9_\-]+\\)+[a-zA-Z0-9_\-\.]+'),
    "bearer_or_key": re.compile(r'(?:bearer\s+[a-zA-Z0-9_\-\.=]+|eyJ[a-zA-Z0-9_\-]{10,}\.eyJ[a-zA-Z0-9_\-]{10,}\.[a-zA-Z0-9_\-]*)', re.IGNORECASE)
}

def extract_ascii_strings(data, min_len=5):
    pattern = re.compile(b'[\x20-\x7E]{' + str(min_len).encode() + b',}')
    results = []
    for match in pattern.finditer(data):
        results.append({
            "offset": match.start(),
            "encoding": "ascii",
            "value": match.group().decode('ascii', errors='ignore')
        })
    return results

def extract_utf16_strings(data, min_len=5):
    # Matches printable ASCII characters separated by null bytes (UTF-16LE)
    pattern_le = re.compile(b'(?:[\x20-\x7E]\x00){' + str(min_len).encode() + b',}')
    results = []
    for match in pattern_le.finditer(data):
        try:
            val = match.group().decode('utf-16le', errors='ignore')
            results.append({
                "offset": match.start(),
                "encoding": "utf-16le",
                "value": val
            })
        except Exception:
            pass
    return results

def harvest_strings(file_path, min_len=5):
    p = Path(file_path)
    if not p.is_file():
        raise FileNotFoundError(f"Target file not found: {file_path}")

    with open(p, 'rb') as f:
        data = f.read()

    ascii_strings = extract_ascii_strings(data, min_len)
    utf16_strings = extract_utf16_strings(data, min_len)
    all_strings = sorted(ascii_strings + utf16_strings, key=lambda x: x["offset"])

    classified = {k: [] for k in RE_PATTERNS}
    classified["interesting_candidates"] = []

    seen = set()
    for s in all_strings:
        val = s["value"].strip()
        if not val or val in seen:
            continue
        seen.add(val)

        matched_any = False
        for category, regex in RE_PATTERNS.items():
            if regex.search(val):
                classified[category].append({"offset": s["offset"], "encoding": s["encoding"], "value": val})
                matched_any = True

        if not matched_any and len(val) >= 8:
            # Check for suspicious tokens, functions, or variable names
            if any(term in val.lower() for term in ["pass", "token", "secret", "auth", "key", "cert", "admin", "debug"]):
                classified["interesting_candidates"].append({"offset": s["offset"], "encoding": s["encoding"], "value": val})

    return {
        "file_name": p.name,
        "total_extracted": len(all_strings),
        "unique_extracted": len(seen),
        "classifications": classified,
        "all_strings": all_strings
    }

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python string_harvester.py <target_file> [--min-len 5] [--category <cat>] [--json]")
        print(f"Categories: {', '.join(RE_PATTERNS.keys())}, interesting_candidates")
        sys.exit(0)

    target = sys.argv[1]
    min_length = 5
    if "--min-len" in sys.argv:
        idx = sys.argv.index("--min-len")
        if idx + 1 < len(sys.argv):
            min_length = int(sys.argv[idx + 1])

    result = harvest_strings(target, min_length)

    if "--json" in sys.argv:
        # Don't dump full string array in json unless specifically requested
        if "--all" not in sys.argv:
            result.pop("all_strings", None)
        print(json.dumps(result, indent=2))
    else:
        print(f"\n=== Semantic String Harvest: {result['file_name']} ===")
        print(f"Total Strings: {result['total_extracted']} (Unique: {result['unique_extracted']})")
        print("=" * 60)

        selected_cat = None
        if "--category" in sys.argv:
            idx = sys.argv.index("--category")
            if idx + 1 < len(sys.argv):
                selected_cat = sys.argv[idx + 1]

        for cat, items in result["classifications"].items():
            if selected_cat and cat != selected_cat:
                continue
            if items:
                print(f"\n--- {cat.upper()} ({len(items)} found) ---")
                for it in items[:15]:
                    print(f"  [{hex(it['offset'])}] ({it['encoding']}) {it['value']}")
                if len(items) > 15:
                    print(f"  ... and {len(items) - 15} more.")
        print()
