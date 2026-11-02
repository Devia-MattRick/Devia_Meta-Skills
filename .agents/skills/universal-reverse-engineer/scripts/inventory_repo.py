#!/usr/bin/env python3
"""
Repository Cartographer & Inventory Auditor (inventory_repo.py)
Part of universal-reverse-engineer skill.
Zero-dependency, pure Python 3 standard library.
Maps codebases, classifies files by role, detects frameworks, and generates coverage matrices.
"""

import sys
import os
import json
from pathlib import Path
from collections import Counter

IGNORE_DIRS = {
    ".git", ".svn", ".hg", "node_modules", "dist", "build", "target", 
    ".turbo", ".cache", "venv", ".venv", "__pycache__", ".idea", ".vscode"
}

CATEGORY_MAP = {
    # Source Code
    ".ts": "source_code", ".tsx": "source_code", ".js": "source_code", ".jsx": "source_code",
    ".mjs": "source_code", ".cjs": "source_code", ".py": "source_code", ".rs": "source_code",
    ".go": "source_code", ".c": "source_code", ".cpp": "source_code", ".cc": "source_code",
    ".h": "source_code", ".hpp": "source_code", ".java": "source_code", ".kt": "source_code",
    ".swift": "source_code", ".cs": "source_code", ".dart": "source_code", ".rb": "source_code",
    ".php": "source_code", ".sol": "source_code", ".wat": "source_code",
    # Documentation & Specifications
    ".md": "documentation", ".txt": "documentation", ".pdf": "documentation", ".rst": "documentation",
    # Configuration & Build
    ".json": "config_data", ".yaml": "config_data", ".yml": "config_data", ".toml": "config_data",
    ".xml": "config_data", ".ini": "config_data", ".env": "config_data",
    # Assets & Media
    ".svg": "asset_media", ".png": "asset_media", ".jpg": "asset_media", ".webp": "asset_media",
    # Compiled Binaries & Packages
    ".exe": "binary_artifact", ".dll": "binary_artifact", ".so": "binary_artifact",
    ".dylib": "binary_artifact", ".node": "binary_artifact", ".wasm": "binary_artifact",
    ".asar": "binary_artifact", ".apk": "binary_artifact", ".aab": "binary_artifact",
    ".zip": "archive", ".tar": "archive", ".gz": "archive"
}

def scan_repository(repo_path, max_entries=200000):
    root = Path(repo_path).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Target path is not a directory: {repo_path}")

    counts = Counter()
    category_counts = Counter()
    category_lines = Counter()
    file_records = []
    framework_signatures = set()

    for dirpath, dirnames, filenames in os.walk(root):
        # Prune ignored directories in-place
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for fname in filenames:
            if len(file_records) >= max_entries:
                break

            fpath = Path(dirpath) / fname
            rel_path = fpath.relative_to(root).as_posix()
            ext = fpath.suffix.lower()
            counts[ext] += 1

            cat = CATEGORY_MAP.get(ext, "other")
            category_counts[cat] += 1

            # Line counting for text/source files
            line_count = 0
            is_test = False
            if cat in ("source_code", "documentation", "config_data"):
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                        line_count = sum(1 for _ in f)
                    category_lines[cat] += line_count
                except Exception:
                    pass

            # Detect test files
            if any(t in fname.lower() for t in [".test.", ".spec.", "_test.", "test_"]):
                is_test = True

            # Detect framework markers
            if fname == "package.json":
                framework_signatures.add("Node.js / JavaScript")
            elif fname in ("Cargo.toml", "Cargo.lock"):
                framework_signatures.add("Rust Cargo")
            elif fname == "go.mod":
                framework_signatures.add("Go Modules")
            elif fname in ("requirements.txt", "pyproject.toml", "Pipfile"):
                framework_signatures.add("Python")
            elif fname in ("pom.xml", "build.gradle", "build.gradle.kts"):
                framework_signatures.add("Java / Android Gradle")
            elif fname.endswith(".csproj") or fname.endswith(".sln"):
                framework_signatures.add(".NET / C#")

            file_records.append({
                "path": rel_path,
                "extension": ext,
                "category": cat,
                "lines": line_count,
                "is_test": is_test,
                "size_bytes": fpath.stat().st_size if fpath.exists() else 0
            })

    total_files = len(file_records)
    total_lines = sum(category_lines.values())
    test_files_count = sum(1 for f in file_records if f["is_test"])

    return {
        "repository_root": str(root),
        "total_files": total_files,
        "total_lines_counted": total_lines,
        "test_files_count": test_files_count,
        "test_ratio": round((test_files_count / total_files * 100), 2) if total_files > 0 else 0,
        "detected_ecosystems": sorted(list(framework_signatures)),
        "category_breakdown": dict(category_counts),
        "lines_breakdown": dict(category_lines),
        "top_extensions": counts.most_common(12),
        "records": file_records
    }

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python inventory_repo.py <repo_directory> [--output-dir <out_dir>] [--json]")
        print("Audits a local codebase, counts files and lines, and classifies architecture.")
        sys.exit(0)

    target_dir = sys.argv[1]
    data = scan_repository(target_dir)

    out_dir = None
    if "--output-dir" in sys.argv:
        idx = sys.argv.index("--output-dir")
        if idx + 1 < len(sys.argv):
            out_dir = Path(sys.argv[idx + 1])
            out_dir.mkdir(parents=True, exist_ok=True)
            # Write inventory.jsonl and summary.json
            summary = {k: v for k, v in data.items() if k != "records"}
            with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2)
            with open(out_dir / "inventory.jsonl", "w", encoding="utf-8") as f:
                for rec in data["records"]:
                    f.write(json.dumps(rec) + "\n")
            print(f"[+] Output written to '{out_dir}': summary.json, inventory.jsonl")

    if "--json" in sys.argv:
        # omit records to keep json payload compact unless redirected
        data.pop("records", None)
        print(json.dumps(data, indent=2))
    else:
        print(f"\n=== Repository Cartography: {data['repository_root']} ===")
        print(f"Total Files: {data['total_files']} | Total Counted Lines: {data['total_lines_counted']}")
        print(f"Test Files: {data['test_files_count']} ({data['test_ratio']}% of total)")
        print(f"Detected Ecosystems: {', '.join(data['detected_ecosystems']) or 'None explicit'}")
        print("\n--- Category Breakdown ---")
        for cat, count in data["category_breakdown"].items():
            lines = data["lines_breakdown"].get(cat, 0)
            print(f"  {cat:<18}: {count:>6} files | {lines:>8} lines")
        print("\n--- Top Extensions ---")
        for ext, count in data["top_extensions"]:
            ext_label = ext if ext else "<no_ext>"
            print(f"  {ext_label:<12}: {count:>6} files")
        print()
