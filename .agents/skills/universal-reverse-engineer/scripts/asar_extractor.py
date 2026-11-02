#!/usr/bin/env python3
"""
Autonomous Electron ASAR Unpacker & Inspector (asar_extractor.py)
Part of universal-reverse-engineer skill.
Zero-dependency, pure Python 3 standard library.
"""

import sys
import os
import struct
import json
from pathlib import Path

def read_asar_header(file_path):
    p = Path(file_path)
    if not p.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(p, "rb") as f:
        # Read the 16-byte fixed Chromium Pickle prefix
        prefix = f.read(16)
        if len(prefix) < 16:
            raise ValueError("File is too small to be a valid ASAR archive.")

        magic = struct.unpack_from("<I", prefix, 0)[0]
        if magic != 4:
            raise ValueError(f"Invalid ASAR pickle magic: expected 4, got {magic}")

        header_bytes = struct.unpack_from("<I", prefix, 4)[0]
        payload_bytes = struct.unpack_from("<I", prefix, 8)[0]
        json_bytes = struct.unpack_from("<I", prefix, 12)[0]

        if header_bytes <= 0 or json_bytes <= 0:
            raise ValueError("Corrupt ASAR header: non-positive size extents.")

        # Read JSON string
        raw_json = f.read(json_bytes)
        if len(raw_json) < json_bytes:
            raise ValueError("Premature EOF while reading ASAR JSON header.")

        try:
            header_json = json.loads(raw_json.decode("utf-8"))
        except Exception as e:
            raise ValueError(f"Failed to decode ASAR JSON file tree: {e}")

        # Data content begins after 8 + header_bytes
        data_base_offset = 8 + header_bytes

        return {
            "header_bytes": header_bytes,
            "json_bytes": json_bytes,
            "data_base_offset": data_base_offset,
            "tree": header_json
        }

def flatten_asar_tree(node, current_path=""):
    files = []
    dirs = []
    file_map = node.get("files", {})
    for name, item in file_map.items():
        rel_path = f"{current_path}/{name}" if current_path else name
        if "files" in item:
            dirs.append(rel_path)
            sub_files, sub_dirs = flatten_asar_tree(item, rel_path)
            files.extend(sub_files)
            dirs.extend(sub_dirs)
        else:
            offset = int(item.get("offset", 0))
            size = int(item.get("size", 0))
            unpacked = item.get("unpacked", False)
            files.append({
                "path": rel_path,
                "size": size,
                "offset": offset,
                "unpacked": unpacked
            })
    return files, dirs

def extract_asar(archive_path, output_dir, filter_pattern=None):
    archive_info = read_asar_header(archive_path)
    base_offset = archive_info["data_base_offset"]
    files, dirs = flatten_asar_tree(archive_info["tree"])

    out_p = Path(output_dir)
    out_p.mkdir(parents=True, exist_ok=True)

    extracted_count = 0
    total_bytes = 0

    with open(archive_path, "rb") as f:
        for file_entry in files:
            rel = file_entry["path"]
            if filter_pattern and filter_pattern not in rel:
                continue

            target_file_path = out_p / rel
            target_file_path.parent.mkdir(parents=True, exist_ok=True)

            if file_entry["unpacked"]:
                # File is unpacked next to asar in archive_path.unpacked/
                unpacked_source = Path(str(archive_path) + ".unpacked") / rel
                if unpacked_source.is_file():
                    with open(unpacked_source, "rb") as sf, open(target_file_path, "wb") as df:
                        df.write(sf.read())
                    extracted_count += 1
                    total_bytes += file_entry["size"]
                continue

            # Seek to actual file offset
            abs_offset = base_offset + file_entry["offset"]
            f.seek(abs_offset)
            data = f.read(file_entry["size"])
            with open(target_file_path, "wb") as df:
                df.write(data)

            extracted_count += 1
            total_bytes += len(data)

    return {
        "extracted_files": extracted_count,
        "total_bytes": total_bytes,
        "output_directory": str(out_p.resolve())
    }

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage:")
        print("  python asar_extractor.py <app.asar> --list")
        print("  python asar_extractor.py <app.asar> --extract <output_dir> [--filter <keyword>]")
        print("  python asar_extractor.py <app.asar> --info")
        sys.exit(0)

    asar_file = sys.argv[1]
    try:
        header_data = read_asar_header(asar_file)
    except Exception as e:
        print(f"Error reading ASAR archive: {e}", file=sys.stderr)
        sys.exit(1)

    if "--info" in sys.argv or (len(sys.argv) == 2):
        files, dirs = flatten_asar_tree(header_data["tree"])
        total_size = sum(f["size"] for f in files)
        print(f"\n=== ASAR Archive Metadata: {Path(asar_file).name} ===")
        print(f"Header Size: {header_data['header_bytes']} bytes")
        print(f"JSON Extent: {header_data['json_bytes']} bytes")
        print(f"Data Base Offset: {header_data['data_base_offset']} bytes")
        print(f"Total Files: {len(files)}")
        print(f"Total Directories: {len(dirs)}")
        print(f"Total Unpacked Payload: {total_size} bytes ({round(total_size / (1024*1024), 2)} MiB)")

        # Look for package.json or main file
        main_files = [f["path"] for f in files if f["path"] in ("package.json", "main.js", "index.js", "background.js")]
        if main_files:
            print(f"Key Entrypoints Detected: {', '.join(main_files)}")
        print()

    elif "--list" in sys.argv:
        files, _ = flatten_asar_tree(header_data["tree"])
        print(f"{'SIZE (bytes)':<12} | {'UNPACKED':<8} | PATH")
        print("-" * 60)
        for f in files:
            print(f"{f['size']:<12} | {str(f['unpacked']):<8} | {f['path']}")
        print(f"\nTotal: {len(files)} file(s)")

    elif "--extract" in sys.argv:
        idx = sys.argv.index("--extract")
        if idx + 1 >= len(sys.argv):
            print("Error: Missing output directory for --extract", file=sys.stderr)
            sys.exit(1)
        out_dir = sys.argv[idx + 1]
        filter_pat = None
        if "--filter" in sys.argv:
            f_idx = sys.argv.index("--filter")
            if f_idx + 1 < len(sys.argv):
                filter_pat = sys.argv[f_idx + 1]

        res = extract_asar(asar_file, out_dir, filter_pat)
        print(f"[+] Successfully extracted {res['extracted_files']} file(s) ({res['total_bytes']} bytes) to '{res['output_directory']}'.")
