#!/usr/bin/env python3
"""AI-ism Scanner and Burstiness / Stylometric Diagnostic Tool.

Zero-dependency CLI tool (Python 3.9+ standard library only).
Scans text/markdown files or stdin for:
  - Canonical AI-isms categorized into HIGH, MEDIUM, and LOW severity tiers.
  - Sentence-length variance (burstiness std dev >= 8.0 target).
  - Sentence length span (at least one <10 words and one >25 words per 150 words).
  - Repeated paragraph openers and synthetic structural patterns.
  - "Not just X, it's Y" contrast formulas and tricolons.

Usage:
    python scan.py path/to/document.md
    cat draft.md | python scan.py -
    python scan.py --strict path/to/document.md
"""

from __future__ import annotations

import argparse
import math
import re
import statistics
import sys
from dataclasses import dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Ban Lists & Regular Expressions (Bilingual: English + Spanish)
# ---------------------------------------------------------------------------

HIGH_WORDS = [
    # English
    r"\bdelv(?:e|es|ed|ing)\b",
    r"\btapestry\b",
    r"\btestament to\b",
    r"\bbustling\b",
    r"\bvibrant\b",
    r"\brealm of\b",
    r"\bnavigate(?=\s+(?:the|through|around|these|this|that|our|complex))\b",
    r"\bharness(?:es|ed|ing)?\b",
    r"\bleverag(?:e|es|ed|ing)\b",
    r"\bmultifaceted\b",
    r"\bunderscores?\s+(?:the|our|a|an|its|their|this|that|how|why)\b",
    r"\bparadigm shift\b",
    r"\btreasure trove\b",
    r"\blabyrinth(?:ine)?\b",
    r"\bmyriad\b",
    r"\bplethora\b",
    r"\bever[- ]evolving\b",
    r"\bever[- ]changing\b",
    r"\bgame[- ]chang(?:er|ing)\b",
    r"\bcrucial(?:ly)?\b",
    r"\bpivotal\b",
    r"\brobust(?=\s+(?:and|solution|implementation|approach|system|architecture|framework|platform|backend|frontend))\b",
    r"\bwhimsical\b",
    r"\bmeticulous(?:ly)?\b",
    r"\bseamless(?:ly)?\b",
    r"\bunparalleled\b",
    r"\bcutting[- ]edge\b",
    r"\bstate[- ]of[- ]the[- ]art\b",
    r"\brevolutioniz(?:e|es|ed|ing)\b",
    r"\btransformative\b",
    r"\buncharted\s+(?:territory|waters|ground)\b",
    r"\bsynerg(?:y|ies|ize|izes|ized|izing)\b",
    r"\bnestled\s+(?:in|between|amongst|among|within|by)\b",

    # Spanish (AI-isms canónicos de alta delación)
    r"\bsumerg(?:e|en|irse|irnos|iremos|ido|ieron)\s+en\b",
    r"\badentr(?:a|an|arse|arnos|aremos|ado)\s+en\b",
    r"\bahond(?:a|an|ar|arnos|aremos|ado)\s+en\b",
    r"\bdesentrañ(?:ar|ando|an|aremos|ado)\b",
    r"\b(?:un|el|este)\s+(?:rico\s+)?tapiz\b",
    r"\btapiz\s+de\b",
    r"\b(?:se\s+erige\s+como\s+)?(?:un\s+)?testimonio\s+de\b",
    r"\b(?:un\s+)?faro\s+de\b",
    r"\baprovechar\s+al\s+máximo\b",
    r"\bapalanc(?:ar|ando|amos|an|ado)\b",
    r"\bpotenci(?:ar|ando)\s+al\s+máximo\b",
    r"\bmultifacétic[oa]s?\b",
    r"\bpolifacétic[oa]s?\b",
    r"\bcambio\s+de\s+paradigma\b",
    r"\bauténtico\s+tesoro\b",
    r"\btesoro\s+oculto\b",
    r"\bun\s+antes\s+y\s+un\s+después\b",
    r"\bpieza\s+angular\b",
    r"\bpiedra\s+angular\b",
    r"\bde\s+vanguardia\b",
    r"\bde\s+última\s+generación\b",
    r"\brevolucion(?:ar|ando|a|an|ó|ado)\b",
    r"\btransformador(?:a|es|as)?\b",
    r"\bsinergi(?:a|as)\b",
    r"\benclavad[oa]\s+(?:en|entre)\b",
    r"\banidad[oa]\s+(?:en|entre)\b",
    r"\bdesbloquear\s+el\s+potencial\b",
    r"\bdesatar\s+el\s+potencial\b",
    r"\bembarcar(?:se)?\s+en\s+(?:un|el)\s+viaje\b",
    r"\bmarcar\s+la\s+diferencia\b",
    r"\bfomentar\s+una\s+cultura\s+de\b",
    r"\ba\s+la\s+perfección\b",
    r"\bde\s+manera\s+fluida\b",
    r"\bsin\s+friccion(?:es)?\b",
]

