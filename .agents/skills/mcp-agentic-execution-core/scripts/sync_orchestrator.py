#!/usr/bin/env python3
"""sync_orchestrator.py — Zero-dependency Cross-Agent MCP & Skills Synchronizer.

Synchronizes MCP server configurations and Skill catalogs across multiple AI agents:
Cursor, Windsurf, Claude Code, Claude Desktop, Cline, Roo-Code, Zed, etc.

Key Laws:
- Pure Python standard library (zero external dependencies).
- Windows First-Class: Uses NTFS Junctions (`mklink /J`) without administrator elevation.
- Archive, Never Delete: Conflicting real directories are moved to `_archive/removed/`, never unlinked.
- Non-destructive merging: Preserves existing manually-added servers in each agent's config.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

REPARSE_POINT_ATTR = 0x0400


def get_home() -> Path:
    h = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    return Path(h)


def is_link(path: Path) -> bool:
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    return bool(getattr(st, "st_file_attributes", 0) & REPARSE_POINT_ATTR)


def make_link(src: Path, dst: Path) -> bool:
    src_abs = src.resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        try:
            res = subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(dst), str(src_abs)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return res.returncode == 0
        except (subprocess.TimeoutExpired, OSError) as e:
            sys.stderr.write(f"Warning: Failed to create NTFS junction to '{dst}': {e}\n")
            return False
    else:
        try:
            os.symlink(src_abs, dst, target_is_directory=True)
            return True
        except OSError:
            return False


def archive_path(target: Path, archive_root: Optional[Path] = None) -> Path:
    if archive_root is None:
        archive_root = get_home() / ".mcptoon" / "_archive" / "removed"
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = archive_root / f"{ts}_{target.name}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(target), str(dest))
    return dest


def detect_agent_configs() -> dict[str, Path]:
    home = get_home()
    appdata = Path(os.environ.get("APPDATA") or (home / "AppData" / "Roaming"))

    candidates = {
        "claude_code": home / ".claude.json",
        "claude_desktop_win": appdata / "Claude" / "claude_desktop_config.json",
        "claude_desktop_mac": home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
        "cursor_global": home / ".cursor" / "mcp.json",
        "windsurf": home / ".codeium" / "windsurf" / "mcp_config.json",
        "cline": appdata / "Code" / "User" / "globalStorage" / "saoudrizwan.claude-dev" / "settings" / "cline_mcp_settings.json",
        "roo_code": appdata / "Code" / "User" / "globalStorage" / "rooveterinaryinc.roo-cline" / "settings" / "cline_mcp_settings.json",
        "zed": home / ".config" / "zed" / "settings.json",
    }

    found = {}
    for name, p in candidates.items():
        if p.exists() or p.parent.exists():
            found[name] = p
    return found


def detect_agent_skill_roots() -> dict[str, Path]:
    home = get_home()
    appdata = Path(os.environ.get("APPDATA") or (home / "AppData" / "Roaming"))

    roots = {
        "antigravity": home / ".gemini" / "antigravity" / "skills",
        "cursor": home / ".cursor" / "skills",
        "claude_code": home / ".claude" / "skills",
        "windsurf": home / ".codeium" / "windsurf" / "skills",
    }
    return roots


def sync_servers(config_file: Optional[Path] = None, dry_run: bool = False) -> dict[str, Any]:
    if config_file is None:
        config_file = get_home() / ".mcptoon" / "config.json"

    if not config_file.exists():
        return {"status": "error", "message": f"Central config not found at {config_file}"}

    try:
        source_data = json.loads(config_file.read_text(encoding="utf-8"))
    except Exception as e:
        return {"status": "error", "message": f"Failed to read central config: {e}"}

    source_servers = source_data.get("mcpServers", source_data.get("servers", {}))
    targets = detect_agent_configs()
    report = {"synced": {}, "dry_run": dry_run}

    for agent_name, target_path in targets.items():
        existing = {}
        if target_path.exists():
            try:
                existing = json.loads(target_path.read_text(encoding="utf-8"))
            except Exception:
                existing = {}

        key = "context_servers" if agent_name == "zed" else "mcpServers"
        current_servers = existing.get(key, {})
        # Merge: source_servers take precedence, keep others
        merged_servers = {**current_servers, **source_servers}
        existing[key] = merged_servers

        report["synced"][agent_name] = {
            "path": str(target_path),
            "servers_count": len(merged_servers),
        }

        if not dry_run:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")

    return report


def sync_skills(source_dir: Path, target_dir: Path, dry_run: bool = False, copy_mode: bool = False) -> list[dict[str, Any]]:
    source_dir = source_dir.resolve()
    target_dir = target_dir.resolve()
    actions = []

    if not source_dir.exists():
        return [{"status": "error", "message": f"Source directory {source_dir} does not exist"}]

    skills = [p for p in source_dir.iterdir() if p.is_dir() and not p.name.startswith(".")]

    for skill in skills:
        dest = target_dir / skill.name
        action = {"skill": skill.name, "source": str(skill), "destination": str(dest)}

        if dest.exists():
            if is_link(dest):
                action["status"] = "link_exists"
                actions.append(action)
                continue
            else:
                # Real directory collision: Archive, Never Delete
                action["status"] = "colliding_directory_archived"
                if not dry_run:
                    archived_to = archive_path(dest)
                    action["archived_to"] = str(archived_to)

        if dry_run:
            action["status"] = "planned_copy" if copy_mode else "planned_junction"
        else:
            if copy_mode:
                shutil.copytree(str(skill), str(dest), dirs_exist_ok=True)
                action["status"] = "copied"
            else:
                success = make_link(skill, dest)
                action["status"] = "linked" if success else "link_failed"

        actions.append(action)

    return actions


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency cross-agent MCP and skills synchronizer.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status command
    subparsers.add_parser("status", help="Detect active agent configurations")

    # sync-servers command
    srv_parser = subparsers.add_parser("sync-servers", help="Sync central MCP config to agents")
    srv_parser.add_argument("--config", help="Custom central config.json path")
    srv_parser.add_argument("--dry", action="store_true", help="Dry run only")

    # sync-skills command
    skl_parser = subparsers.add_parser("sync-skills", help="Sync skills source directory to target view")
    skl_parser.add_argument("source", help="Source skills folder")
    skl_parser.add_argument("target", help="Target agent skills folder")
    skl_parser.add_argument("--dry", action="store_true", help="Dry run only")
    skl_parser.add_argument("--copy", action="store_true", help="Force copy instead of link")

    args = parser.parse_args()

    if args.command == "status":
        configs = detect_agent_configs()
        roots = detect_agent_skill_roots()
        print(json.dumps({
            "detected_mcp_configs": {k: str(v) for k, v in configs.items()},
            "detected_skill_roots": {k: str(v) for k, v in roots.items()},
        }, indent=2))
        return 0

    elif args.command == "sync-servers":
        cfg = Path(args.config) if args.config else None
        res = sync_servers(cfg, dry_run=args.dry)
        print(json.dumps(res, indent=2))
        return 0

    elif args.command == "sync-skills":
        src = Path(args.source)
        dst = Path(args.target)
        actions = sync_skills(src, dst, dry_run=args.dry, copy_mode=args.copy)
        print(json.dumps(actions, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
