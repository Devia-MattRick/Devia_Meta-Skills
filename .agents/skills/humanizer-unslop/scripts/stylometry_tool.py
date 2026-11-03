#!/usr/bin/env python3
"""Stylometry Analysis and Secure Style Memory Manager.

Zero-dependency CLI tool (Python 3.9+ standard library only).
Extracts the 17 canonical stylometric signals from author samples and manages
the persistent, numeric-only Style Memory profile under strict OWASP 2026 security controls.

Usage:
    python stylometry_tool.py analyze sample.md
    python stylometry_tool.py save-profile sample.md
    python stylometry_tool.py compare sample1.md sample2.md
    python stylometry_tool.py show-profile
    python stylometry_tool.py clear-profile
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# 1. Stylometric Signal Extraction (17 Metrics)
# ---------------------------------------------------------------------------

_FENCED_CODE = re.compile(r"^```[^\n]*\n[\s\S]*?^```\s*$", re.MULTILINE)
_INLINE_CODE = re.compile(r"`[^`\n]+`")
_URL_PATTERN = re.compile(r"https?://[^\s)>\]]+")
_LATINATE_SUFFIX = re.compile(
    r"\b\w+(?:tion|sion|ment|ance|ence|ity|ize|ise|ious|ative|ción|sión|miento|mienta|ancia|encia|idad|izar|oso|osa|ativo|ativa)s?\b",
    re.IGNORECASE,
)
_CONTRACTION = re.compile(
    r"(?:\b\w+(?:'t|'s|'re|'ve|'ll|'d|'m)\b|\b(?:al|del)\b)",
    re.IGNORECASE,
)
_FIRST_PERSON = re.compile(
    r"\b(?:I|me|my|mine|myself|we|us|our|ours|ourselves|yo|mí|mi|mis|mío|mía|míos|mías|conmigo|nosotros|nosotras|nos|nuestro|nuestra|nuestros|nuestras)\b",
    re.IGNORECASE,
)
_SECOND_PERSON = re.compile(
    r"\b(?:you|your|yours|yourself|yourselves|tú|te|ti|tu|tus|tuyo|tuya|tuyos|tuyas|contigo|vos|vosotros|vosotras|os|usted|ustedes)\b",
    re.IGNORECASE,
)
_PASSIVE_APPROX = re.compile(
    r"(?:\b(?:am|is|are|was|were|been|being)\s+\w+ed\b|\b(?:ser|es|son|fue|fueron|era|eran|sido|siendo)\s+\w+(?:ado|ada|ados|adas|ido|ida|idos|idas)\b)",
    re.IGNORECASE,
)


@dataclass
class StyleProfile:
    sentence_length_mean: float = 0.0
    sentence_length_stdev: float = 0.0
    sentence_length_cv: float = 0.0
    word_length_stdev: float = 0.0
    fragment_rate: float = 0.0
    contraction_rate: float = 0.0
    em_dash_rate: float = 0.0
    semicolon_rate: float = 0.0
    colon_rate: float = 0.0
    parenthetical_rate: float = 0.0
    type_token_ratio: float = 0.0
    avg_commas_per_sentence: float = 0.0
    latinate_ratio: float = 0.0
    first_person_rate: float = 0.0
    second_person_rate: float = 0.0
    passive_voice_approx: float = 0.0
    and_but_opener_rate: float = 0.0

    def to_dict(self) -> dict[str, float]:
        return {k: round(v, 4) for k, v in asdict(self).items()}


def analyze_stylometry(text: str) -> StyleProfile:
    # 1. Strip code and URLs
    clean = _FENCED_CODE.sub(" ", text)
    clean = _INLINE_CODE.sub(" ", clean)
    clean = _URL_PATTERN.sub(" ", clean)

    # 2. Tokenize sentences (Bilingual: .!? and ¿¡)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?¿¡])\s+", clean) if s.strip()]
    if not sentences:
        return StyleProfile()

    # 3. Tokenize words (Bilingual: includes accented characters)
    words_per_sentence = []
    word_mean_lengths = []
    all_words: list[str] = []
    fragments = 0
    and_but_openers = 0
    commas_total = 0

    for s in sentences:
        words = re.findall(r"\b[A-Za-z0-9áéíóúüñÁÉÍÓÚÜÑ'-]+\b", s)
        cnt = len(words)
        words_per_sentence.append(cnt)
        all_words.extend(words)

        if cnt > 0:
            word_mean_lengths.append(sum(len(w) for w in words) / cnt)
        if cnt < 5:
            fragments += 1

        first_word = words[0].lower() if words else ""
        if first_word in ("and", "but", "y", "pero"):
            and_but_openers += 1

        commas_total += s.count(",")

    total_words = len(all_words)
    total_sentences = len(sentences)
    if total_words == 0:
        return StyleProfile()

    per_k = 1000.0 / total_words

    # Statistics
    mu = sum(words_per_sentence) / total_sentences
    var = sum((x - mu) ** 2 for x in words_per_sentence) / (total_sentences - 1) if total_sentences > 1 else 0.0
    stdev = math.sqrt(var)
    cv = stdev / mu if mu > 0 else 0.0

    # Word length stddev (Zipf proxy)
    if len(word_mean_lengths) > 1:
        w_mu = sum(word_mean_lengths) / len(word_mean_lengths)
        w_var = sum((x - w_mu) ** 2 for x in word_mean_lengths) / (len(word_mean_lengths) - 1)
        w_stdev = math.sqrt(w_var)
    else:
        w_stdev = 0.0

    unique_words = len({w.lower() for w in all_words})
    ttr = unique_words / total_words

    latinate_count = sum(1 for w in all_words if _LATINATE_SUFFIX.search(w))
    contraction_count = len(_CONTRACTION.findall(clean))
    first_person_count = len(_FIRST_PERSON.findall(clean))
    second_person_count = len(_SECOND_PERSON.findall(clean))
    passive_count = len(_PASSIVE_APPROX.findall(clean))

    return StyleProfile(
        sentence_length_mean=mu,
        sentence_length_stdev=stdev,
        sentence_length_cv=cv,
        word_length_stdev=w_stdev,
        fragment_rate=fragments / total_sentences,
        contraction_rate=contraction_count * per_k,
        em_dash_rate=clean.count("—") * per_k,
        semicolon_rate=clean.count(";") * per_k,
        colon_rate=clean.count(":") * per_k,
        parenthetical_rate=clean.count("(") * per_k,
        type_token_ratio=ttr,
        avg_commas_per_sentence=commas_total / total_sentences,
        latinate_ratio=latinate_count / total_words,
        first_person_rate=first_person_count * per_k,
        second_person_rate=second_person_count * per_k,
        passive_voice_approx=passive_count * per_k,
        and_but_opener_rate=and_but_openers / total_sentences,
    )

# ---------------------------------------------------------------------------
# 2. Secure Persistent Style Memory (OWASP Agentic Top 10)
# ---------------------------------------------------------------------------

MAX_MEMORY_BYTES = 64 * 1024  # 64 KB ceiling against memory poisoning


def get_memory_file_path() -> Path:
    env = os.environ.get("UNSLOP_STYLE_MEMORY")
    if env:
        return Path(env).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg).expanduser() / "unslop" / "style-memory.json"
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "unslop" / "style-memory.json"
    return Path.home() / ".config" / "unslop" / "style-memory.json"


def save_style_memory(profile: StyleProfile, word_count: int, source_path: str) -> Path:
    target = get_memory_file_path()
    target.parent.mkdir(parents=True, exist_ok=True)

    # Refuse symlinks
    if target.is_symlink() or target.parent.is_symlink():
        raise PermissionError(f"Security refusal: Path '{target}' or its parent is a symlink.")

    payload = {
        "version": 1,
        "profile": profile.to_dict(),
        "sample_words": word_count,
        "saved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": source_path,
    }

    raw_json = json.dumps(payload, indent=2)
    if len(raw_json.encode("utf-8")) > MAX_MEMORY_BYTES:
        raise ValueError("Profile exceeds max allowed size of 64 KB.")

    # Write securely
    target.write_text(raw_json, encoding="utf-8")
    try:
        os.chmod(target, 0o600)
    except OSError:
        pass

    return target


def load_style_memory() -> dict | None:
    target = get_memory_file_path()
    if not target.is_file():
        return None
    if target.is_symlink():
        raise PermissionError(f"Security refusal: Memory file '{target}' is a symlink.")

    size = target.stat().st_size
    if size > MAX_MEMORY_BYTES:
        raise ValueError(f"Security refusal: File size {size} exceeds 64 KB limit.")

    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("version") != 1 or "profile" not in data:
        raise ValueError("Malformed style-memory schema.")
    return data

# ---------------------------------------------------------------------------
# 3. CLI Driver
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Stylometry analysis & Style Memory manager.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Analyze
    p_ana = subparsers.add_parser("analyze", help="Extract 17 stylometric metrics from a sample.")
    p_ana.add_argument("file", help="Sample text file.")
    p_ana.add_argument("--json", action="store_true", help="Output raw JSON.")

    # Save
    p_save = subparsers.add_parser("save-profile", help="Measure sample and persist into Style Memory.")
    p_save.add_argument("file", help="Sample text file.")

    # Compare
    p_comp = subparsers.add_parser("compare", help="Compare two samples signal by signal.")
    p_comp.add_argument("file1", help="Reference sample.")
    p_comp.add_argument("file2", help="Candidate sample.")

    # Show memory
    subparsers.add_parser("show-profile", help="Print active Style Memory profile.")

    # Clear memory
    subparsers.add_parser("clear-profile", help="Delete active Style Memory profile.")

    args = parser.parse_args()

    if args.command == "analyze":
        if args.file == "-":
            text = sys.stdin.read()
            p_name = "<stdin>"
        else:
            p = Path(args.file)
            if not p.is_file():
                sys.stderr.write(f"Error: File not found '{args.file}'\n")
                return 1
            text = p.read_text(encoding="utf-8", errors="ignore")
            p_name = p.name
        prof = analyze_stylometry(text)
        if args.json:
            print(json.dumps(prof.to_dict(), indent=2))
        else:
            print(f"\n📈 Stylometric Profile for '{p_name}':")
            print("--------------------------------------------------")
            for k, v in prof.to_dict().items():
                print(f"  {k:<26}: {v}")

    elif args.command == "save-profile":
        p = Path(args.file)
        if not p.is_file():
            sys.stderr.write(f"Error: File not found '{args.file}'\n")
            return 1
        text = p.read_text(encoding="utf-8", errors="ignore")
        prof = analyze_stylometry(text)
        saved = save_style_memory(prof, len(text.split()), str(p))
        print(f"✅ Style Profile successfully measured and saved to: {saved}")

    elif args.command == "compare":
        p1, p2 = Path(args.file1), Path(args.file2)
        prof1 = analyze_stylometry(p1.read_text(encoding="utf-8", errors="ignore"))
        prof2 = analyze_stylometry(p2.read_text(encoding="utf-8", errors="ignore"))
        d1, d2 = prof1.to_dict(), prof2.to_dict()

        print(f"\n🔍 Comparative Stylometric Matrix:")
        print(f"{'Metric':<26} | {p1.name[:15]:<15} | {p2.name[:15]:<15} | {'Delta':<10}")
        print("-" * 72)
        for k in d1:
            diff = d2[k] - d1[k]
            print(f"{k:<26} | {d1[k]:<15} | {d2[k]:<15} | {diff:+10.3f}")

    elif args.command == "show-profile":
        mem = load_style_memory()
        if not mem:
            print("No active Style Memory profile found.")
            return 0
        print(f"Active Profile (saved: {mem.get('saved_at')} from {mem.get('source')}):")
        print(json.dumps(mem.get("profile"), indent=2))

    elif args.command == "clear-profile":
        mem_path = get_memory_file_path()
        if mem_path.is_file():
            mem_path.unlink()
            print(f"🗑️ Active Style Memory deleted: {mem_path}")
        else:
            print("No Style Memory file exists.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