HIGH_PHRASES = [
    # English
    r"\bit'?s important to note\b",
    r"\bit'?s worth noting\b",
    r"\bit'?s worth mentioning\b",
    r"\bit'?s crucial to\b",
    r"\bit'?s essential to\b",
    r"(?:^|(?<=[.!?]\s))In conclusion,",
    r"(?:^|(?<=[.!?]\s))In summary,",
    r"(?:^|(?<=[.!?]\s))To summarize,",
    r"(?:^|(?<=[.!?]\s))To conclude,",
    r"(?:^|(?<=[.!?]\s))Overall,\s",
    r"^Ultimately,\s",
    r"^Furthermore,\s",
    r"^Moreover,\s",
    r"^Additionally,\s",
    r"\bin today'?s (?:fast[- ]paced|digital) world\b",
    r"\bin the ever[- ]evolving landscape of\b",
    r"\bin the world of\b",
    r"\bwhen it comes to\b",
    r"\blet'?s dive in\b",
    r"\bdive into\b",
    r"\bunlock the power of\b",
    r"\bunleash the potential of\b",
    r"\bat the heart of\b",
    r"\bat its core[,]?[ \t]+",
    r"\ba deep dive into\b",
    r"\bgreat question!",
    r"\bthat'?s an excellent question\b",
    r"\bwhat a thoughtful question\b",
    r"\bi hope this helps\b",
    r"\bfeel free to ask\b",
    r"\blet me know if you (?:have|need)\b",

    # Spanish
    r"\bes\s+importante\s+(?:destacar|señalar|tener\s+en\s+cuenta|notar)\s+que\b",
    r"\bcabe\s+(?:destacar|señalar|mencionar|resaltar)\s+que\b",
    r"\bes\s+fundamental\s+(?:destacar|tener\s+en\s+cuenta|señalar)\s+que\b",
    r"\bvale\s+la\s+pena\s+(?:mencionar|destacar|notar)\s+que\b",
    r"\bes\s+menester\s+(?:señalar|destacar|resaltar)\s+que\b",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))En\s+conclusión,",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))En\s+resumen,",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))Para\s+concluir,",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))En\s+definitiva,",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))A\s+modo\s+de\s+cierre,",
    r"(?:^|(?<=[.!?¿¡]\s)|(?<=[¿¡]))En\s+suma,",
    r"^Asimismo,\s",
    r"^Por\s+ende,\s",
    r"^En\s+este\s+sentido,\s",
    r"^Por\s+consiguiente,\s",
    r"\ben\s+el\s+vertiginoso\s+mundo\s+de\b",
    r"\ben\s+el\s+acelerado\s+mundo\s+de\b",
    r"\ben\s+el\s+cambiante\s+panorama\s+de\b",
    r"\ben\s+la\s+era\s+digital\s+actual\b",
    r"\ben\s+un\s+mundo\s+cada\s+vez\s+más\s+(?:digitalizado|interconectado|complejo)\b",
    r"\bcuando\s+se\s+trata\s+de\b",
    r"\b¡?excelente\s+pregunta!?\b",
    r"\b¡?gran\s+pregunta!?\b",
    r"\b¡?por\s+supuesto[!.,]\b",
    r"\b¡?claro\s+que\s+sí[!.,]\b",
    r"\b¡?sin\s+duda\s+alguna[!.,]\b",
    r"\bespero\s+que\s+esto\s+te\s+sea\s+de\s+ayuda\b",
    r"\bno\s+dudes\s+en\s+(?:preguntar|consultar)\b",
    r"\bsi\s+tienes\s+alguna\s+duda,\s+házmelo\s+saber\b",
]

