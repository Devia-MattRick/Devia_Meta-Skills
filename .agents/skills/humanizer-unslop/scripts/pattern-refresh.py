#!/usr/bin/env python3
"""Protocolo de Actualización de Patrones de IA para Humanizer-Unslop.

Obtiene investigaciones empíricas y patrones lingüísticos recientes
desde Wikipedia:Signs_of_AI_writing y Wikipedia:WikiProject_AI_Cleanup.
Emite nuevas señales detectadas para mantener al día el catálogo de dejos sintéticos.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request

SIGNS_URL = "https://en.wikipedia.org/w/api.php?action=parse&page=Wikipedia:Signs_of_AI_writing&prop=wikitext&format=json"
CLEANUP_URL = "https://en.wikipedia.org/w/api.php?action=parse&page=Wikipedia:WikiProject_AI_Cleanup&prop=wikitext&format=json"


def fetch_wikitext(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "HumanizerUnslopPatternUpdater/4.1 (https://github.com/humanizer-unslop)"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("parse", {}).get("wikitext", {}).get("*", "")


def extract_key_terms(text: str) -> set[str]:
    terms = set()
    for match in re.finditer(r"'''?([A-Za-z\s\-]{3,30})'''?", text):
        term = match.group(1).strip().lower()
        if len(term.split()) <= 3 and not term.startswith("wikipedia"):
            terms.add(term)
    return terms


def main() -> int:
    print("[humanizer-unslop] Iniciando Protocolo de Actualización de Patrones de IA...")
    try:
        print("[humanizer-unslop] Consultando Wikipedia:Signs_of_AI_writing...")
        signs_text = fetch_wikitext(SIGNS_URL)
        print(f"[humanizer-unslop] Se recibieron {len(signs_text)} bytes.")

        print("[humanizer-unslop] Consultando Wikipedia:WikiProject_AI_Cleanup...")
        cleanup_text = fetch_wikitext(CLEANUP_URL)
        print(f"[humanizer-unslop] Se recibieron {len(cleanup_text)} bytes.")

        terms = extract_key_terms(signs_text) | extract_key_terms(cleanup_text)
        print(f"[humanizer-unslop] Se detectaron {len(terms)} términos e indicadores indexados.")

        common_words = {"see also", "external links", "references", "notes", "background", "history"}
        filtered = sorted([t for t in terms if t not in common_words])

        print("\nMuestra de patrones y señales principales extraídas:")
        for t in filtered[:25]:
            print(f"  - {t}")

        print("\n[humanizer-unslop] Protocolo de actualización finalizado exitosamente.")
        return 0
    except Exception as exc:
        print(f"[humanizer-unslop] Error al obtener patrones remotos: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
