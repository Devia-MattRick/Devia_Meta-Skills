#!/usr/bin/env python3
"""
Portability & Export Helper (export_skill.py)
Part of universal-reverse-engineer skill.
Allows transferring this standalone skill to any other repository or global agent directory.
"""

import sys
import os
import shutil
import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

def export_to_directory(dest_path):
    dest = Path(dest_path).resolve()
    target_skill_dir = dest / "universal-reverse-engineer" if dest.name != "universal-reverse-engineer" else dest
    
    # Exclude temp files and cache
    def ignore_patterns(dir_path, names):
        return [n for n in names if n in ("__pycache__", ".pytest_cache", ".git") or n.endswith(".pyc")]

    print(f"[*] Copying universal-reverse-engineer to: {target_skill_dir}")
    shutil.copytree(SKILL_DIR, target_skill_dir, ignore=ignore_patterns, dirs_exist_ok=True)
    print(f"[+] Skill successfully deployed to '{target_skill_dir}'.")
    return target_skill_dir

def export_to_zip(zip_output_path=None):
    if not zip_output_path:
        zip_output_path = SKILL_DIR.parent / "universal-reverse-engineer.zip"
    else:
        zip_output_path = Path(zip_output_path).resolve()

    print(f"[*] Packaging universal-reverse-engineer into: {zip_output_path}")
    with zipfile.ZipFile(zip_output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(SKILL_DIR):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache", ".git")]
            for file in files:
                if file.endswith(".pyc"):
                    continue
                file_path = Path(root) / file
                archive_rel_path = Path("universal-reverse-engineer") / file_path.relative_to(SKILL_DIR)
                zf.write(file_path, archive_rel_path.as_posix())

    print(f"[+] ZIP bundle created: {zip_output_path} ({round(zip_output_path.stat().st_size / 1024, 2)} KiB)")
    return zip_output_path

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage:")
        print("  python export_skill.py --dest <target_directory>")
        print("  python export_skill.py --zip [output_bundle.zip]")
        print("  python export_skill.py --global (Installs to Antigravity global skills)")
        sys.exit(0)

    arg = sys.argv[1]
    if arg == "--dest":
        if len(sys.argv) < 3:
            print("Error: Specify destination directory.", file=sys.stderr)
            sys.exit(1)
        export_to_directory(sys.argv[2])
    elif arg == "--zip":
        zip_dest = sys.argv[2] if len(sys.argv) >= 3 else None
        export_to_zip(zip_dest)
    elif arg == "--global":
        home = Path.home()
        global_skill_dir = home / ".gemini" / "antigravity" / "skills"
        global_skill_dir.mkdir(parents=True, exist_ok=True)
        export_to_directory(global_skill_dir)