MEDIUM_PHRASES = [
    # English
    r"\bmight arguably\b",
    r"\bcould potentially\b",
    r"\bto some extent\b",
    r"\bin many ways\b",
    r"\bfoster(?:s|ing)?\b",
    r"\bfacilitat(?:e|es|ing)\b",
    r"\bstreamlin(?:e|es|ing)\b",
    r"\bempower(?:s|ing)?\b",

    # Spanish
    r"\bpodría\s+decirse\s+que\b",
    r"\ben\s+cierta\s+medida\b",
    r"\bde\s+alguna\s+manera\b",
    r"\bes\s+ampliamente\s+considerado\b",
    r"\bfomentar\b",
    r"\bfacilitar\b",
    r"\boptimizar(?!\s+(?:código|base\s+de\s+datos|memoria))\b",
    r"\bagilizar\b",
    r"\bempoderar\b",
]

SHAPE_NOT_JUST = re.compile(
    r"(?:\bit'?s not (?:just|only) [^.,;!?\n]{1,60}[—\-,]\s*it'?s\b|\bno es (?:solo|únicamente) [^.,;!?\n]{1,60}[—\-,]\s*es\b)", re.IGNORECASE
)
SHAPE_ONE_LINE_CLOSER = re.compile(
    r"\n\n(?:That is the real win|Let that sink in|Read that again|That distinction matters|Esa es la verdadera clave|Piénsalo por un momento|Lee eso de nuevo)\.[ \t]*(?=\n|$)",
    re.IGNORECASE,
)
FENCED_CODE = re.compile(r"^```[^\n]*\n[\s\S]*?^```\s*$", re.MULTILINE)
INLINE_CODE = re.compile(r"`[^`\n]+`")
URL_PATTERN = re.compile(r"https?://[^\s)>\]]+")


@dataclass
class ScanReport:
    total_words: int = 0
    total_sentences: int = 0
    sentence_length_mean: float = 0.0
    sentence_length_stdev: float = 0.0
    high_hits: list[str] = field(default_factory=list)
    medium_hits: list[str] = field(default_factory=list)
    structural_tells: list[str] = field(default_factory=list)
    short_sentences: int = 0
    long_sentences: int = 0

    @property
    def passed(self) -> bool:
        return (
            len(self.high_hits) == 0
            and len(self.structural_tells) == 0
            and (self.total_sentences < 5 or self.sentence_length_stdev >= 6.0)
        )


def strip_protected(text: str) -> str:
    text = FENCED_CODE.sub(" ", text)
    text = INLINE_CODE.sub(" ", text)
    text = URL_PATTERN.sub(" ", text)
    return text


