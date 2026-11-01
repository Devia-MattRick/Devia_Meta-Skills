#!/usr/bin/env python3
"""doc_router.py — Zero-dependency Offline BM25 Documentation Router.

Indexes Markdown documentation trees and routes queries directly to the specific
file(s) and chapter(s) worth opening, completely eliminating the need to read
massive doc trees or monolithic CONTEXT.md files into the agent context window.

Zero external dependencies (pure Python standard library, no LLM, no network).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

INDEX_FILENAME = "docs-index.json"

_SKIP_STEMS = frozenset({
    "license",
    "licence",
    "changelog",
    "code_of_conduct",
    "security",
    "notice",
    "authors",
    "contributors",
})

_SKIP_DIRS = frozenset({
    ".git",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "venv",
    ".venv",
})

_HEADING = re.compile(r"^#{1,6}\s+(.+)$", re.M)
_EMPHASIS = re.compile(r"(\*{1,3}|_{1,3}|`+)(.+?)\1")


def _plain(text: str) -> str:
    text = _EMPHASIS.sub(r"\2", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _tokenize(text: str) -> list[str]:
    text = (text or "").lower()
    out = re.findall(r"[a-z0-9][a-z0-9_\-\.]*", text)
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    out += cjk
    out += [cjk[i] + cjk[i + 1] for i in range(len(cjk) - 1)]
    return out


def derive_description(text: str) -> tuple[str, str, list[str]]:
    lines = (text or "").splitlines()
    title = ""
    opening = ""
    triggers: list[str] = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        m = _HEADING.match(stripped)
        if m:
            heading_text = _plain(m.group(1))
            if not title:
                title = heading_text
            triggers.append(heading_text)
        elif not opening and not stripped.startswith("<!--") and not stripped.startswith(">"):
            opening = _plain(stripped)

    desc = opening if opening else title
    if len(desc) > 280:
        desc = desc[:277] + "..."
    return title or "Untitled", desc, triggers


class DocIndex:
    def __init__(self, root_dir: str | Path):
        self.root = Path(root_dir).resolve()
        self.index_file = self.root / INDEX_FILENAME

    def build(self) -> dict[str, Any]:
        docs: list[dict[str, Any]] = []

        for p in self.root.rglob("*.md"):
            if any(part in _SKIP_DIRS for part in p.parts):
                continue
            if p.stem.lower() in _SKIP_STEMS:
                continue

            try:
                rel_path = p.relative_to(self.root).as_posix()
                content = p.read_text(encoding="utf-8", errors="replace")
                title, desc, triggers = derive_description(content)
                docs.append({
                    "path": rel_path,
                    "title": title,
                    "desc": desc,
                    "triggers": triggers,
                    "size_bytes": len(content.encode("utf-8")),
                    "modified": int(p.stat().st_mtime),
                })
            except Exception:
                continue

        index_data = {
            "version": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "root": str(self.root),
            "documents": docs,
        }
        self.index_file.write_text(json.dumps(index_data, indent=2, ensure_ascii=False), encoding="utf-8")
        return index_data

    def load(self) -> dict[str, Any]:
        if not self.index_file.exists():
            return self.build()
        try:
            return json.loads(self.index_file.read_text(encoding="utf-8"))
        except Exception:
            return self.build()


class BM25Router:
    def __init__(self, index_data: dict[str, Any]):
        self.docs = index_data.get("documents", [])
        self.doc_counts: list[Counter] = []
        self.df: Counter = Counter()
        self.n = len(self.docs)

        for d in self.docs:
            text_parts = [
                d.get("path", ""),
                d.get("title", ""),
                d.get("desc", ""),
                " ".join(d.get("triggers", [])),
            ]
            tokens = _tokenize(" ".join(text_parts))
            counts = Counter(tokens)
            self.doc_counts.append(counts)
            for t in counts:
                self.df[t] += 1

        total_tokens = sum(sum(c.values()) for c in self.doc_counts)
        self.avgdl = (total_tokens / self.n) if self.n > 0 else 1.0

    def search(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        if not query or self.n == 0 or top_k <= 0:
            return []

        q_tokens = _tokenize(query)
        k1, b = 1.5, 0.5
        scored: list[tuple[float, dict[str, Any]]] = []

        for idx, d in enumerate(self.docs):
            counts = self.doc_counts[idx]
            dl = sum(counts.values())
            score = 0.0

            for t in q_tokens:
                if t not in counts:
                    continue
                idf = math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                tf = counts[t]
                term_score = idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / self.avgdl))
                score += term_score

            # Boost exact filename or title hits
            q_clean = query.lower()
            if d.get("path", "").lower() in q_clean or q_clean in d.get("path", "").lower():
                score += 3.0
            if d.get("title", "").lower() in q_clean:
                score += 2.0

            if score > 0.0:
                scored.append((score, d))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, d in scored[:top_k]:
            results.append({
                "path": d["path"],
                "title": d["title"],
                "desc": d["desc"],
                "score": round(score, 3),
            })
        return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency offline BM25 document router.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # index command
    idx_parser = subparsers.add_parser("index", help="Index markdown files in directory")
    idx_parser.add_argument("dir", nargs="?", default=".", help="Target documentation directory")

    # resolve command
    res_parser = subparsers.add_parser("resolve", help="Find most relevant files for a question")
    res_parser.add_argument("query", help="Question or search query")
    res_parser.add_argument("--dir", default=".", help="Root directory")
    res_parser.add_argument("--top", type=int, default=3, help="Max results to return")

    # list command
    lst_parser = subparsers.add_parser("list", help="List indexed documents")
    lst_parser.add_argument("--dir", default=".", help="Root directory")

    args = parser.parse_args()

    root_dir = Path(args.dir).resolve()
    idx = DocIndex(root_dir)

    if args.command == "index":
        data = idx.build()
        count = len(data.get("documents", []))
        print(f"Indexed {count} documentation files into {idx.index_file}")
        return 0

    elif args.command == "resolve":
        data = idx.load()
        router = BM25Router(data)
        hits = router.search(args.query, top_k=args.top)
        if not hits:
            print("No matching documentation found.")
            return 0
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return 0

    elif args.command == "list":
        data = idx.load()
        for doc in data.get("documents", []):
            print(f"- {doc['path']}: {doc['title']}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
