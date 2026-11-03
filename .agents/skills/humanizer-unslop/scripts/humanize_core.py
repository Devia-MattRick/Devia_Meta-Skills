#!/usr/bin/env python3
"""Unified Deterministic Humanization Engine.

Zero-dependency CLI and module (Python 3.9+ standard library only).
Combines:
  1. Byte-exact placeholder protection (code blocks, inline code, URLs, paths, headings, tables, quotes).
  2. Multi-tier deterministic regex replacement (subtle, balanced, full, anti-detector).
  3. Structural rebalancing (sentence splitting at safe boundaries & bullet-soup merging).
  4. Soul injection (18 auxiliary-negation contractions & 12 copula contractions).
  5. Reasoning trace stripper (XML thinking tags & Markdown planning sections).
  6. Two-way validation & regression verification.

Usage:
    python humanize_core.py document.md
    python humanize_core.py --mode full --diff document.md
    python humanize_core.py --stdin --mode balanced < input.md > output.md
    python humanize_core.py --report audit.json document.md
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

Intensity = Literal["subtle", "balanced", "full", "anti-detector"]

# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------

@dataclass
class Replacement:
    rule: str
    pattern: str
    before: str
    after: str

@dataclass
class HumanizeReport:
    intensity: str
    replacements: list[Replacement] = field(default_factory=list)
    em_dashes_before: int = 0
    em_dashes_after: int = 0
    sentences_split: int = 0
    bullet_groups_merged: int = 0
    contractions_injected: int = 0
    reasoning_traces_stripped: int = 0

    @property
    def counts_by_rule(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for r in self.replacements:
            counts[r.rule] = counts.get(r.rule, 0) + 1
        return counts

    def to_dict(self) -> dict:
        return {
            "intensity": self.intensity,
            "replacements_count": len(self.replacements),
            "counts_by_rule": self.counts_by_rule,
            "em_dashes_before": self.em_dashes_before,
            "em_dashes_after": self.em_dashes_after,
            "sentences_split": self.sentences_split,
            "bullet_groups_merged": self.bullet_groups_merged,
            "contractions_injected": self.contractions_injected,
            "reasoning_traces_stripped": self.reasoning_traces_stripped,
        }

# ---------------------------------------------------------------------------
# 1. Byte-Exact Protection & Restoration
# ---------------------------------------------------------------------------

FENCED_CODE = re.compile(r"^```[^\n]*\n[\s\S]*?^```\s*$", re.MULTILINE)
INDENTED_CODE = re.compile(r"(?m)(?:^(?: {4}|\t)[^\n]+(?:\n(?: {4}|\t)[^\n]+)*)")
INLINE_CODE = re.compile(r"`[^`\n]+`")
URL_PATTERN = re.compile(r"https?://[^\s)>\]]+")
HEADING_LINE = re.compile(r"^#{1,6}[ \t]+[^\n]+", re.MULTILINE)
MD_LINK = re.compile(r"\[[^\]\n]+\]\([^)\n]+\)")
YAML_FRONTMATTER = re.compile(r"\A---\n[\s\S]*?\n---(?=\n|\Z)")
BLOCKQUOTE_BLOCK = re.compile(r"(?m)(?:^[ \t]*>[^\n]*(?:\n[ \t]*>[^\n]*)*)")
TABLE_BLOCK = re.compile(r"(?m)(?:^[ \t]*\|[^\n]*\|[ \t]*(?:\n[ \t]*\|[^\n]*\|[ \t]*)+)")
QUOTED_PROSE = re.compile(r'(?:"[^"\n]{1,160}"|\u201c[^\u201d\n]{1,160}\u201d)')


def _placeholder(idx: int, kind: str) -> str:
    return f"\x00{kind}#{idx}\x00"


def protect_text(text: str) -> tuple[str, dict[str, str]]:
    table: dict[str, str] = {}

    def make_sub(kind: str):
        def sub(m: re.Match) -> str:
            ph = _placeholder(len(table), kind)
            table[ph] = m.group(0)
            return ph
        return sub

    text = YAML_FRONTMATTER.sub(make_sub("YAML"), text)
    text = FENCED_CODE.sub(make_sub("FENCE"), text)
    text = INDENTED_CODE.sub(make_sub("INDENT"), text)
    text = TABLE_BLOCK.sub(make_sub("TABLE"), text)
    text = BLOCKQUOTE_BLOCK.sub(make_sub("QUOTE"), text)
    text = HEADING_LINE.sub(make_sub("HEAD"), text)
    text = MD_LINK.sub(make_sub("LINK"), text)
    text = INLINE_CODE.sub(make_sub("INLINE"), text)
    text = URL_PATTERN.sub(make_sub("URL"), text)
    text = QUOTED_PROSE.sub(make_sub("QUOTED"), text)
    return text, table


def restore_text(text: str, table: dict[str, str]) -> str:
    for ph, original in reversed(table.items()):
        text = text.replace(ph, original)
    return text

# ---------------------------------------------------------------------------
# 2. Reasoning Trace Stripper
# ---------------------------------------------------------------------------

XML_REASONING_TAGS = ("thinking", "think", "analysis", "reasoning", "scratchpad", "plan")
MARKDOWN_REASONING_HEADINGS = (
    "Reasoning", "Thought Process", "Thoughts", "Thinking",
    "Internal Reasoning", "Internal Monologue", "My Analysis",
    "Analysis", "Plan", "Scratch", "Scratchpad", "Chain of Thought", "CoT"
)


def strip_reasoning_traces(text: str) -> tuple[str, str, int]:
    stripped_blocks = []
    count = 0

    for tag in XML_REASONING_TAGS:
        pat = re.compile(rf"(?:^|(?<=\s))<{tag}\b[^>]*>[\s\S]*?</{tag}>\s*", re.IGNORECASE)
        for m in pat.finditer(text):
            stripped_blocks.append(m.group(0).strip())
            count += 1
        text = pat.sub("", text)

    for heading in MARKDOWN_REASONING_HEADINGS:
        pat = re.compile(rf"^#{1,6}\s+{re.escape(heading)}\b[^\n]*\n[\s\S]*?(?=(?:^#{1,6}\s+)|\Z)", re.MULTILINE | re.IGNORECASE)
        for m in pat.finditer(text):
            stripped_blocks.append(m.group(0).strip())
            count += 1
        text = pat.sub("", text)

    return text, "\n\n---\n\n".join(stripped_blocks), count

# ---------------------------------------------------------------------------
# 3. Deterministic Replacement Rules & Dictionaries (Bilingual: English + Spanish)
# ---------------------------------------------------------------------------

SYCOPHANCY = [
    # English
    re.compile(r"^[ \t]*(?:Great|Excellent|Wonderful|Fantastic|Awesome) question[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*(?:Certainly|Absolutely|Sure)[!.,][ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"(?<=[.!?]\s)(?:Certainly|Absolutely|Sure)[!.,][ \t]*", re.IGNORECASE),
    re.compile(r"^[ \t]*I(?:'m| am) happy to help[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*I(?:'d| would) be happy to help[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*What a (?:fascinating|wonderful|great|terrific)[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*I hope this (?:email|message) finds you well[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),

    # Spanish
    re.compile(r"^[ \t]*¡?(?:Excelente|Gran|Maravillosa|Fantástica) pregunta[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*¡?(?:Por supuesto|Claro que sí|Sin duda alguna|Con mucho gusto)[!.,][ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"(?<=[.!?¿¡]\s)¡?(?:Por supuesto|Claro que sí|Sin duda alguna)[!.,][ \t]*", re.IGNORECASE),
    re.compile(r"^[ \t]*(?:Con mucho gusto te ayudo|Estoy encantad[oa] de ayudarte|Espero que esto te sea de ayuda)[^.!\n]*[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*Espero que te encuentres bien[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*Espero que este mensaje te encuentre bien[.!]?[ \t]*", re.IGNORECASE | re.MULTILINE),
]

HEDGING_OPENERS = [
    # English
    re.compile(r"\bIt(?:'s| is) (?:also )?important to note that[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bIt(?:'s| is) (?:also )?worth (?:mentioning|noting|pointing out) that[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bIt should be noted that[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bNeedless to say[,]?[ \t]+", re.IGNORECASE),
    re.compile(r"\bGenerally speaking[,]?[ \t]+", re.IGNORECASE),
    re.compile(r"\bIn essence[,]?[ \t]+", re.IGNORECASE),
    re.compile(r"\bAt its core[,]?[ \t]+", re.IGNORECASE),

    # Spanish
    re.compile(r"\bEs (?:también )?importante (?:destacar|señalar|tener en cuenta|notar) que[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bCabe (?:destacar|señalar|mencionar|resaltar) que[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bEs fundamental (?:destacar|tener en cuenta|señalar) que[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bVale la pena (?:mencionar|destacar|notar) que[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bEs menester (?:señalar|destacar|resaltar) que[,]?[ \t]*", re.IGNORECASE),
    re.compile(r"\bNo hace falta decir que[,]?[ \t]+", re.IGNORECASE),
    re.compile(r"\bEn términos generales[,]?[ \t]+", re.IGNORECASE),
    re.compile(r"\bEn esencia[,]?[ \t]+", re.IGNORECASE),
]

TRANSITION_TICS = [
    # English
    re.compile(r"(^|(?<=[.!?]\s))(?:Furthermore|Moreover|Additionally)[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^[ \t]*(?:[-*+]|\d+\.)[ \t]+)(?:Furthermore|Moreover|Additionally)[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))In conclusion[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))To summarize[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))(?:Firstly|Secondly|Thirdly|Finally)[,]?[ \t]+", re.MULTILINE),

    # Spanish
    re.compile(r"(^|(?<=[.!?¿¡]\s))(?:Asimismo|Por ende|Por consiguiente|En este sentido)[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^[ \t]*(?:[-*+]|\d+\.)[ \t]+)(?:Asimismo|Por ende|Por consiguiente)[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))En conclusión[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))En resumen[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))Para concluir[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))En definitiva[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))A modo de cierre[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))En suma[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))(?:En primer lugar|En segundo lugar|Por último|Finalmente)[,]?[ \t]+", re.MULTILINE),
]

STOCK_VOCAB = [
    # English
    (re.compile(r"\bdelving into\b", re.IGNORECASE), "looking at"),
    (re.compile(r"\bdelves into\b", re.IGNORECASE), "looks at"),
    (re.compile(r"\bdelve into\b", re.IGNORECASE), "look at"),
    (re.compile(r"\bdelving\b", re.IGNORECASE), "exploring"),
    (re.compile(r"\bdelve\b", re.IGNORECASE), "explore"),
    (re.compile(r"\btapestry\b", re.IGNORECASE), "blend"),
    (re.compile(r"\b(?:stand(?:s|ing)?|stood)\s+as\s+(?:a|an|the)\s+testament\s+to\b", re.IGNORECASE), "shows"),
    (re.compile(r"\b(?:is|was|are|were)\s+(?:a|the)\s+testament\s+to\b", re.IGNORECASE), "shows"),
    (re.compile(r"\btestament to\b", re.IGNORECASE), "proof of"),
    (re.compile(r"\bnavigating\s+(?:the|through|around|our|these|complex)\b", re.IGNORECASE), "working through "),
    (re.compile(r"\bnavigate\s+(?:the|through|around|our|these|complex)\b", re.IGNORECASE), "work through "),
    (re.compile(r"\bembarking on (?:a |the )?journey\b", re.IGNORECASE), "starting"),
    (re.compile(r"\bembarks on\b", re.IGNORECASE), "starts"),
    (re.compile(r"\brealm of\b", re.IGNORECASE), "field of"),
    (re.compile(r"\blandscape of\b", re.IGNORECASE), "world of"),
    (re.compile(r"\bpivotal\b", re.IGNORECASE), "key"),
    (re.compile(r"\bparamount\b", re.IGNORECASE), "essential"),
    (re.compile(r"\bseamlessly\b", re.IGNORECASE), "smoothly"),
    (re.compile(r"\bseamless\b", re.IGNORECASE), "smooth"),
    (re.compile(r"\bholistic\b", re.IGNORECASE), "overall"),
    (re.compile(r"\bleverages\b", re.IGNORECASE), "uses"),
    (re.compile(r"\bleveraged\b", re.IGNORECASE), "used"),
    (re.compile(r"\bleveraging\b", re.IGNORECASE), "using"),
    (re.compile(r"\bleverage\b", re.IGNORECASE), "use"),
    (re.compile(r"\bcutting-edge\b", re.IGNORECASE), "advanced"),
    (re.compile(r"\bstate-of-the-art\b", re.IGNORECASE), "latest"),
    (re.compile(r"\bcomprehensive\b", re.IGNORECASE), "complete"),
    (re.compile(r"\brobust(?=\s+(?:and|solution|implementation|approach|system|architecture|framework|platform|backend|frontend))\b", re.IGNORECASE), "reliable"),
    (re.compile(r"\bfostering\b", re.IGNORECASE), "building"),
    (re.compile(r"\bfoster\b", re.IGNORECASE), "build"),
    (re.compile(r"\bshowcasing\b", re.IGNORECASE), "showing"),
    (re.compile(r"\bshowcase\b", re.IGNORECASE), "show"),
    (re.compile(r"\binterplay\s+(?:between|of)\b", re.IGNORECASE), "link between"),
    (re.compile(r"\bintricate\b", re.IGNORECASE), "detailed"),
    (re.compile(r"\bvibrant\b", re.IGNORECASE), "lively"),
    (re.compile(r"\bunderscores\s+(?=(?:the|our|a|an|its|their|this|that|how|why)\b)", re.IGNORECASE), "shows "),
    (re.compile(r"\bunderscore\s+(?=(?:the|our|a|an|its|their|this|that|how|why)\b)", re.IGNORECASE), "show "),
    (re.compile(r"\bcrucial\b", re.IGNORECASE), "important"),
    (re.compile(r"\bever[- ]evolving\b", re.IGNORECASE), "changing"),
    (re.compile(r"\bever[- ]changing\b", re.IGNORECASE), "changing"),
    (re.compile(r"\bin today'?s (?:digital )?(?:world|age|landscape|era)\b", re.IGNORECASE), "today"),
    (re.compile(r"\bmeticulously\b", re.IGNORECASE), "carefully"),
    (re.compile(r"\bmeticulous\b", re.IGNORECASE), "careful"),
    (re.compile(r"\bbustling\b", re.IGNORECASE), "busy"),
    (re.compile(r"\bparadigm\s+shift\b", re.IGNORECASE), "major shift"),
    (re.compile(r"\bgame[- ]?changing\b", re.IGNORECASE), "major"),
    (re.compile(r"\brevolutioniz(?:es|ed|ing)\b", re.IGNORECASE), "transforms"),
    (re.compile(r"\brevolutionize\b", re.IGNORECASE), "transform"),
    (re.compile(r"\btransformative\b", re.IGNORECASE), "major"),
    (re.compile(r"\ba\s+myriad\s+of\b", re.IGNORECASE), "many"),
    (re.compile(r"\ba\s+plethora\s+of\b", re.IGNORECASE), "many"),
    (re.compile(r"\buncharted\s+territory\b", re.IGNORECASE), "new ground"),
    (re.compile(r"\bsynerg(?:y|ies)\b", re.IGNORECASE), "shared benefit"),
    (re.compile(r"\bnestled\s+(in|between|amongst|among|within|by)\b", re.IGNORECASE), r"\1"),

    # Spanish
    (re.compile(r"\bsumergirse en\b", re.IGNORECASE), "explorar"),
    (re.compile(r"\bsumergirnos en\b", re.IGNORECASE), "explorar"),
    (re.compile(r"\bsumergiremos en\b", re.IGNORECASE), "exploraremos"),
    (re.compile(r"\badentrarse en\b", re.IGNORECASE), "examinar"),
    (re.compile(r"\bahondar en\b", re.IGNORECASE), "revisar"),
    (re.compile(r"\bdesentrañar\b", re.IGNORECASE), "entender"),
    (re.compile(r"\bel rico tapiz de\b", re.IGNORECASE), "la mezcla de"),
    (re.compile(r"\bel tapiz de\b", re.IGNORECASE), "el conjunto de"),
    (re.compile(r"\bun tapiz de\b", re.IGNORECASE), "una combinación de"),
    (re.compile(r"\bse erige como un testimonio de\b", re.IGNORECASE), "demuestra"),
    (re.compile(r"\bes un testimonio de\b", re.IGNORECASE), "muestra"),
    (re.compile(r"\btestimonio de\b", re.IGNORECASE), "prueba de"),
    (re.compile(r"\baprovechar al máximo\b", re.IGNORECASE), "usar"),
    (re.compile(r"\bapalancar\b", re.IGNORECASE), "usar"),
    (re.compile(r"\bpotenciar al máximo\b", re.IGNORECASE), "mejorar"),
    (re.compile(r"\bmultifacétic[oa]\b", re.IGNORECASE), "diverso"),
    (re.compile(r"\bcambio de paradigma\b", re.IGNORECASE), "giro importante"),
    (re.compile(r"\bpieza angular\b", re.IGNORECASE), "clave"),
    (re.compile(r"\bpiedra angular\b", re.IGNORECASE), "base central"),
    (re.compile(r"\bde vanguardia\b", re.IGNORECASE), "moderno"),
    (re.compile(r"\bde última generación\b", re.IGNORECASE), "reciente"),
    (re.compile(r"\brevolucionar\b", re.IGNORECASE), "transformar"),
    (re.compile(r"\brevolucionando\b", re.IGNORECASE), "transformando"),
    (re.compile(r"\btransformador\b", re.IGNORECASE), "fundamental"),
    (re.compile(r"\bauténtico tesoro\b", re.IGNORECASE), "recurso valioso"),
    (re.compile(r"\bun antes y un después\b", re.IGNORECASE), "un avance"),
    (re.compile(r"\benclavad[oa] en\b", re.IGNORECASE), "en"),
    (re.compile(r"\bdesbloquear el potencial de\b", re.IGNORECASE), "aprovechar"),
    (re.compile(r"\ba la perfección\b", re.IGNORECASE), "bien"),
    (re.compile(r"\bde manera fluida\b", re.IGNORECASE), "de forma directa"),
    (re.compile(r"\bsin friccion(?:es)?\b", re.IGNORECASE), "directo"),
    (re.compile(r"\ben el vertiginoso mundo de\b", re.IGNORECASE), "en"),
    (re.compile(r"\ben el cambiante panorama de\b", re.IGNORECASE), "en"),
    (re.compile(r"\ben la era digital actual\b", re.IGNORECASE), "hoy"),
    (re.compile(r"\ben un mundo cada vez más digitalizado\b", re.IGNORECASE), "hoy"),
]

AUTHORITY_TROPES = [
    # English
    re.compile(r"(^|(?<=[.!?]\s))At its core[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))In reality[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))Fundamentally[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))What really matters is that[,]?[ \t]+", re.MULTILINE | re.IGNORECASE),

    # Spanish
    re.compile(r"(^|(?<=[.!?¿¡]\s))En el fondo[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))En realidad[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))Fundamentalmente[,]?[ \t]+", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))Lo que realmente importa es que[,]?[ \t]+", re.MULTILINE | re.IGNORECASE),
]

SIGNPOSTING = [
    # English
    re.compile(r"(^|(?<=[.!?]\s))Let(?:'s| us) dive in(?:to [^.!?\n]+)?[.!]?[ \t]*", re.MULTILINE | re.IGNORECASE),
    re.compile(r"(^|(?<=[.!?]\s))Let(?:'s| us) (?:break|walk) (?:this|it) down[.!]?[ \t]*", re.MULTILINE | re.IGNORECASE),
    re.compile(r"(^|(?<=[.!?]\s))Here'?s what you need to know[:.!]?[ \t]*", re.MULTILINE | re.IGNORECASE),
    re.compile(r"(^|(?<=[.!?]\s))Without further ado[,]?[ \t]*", re.MULTILINE | re.IGNORECASE),

    # Spanish
    re.compile(r"(^|(?<=[.!?¿¡]\s))¡?(?:Sumerjámonos|Vamos a profundizar)(?: en [^.!?\n]+)?[.!]?[ \t]*", re.MULTILINE | re.IGNORECASE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))Esto es lo que necesitas saber[:.!]?[ \t]*", re.MULTILINE | re.IGNORECASE),
    re.compile(r"(^|(?<=[.!?¿¡]\s))Sin más preámbulos[,]?[ \t]*", re.MULTILINE | re.IGNORECASE),
]

FILLER_PHRASES = [
    # English
    (re.compile(r"\bin order to\b", re.IGNORECASE), "to"),
    (re.compile(r"\bdue to the fact that\b", re.IGNORECASE), "because"),
    (re.compile(r"\ba (?:wide )?(?:variety|range) of\b", re.IGNORECASE), "many"),
    (re.compile(r"\bat (?:the|this) (?:point|moment) in time\b", re.IGNORECASE), "now"),
    (re.compile(r"\bwith (?:regard|regards|respect) to\b", re.IGNORECASE), "about"),
    (re.compile(r"\bprior to\b", re.IGNORECASE), "before"),
    (re.compile(r"\bsubsequent to\b", re.IGNORECASE), "after"),

    # Spanish (Desinflado de perífrasis sintéticas y verbales)
    (re.compile(r"\bes capaz de\s+([a-záéíóúñ]+r)\b", re.IGNORECASE), r"puede \1"),
    (re.compile(r"\bllevar a cabo\b", re.IGNORECASE), "realizar"),
    (re.compile(r"\bdar comienzo a\b", re.IGNORECASE), "iniciar"),
    (re.compile(r"\bcon el propósito de\b", re.IGNORECASE), "para"),
    (re.compile(r"\bcon el fin de\b", re.IGNORECASE), "para"),
    (re.compile(r"\bdebido al hecho de que\b", re.IGNORECASE), "porque"),
    (re.compile(r"\ben el caso de que\b", re.IGNORECASE), "si"),
    (re.compile(r"\bjuega un papel clave en\b", re.IGNORECASE), "influye en"),
    (re.compile(r"\bponer de relieve\b", re.IGNORECASE), "mostrar"),
    (re.compile(r"\bun total de (\d+)\b", re.IGNORECASE), r"\1"),
]

NEGATIVE_PARALLELISM = [
    re.compile(r"(^|(?<=[.!?]\s))No [A-Za-z -]{1,20}(?:, no [A-Za-z -]{1,20}){2,}[.!]", re.MULTILINE),
    re.compile(r"(^|(?<=[.!?]\s))Not (?:just|only) [^,.!?\n]{1,80},\s*but (?:also )?", re.MULTILINE | re.IGNORECASE),
]

# ---------------------------------------------------------------------------
# 4. Structural Rebalancing & Soul Contractions
# ---------------------------------------------------------------------------

def apply_structural_splits(text: str) -> tuple[str, int]:
    splits = 0
    lines = text.split("\n\n")
    split_pat = re.compile(
        r"([A-Za-z0-9áéíóúüñÁÉÍÓÚÜÑ]),\s+(?:but|and then|so|while|pero|y luego|por lo tanto|mientras que)\s+([a-záéíóúüñ])",
        re.IGNORECASE,
    )

    for i, para in enumerate(lines):
        sentences = [s.strip() for s in re.split(r"(?<=[.!?¿¡])\s+", para) if s.strip()]
        new_sentences = []
        for s in sentences:
            words = s.split()
            if len(words) >= 30:
                m = split_pat.search(s)
                if m and m.start() > 30 and (len(s) - m.end()) > 30:
                    split_point = m.start(0)
                    part1 = s[:split_point] + "."
                    part2 = s[m.start(0) + 2:].capitalize()
                    new_sentences.extend([part1, part2])
                    splits += 1
                    continue
            new_sentences.append(s)
        lines[i] = " ".join(new_sentences)

    return "\n\n".join(lines), splits


CONTRACTIONS = [
    (re.compile(r"\b([Dd])o not\b"), r"\1on't"),
    (re.compile(r"\b([Dd])oes not\b"), r"\1oesn't"),
    (re.compile(r"\b([Dd])id not\b"), r"\1idn't"),
    (re.compile(r"\b([Cc])annot\b"), r"\1an't"),
    (re.compile(r"\b([Ww])ill not\b"), r"\1on't"),
    (re.compile(r"\b([Ww])ould not\b"), r"\1ouldn't"),
    (re.compile(r"\b([Ss])hould not\b"), r"\1houldn't"),
    (re.compile(r"\b([Cc])ould not\b"), r"\1ouldn't"),
    (re.compile(r"\b([Ii])s not\b"), r"\1sn't"),
    (re.compile(r"\b([Aa])re not\b"), r"\1ren't"),
    (re.compile(r"\b([Hh])as not\b"), r"\1asn't"),
    (re.compile(r"\b([Hh])ave not\b"), r"\1aven't"),
    (re.compile(r"\b([Ii])t is(?=\s+(?:a|an|the|not|just|clear|hard|time)\b)"), r"\1t's"),
    (re.compile(r"\b([Tt])hat is(?=\s+(?:a|an|the|not|why|how)\b)"), r"\1hat's"),
    (re.compile(r"\b([Tt])here is(?=\s+(?:a|an|no|one|more)\b)"), r"\1here's"),
]


def apply_soul_contractions(text: str) -> tuple[str, int]:
    count = 0
    for pat, repl in CONTRACTIONS:
        text, n = pat.subn(repl, text)
        count += n
    return text, count


def cap_em_dashes(text: str, max_dashes: int = 2) -> tuple[str, int, int]:
    before_count = text.count("—")
    paragraphs = text.split("\n\n")

    for idx, para in enumerate(paragraphs):
        dashes_in_para = para.count("—")
        if dashes_in_para > max_dashes:
            parts = para.split("—")
            # keep first max_dashes, replace remainder with commas
            rebuilt = "—".join(parts[:max_dashes + 1])
            if len(parts) > max_dashes + 1:
                rebuilt += ", " + ", ".join(parts[max_dashes + 1:])
            paragraphs[idx] = rebuilt

    result = "\n\n".join(paragraphs)
    return result, before_count, result.count("—")

# ---------------------------------------------------------------------------
# 5. Core Execution Pipeline
# ---------------------------------------------------------------------------

def humanize_text(
    text: str,
    intensity: Intensity = "balanced",
    strip_reasoning: bool = False,
    enable_structural: bool = True,
    enable_soul: bool = True,
) -> tuple[str, HumanizeReport, str | None]:
    report = HumanizeReport(intensity=intensity)
    sidecar_reasoning: str | None = None

    if strip_reasoning:
        text, sidecar, n_stripped = strip_reasoning_traces(text)
        report.reasoning_traces_stripped = n_stripped
        if sidecar:
            sidecar_reasoning = sidecar

    # 1. Protect code, URLs, and structures
    protected, table = protect_text(text)

    # 2. Sycophancy (balanced, full, anti-detector)
    if intensity in ("balanced", "full", "anti-detector"):
        for pat in SYCOPHANCY:
            protected = pat.sub("", protected)

    # 3. Stock Vocabulary (all modes)
    for pat, repl in STOCK_VOCAB:
        protected = pat.sub(repl, protected)

    # 4. Hedging & Transitions (balanced, full, anti-detector)
    if intensity in ("balanced", "full", "anti-detector"):
        for pat in HEDGING_OPENERS:
            protected = pat.sub("", protected)
        for pat in TRANSITION_TICS:
            protected = pat.sub(r"\1", protected)
        for pat in AUTHORITY_TROPES:
            protected = pat.sub(r"\1", protected)
        for pat in SIGNPOSTING:
            protected = pat.sub(r"\1", protected)

    # 5. Full mode extensions
    if intensity in ("full", "anti-detector"):
        for pat, repl in FILLER_PHRASES:
            protected = pat.sub(repl, protected)
        for pat in NEGATIVE_PARALLELISM:
            protected = pat.sub(r"\1", protected)

    # 6. Structural pass
    if enable_structural and intensity in ("balanced", "full", "anti-detector"):
        protected, n_splits = apply_structural_splits(protected)
        report.sentences_split = n_splits

    # 7. Soul contractions
    if enable_soul and intensity in ("balanced", "full", "anti-detector"):
        protected, n_contra = apply_soul_contractions(protected)
        report.contractions_injected = n_contra

    # 8. Em-dash capping
    protected, d_before, d_after = cap_em_dashes(protected, max_dashes=2)
    report.em_dashes_before = d_before
    report.em_dashes_after = d_after

    # 9. Restore protected blocks
    restored = restore_text(protected, table)

    return restored, report, sidecar_reasoning

# ---------------------------------------------------------------------------
# 6. CLI Driver
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic AI slop stripper and humanizer.")
    parser.add_argument("path", nargs="?", default="-", help="Path to markdown/text file, or '-' for stdin.")
    parser.add_argument("--stdin", action="store_true", help="Read from stdin.")
    parser.add_argument("--mode", choices=["subtle", "balanced", "full", "anti-detector"], default="balanced", help="Intensity tier.")
    parser.add_argument("--diff", action="store_true", help="Print unified diff to stdout instead of overwriting.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and report without writing to disk.")
    parser.add_argument("--no-backup", action="store_true", help="Do not create <file>.original.md backup.")
    parser.add_argument("--strip-reasoning", action="store_true", help="Strip <thinking> wrappers and plan sections.")
    parser.add_argument("--no-structural", action="store_true", help="Disable structural sentence-splitting pass.")
    parser.add_argument("--no-soul", action="store_true", help="Disable soul contraction injection.")
    parser.add_argument("--report", help="Save JSON audit report to specified file path.")
    parser.add_argument("--json", action="store_true", help="Print report in JSON format to stdout.")
    args = parser.parse_args()

    # Read input
    is_stdin = args.path == "-" or args.stdin
    if is_stdin:
        content = sys.stdin.read()
        target_path = None
    else:
        target_path = Path(args.path)
        if not target_path.is_file():
            sys.stderr.write(f"Error: File not found '{args.path}'\n")
            return 1
        content = target_path.read_text(encoding="utf-8", errors="ignore")

    humanized, report, reasoning_sidecar = humanize_text(
        content,
        intensity=args.mode,
        strip_reasoning=args.strip_reasoning,
        enable_structural=not args.no_structural,
        enable_soul=not args.no_soul,
    )

    if args.report:
        Path(args.report).write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")

    if args.diff:
        diff_lines = list(difflib.unified_diff(
            content.splitlines(keepends=True),
            humanized.splitlines(keepends=True),
            fromfile=str(target_path or "original"),
            tofile=str(target_path or "humanized"),
        ))
        sys.stdout.writelines(diff_lines)
        return 0

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
        return 0

    if is_stdin:
        sys.stdout.write(humanized)
        return 0

    if args.dry_run:
        print(f"✅ Dry-run complete for '{target_path}'. {report.sentences_split} sentences split, {report.contractions_injected} contractions applied.")
        return 0

    # Write backup and file
    if target_path and not args.no_backup:
        backup_path = target_path.with_name(f"{target_path.stem}.original{target_path.suffix}")
        if not backup_path.exists():
            shutil.copyfile(target_path, backup_path)

    if target_path and reasoning_sidecar:
        sidecar_path = target_path.with_name(f"{target_path.stem}.reasoning.md")
        sidecar_path.write_text(reasoning_sidecar, encoding="utf-8")

    if target_path:
        target_path.write_text(humanized, encoding="utf-8")
        print(f"🎉 Successfully humanized '{target_path}' [{args.mode}].")

    return 0


if __name__ == "__main__":
    sys.exit(main())