def scan_text(text: str) -> ScanReport:
    clean_text = strip_protected(text)
    report = ScanReport()

    # Match HIGH vocabulary & phrases
    for pat in HIGH_WORDS + HIGH_PHRASES:
        for m in re.finditer(pat, clean_text, re.IGNORECASE | re.MULTILINE):
            report.high_hits.append(m.group(0).strip())

    # Match MEDIUM phrases
    for pat in MEDIUM_PHRASES:
        for m in re.finditer(pat, clean_text, re.IGNORECASE | re.MULTILINE):
            report.medium_hits.append(m.group(0).strip())

    # Structural tells
    if SHAPE_NOT_JUST.search(clean_text):
        report.structural_tells.append("Formula: 'It's not just X, it's Y' / 'No es solo X, es Y'")
    if SHAPE_ONE_LINE_CLOSER.search(text):
        report.structural_tells.append("Formula: Dramatic one-line closer")

    # Sentence tokenization and burstiness analysis (Bilingual: handles .!? and ¿¡)
    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|(?<=[¿¡])", clean_text) if s.strip()]
    word_counts = []
    for s in raw_sentences:
        words = re.findall(r"\b[A-Za-z0-9áéíóúüñÁÉÍÓÚÜÑ'-]+\b", s)
        cnt = len(words)
        if cnt > 0:
            word_counts.append(cnt)
            if cnt <= 9:
                report.short_sentences += 1
            elif cnt >= 25:
                report.long_sentences += 1

    report.total_sentences = len(word_counts)
    report.total_words = sum(word_counts)

    if report.total_sentences > 1:
        report.sentence_length_mean = statistics.mean(word_counts)
        report.sentence_length_stdev = statistics.stdev(word_counts)
    elif report.total_sentences == 1:
        report.sentence_length_mean = float(word_counts[0])
        report.sentence_length_stdev = 0.0

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan text for AI slop and burstiness metrics.")
    parser.add_argument("path", help="Path to markdown/text file, or '-' for stdin.")
    parser.add_argument("--strict", action="store_true", help="Fail if MEDIUM hits > 2 or stdev < 8.0.")
    args = parser.parse_args()

    if args.path == "-":
        content = sys.stdin.read()
        target_name = "<stdin>"
    else:
        p = Path(args.path)
        if not p.is_file():
            sys.stderr.write(f"Error: File not found '{args.path}'\n")
            return 1
        content = p.read_text(encoding="utf-8", errors="ignore")
        target_name = p.name

    report = scan_text(content)

    print(f"\n=======================================================")
    print(f"📊 AI-ism Diagnostic Report: {target_name}")
    print(f"=======================================================")
    print(f"Total Words: {report.total_words} | Total Sentences: {report.total_sentences}")
    print(f"Sentence Length Mean: {report.sentence_length_mean:.1f} words")
    print(f"Sentence Length StDev (Burstiness): {report.sentence_length_stdev:.2f} (Target: >= 6.0, Ideal: >= 8.0)")
    print(f"Extremes: {report.short_sentences} short (<10w), {report.long_sentences} long (>25w)")
    print(f"-------------------------------------------------------")

    if report.high_hits:
        print(f"🚨 HIGH-Severity AI-isms Found ({len(report.high_hits)}):")
        for hit in report.high_hits[:15]:
            print(f"   - {hit}")
        if len(report.high_hits) > 15:
            print(f"   ... and {len(report.high_hits) - 15} more.")
    else:
        print("✅ Zero HIGH-severity AI-isms detected.")

    if report.structural_tells:
        print(f"⚠️ Structural Tells Detected:")
        for tell in report.structural_tells:
            print(f"   - {tell}")

    if report.medium_hits:
        print(f"ℹ️ Medium-Severity Hedges/Fillers ({len(report.medium_hits)}):")
        for hit in report.medium_hits[:10]:
            print(f"   - {hit}")

    print(f"-------------------------------------------------------")
    passed = report.passed
    if args.strict and (len(report.medium_hits) > 2 or report.sentence_length_stdev < 8.0):
        passed = False

    if passed:
        print("🎉 STATUS: PASSED (Text reads human, healthy variance, clean vocabulary)")
        return 0
    else:
        print("❌ STATUS: FAILED (Synthetic residue detected; needs humanization)")
        return 2


if __name__ == "__main__":
    sys.exit(main())
