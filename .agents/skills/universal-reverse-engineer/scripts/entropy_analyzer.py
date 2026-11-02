#!/usr/bin/env python3
"""
Sliding-Window Shannon Entropy Analyzer (entropy_analyzer.py)
Part of universal-reverse-engineer skill.
Zero-dependency, pure Python 3 standard library.
"""

import sys
import os
import math
import json
from pathlib import Path

# Ensure UTF-8 output if supported
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def compute_chunk_entropy(chunk):
    if not chunk:
        return 0.0
    counts = [0] * 256
    for b in chunk:
        counts[b] += 1
    entropy = 0.0
    total = len(chunk)
    for c in counts:
        if c > 0:
            p = c / total
            entropy -= p * math.log2(p)
    return entropy

def analyze_entropy(file_path, block_size=2048, step=2048):
    p = Path(file_path)
    if not p.is_file():
        return {"error": f"File not found: {file_path}"}

    file_size = p.stat().st_size
    if file_size == 0:
        return {"error": "File is empty"}

    blocks = []
    high_entropy_spans = []
    current_high_span = None

    with open(p, 'rb') as f:
        offset = 0
        while True:
            chunk = f.read(block_size)
            if not chunk:
                break
            ent = compute_chunk_entropy(chunk)
            blocks.append({
                "offset": offset,
                "size": len(chunk),
                "entropy": round(ent, 3)
            })

            # High entropy threshold for encryption/packing is typically >= 7.2
            if ent >= 7.2:
                if current_high_span is None:
                    current_high_span = {"start_offset": offset, "end_offset": offset + len(chunk), "peak_entropy": ent}
                else:
                    current_high_span["end_offset"] = offset + len(chunk)
                    current_high_span["peak_entropy"] = max(current_high_span["peak_entropy"], ent)
            else:
                if current_high_span is not None:
                    high_entropy_spans.append(current_high_span)
                    current_high_span = None

            offset += len(chunk)
            if len(chunk) < block_size:
                break

    if current_high_span is not None:
        high_entropy_spans.append(current_high_span)

    # Calculate overall statistics
    all_entropies = [b["entropy"] for b in blocks]
    avg_entropy = sum(all_entropies) / len(all_entropies) if all_entropies else 0.0
    max_entropy = max(all_entropies) if all_entropies else 0.0
    min_entropy = min(all_entropies) if all_entropies else 0.0

    return {
        "file_name": p.name,
        "file_size": file_size,
        "block_size": block_size,
        "total_blocks": len(blocks),
        "avg_entropy": round(avg_entropy, 3),
        "max_entropy": round(max_entropy, 3),
        "min_entropy": round(min_entropy, 3),
        "high_entropy_regions_count": len(high_entropy_spans),
        "high_entropy_regions": high_entropy_spans,
        "is_likely_packed_or_encrypted": avg_entropy > 7.1 or len(high_entropy_spans) > 0,
        "blocks": blocks
    }

def print_ascii_sparkline(blocks, max_cols=60):
    if not blocks:
        return ""
    step = max(1, len(blocks) // max_cols)
    spark_chars = [".", "_", "-", "=", "+", "*", "%", "#", "@"]
    line = []
    for i in range(0, len(blocks), step):
        subset = [b["entropy"] for b in blocks[i:i+step]]
        val = sum(subset) / len(subset)
        idx = int((val / 8.0) * (len(spark_chars) - 1))
        idx = max(0, min(len(spark_chars) - 1, idx))
        line.append(spark_chars[idx])
    return "".join(line)

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python entropy_analyzer.py <file_path> [--block-size 2048] [--json]")
        print("Scans file with a sliding window to pinpoint packed/encrypted regions.")
        sys.exit(0)

    target = sys.argv[1]
    block_sz = 2048
    if "--block-size" in sys.argv:
        idx = sys.argv.index("--block-size")
        if idx + 1 < len(sys.argv):
            block_sz = int(sys.argv[idx + 1])

    report = analyze_entropy(target, block_size=block_sz)

    if "--json" in sys.argv:
        print(json.dumps(report, indent=2))
    else:
        print(f"\n=== Entropy Analysis: {report.get('file_name', target)} ===")
        print(f"File Size: {report.get('file_size')} bytes | Block Size: {report.get('block_size')} bytes")
        print(f"Avg Entropy: {report.get('avg_entropy')} / 8.0 | Max: {report.get('max_entropy')} | Min: {report.get('min_entropy')}")
        print(f"Packed/Encrypted Indicator: {'YES (High probability)' if report.get('is_likely_packed_or_encrypted') else 'NO (Normal uncompressed/plain)'}")
        print(f"ASCII Sparkline: [{print_ascii_sparkline(report.get('blocks', []))}] (Scale: . _ - = + * % # @)")

        regions = report.get("high_entropy_regions", [])
        if regions:
            print(f"\n[!] Detected {len(regions)} High-Entropy Region(s) (>= 7.2):")
            for idx, r in enumerate(regions[:10], 1):
                sz = r['end_offset'] - r['start_offset']
                print(f"  {idx}. Offset {hex(r['start_offset'])} - {hex(r['end_offset'])} ({sz} bytes) - Peak: {r['peak_entropy']}")
            if len(regions) > 10:
                print(f"  ... and {len(regions) - 10} more.")
        else:
            print("\nNo sustained high-entropy blocks detected.")
        print()
