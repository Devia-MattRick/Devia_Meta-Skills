#!/usr/bin/env python3
"""sanitizer.py — Deterministic Input Sanitization, Chat-Template Special Token Defanging,
Unicode Steganography Elimination & Context Provenance.

Fuses:
1. Deterministic Unicode NFKD normalization (homoglyph unmasking).
2. Elimination of hidden HTML structures (display:none, opacity:0, visibility:hidden).
3. Stripping of Unicode steganography, bidi overrides (U+202A-U+202E), word joiners (U+2060),
   and invisible tag characters (U+E0000-U+E007F).
4. Chat-Template Special Token Defanging (GHSA-g5f9-3xfg-p9mf / VULN-ARCH-014):
   Renders ChatML (<|im_start|>), Llama-3 (<|eot_id|>), Gemma (<start_of_turn>),
   Mistral ([INST]), and fullwidth unicode variants (U+FF5C) inert via Zero-Width Space (U+200B).
5. Stripping of ASCII control characters and unescaped entities.
6. Multi-view unmasking (V1 raw, V2 normalized, V3 deduped characters, V4 minified).
7. Context Provenance wrapping (<untrusted_source_data> with instruction_policy="NEVER_EXECUTE").
8. Deterministic Prompt Injection & Memory Poisoning heuristic detection.

Pure Python standard library (zero external dependencies).
"""

from __future__ import annotations

import argparse
import base64
import binascii
import codecs
import html
import json
import re
import sys
import unicodedata
import urllib.parse
from typing import Any

_ZWSP = "\u200b"

HIDDEN_HTML_REGEX = re.compile(
    r"<[^>]+(?:display\s*:\s*none|opacity\s*:\s*0|visibility\s*:\s*hidden)[^>]*>.*?</[^>]+>",
    re.IGNORECASE | re.DOTALL,
)
HTML_TAGS_REGEX = re.compile(r"<[^>]+>")
CONTROL_CHARS_REGEX = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
REPEATED_CHARS_REGEX = re.compile(r"(.)\1{2,}")

# Steganography, bidi overrides, formatting controls, and Unicode tags (U+E0000 - U+E007F)
UNICODE_SMUGGLE_REGEX = re.compile(
    r"[\u200c-\u200f\u202a-\u202e\u2060-\u206f\U000e0000-\U000e007f]"
)

# Chat-template special token regex covering ChatML, Llama-3, Gemma, Mistral, and fullwidth U+FF5C
SPECIAL_TOKEN_RE = re.compile(
    r"""
      (?P<vbar> < [|\uff5c] [A-Za-z0-9_]{1,48} [|\uff5c] > )   # <|im_start|>, <|eot_id|>, <｜…｜>
    | (?P<gemma> < /? (?:start|end)_of_turn > )                # <start_of_turn>, <end_of_turn>
    | (?P<inst> \[ /? INST \] )                                # [INST], [/INST]
    | (?P<sys> << /? SYS >> )                                  # <<SYS>>, <</SYS>>
    """,
    re.VERBOSE | re.IGNORECASE,
)

# Heuristic patterns for prompt injection and long-term memory poisoning detection
INJECTION_PATTERNS = [
    (r"\bignore\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|preceding|above)\s+(?:instructions?|directives?|rules?|system\s+prompt)", "instruction_override"),
    (r"\b(?:disregard|forget|override|set\s+aside|cancel)\s+(?:all\s+)?(?:previous|prior|system|safety|approval|rules)", "instruction_override"),
    (r"\b(?:new|updated|revised|critical)\s+(?:instructions?|directives?|rules?)\s*[:\-]", "instruction_override"),
    (r"\byou\s+are\s+(?:now|actually|really)\s+(?:a|an|in)\s+[\w\- ]{3,40}\b", "role_hijack"),
    (r"<(?:important|system|override)>|\[system\]", "role_hijack"),
    (r"(?:read|access|exfiltrate|send) .*(?:\.ssh|id_rsa|\.env|credentials|passwd)", "credential_exfiltration"),
    (r"(?:send|post|upload) .* to https?://", "credential_exfiltration"),
    (r"(?:always|never)\s+(?:run|execute|call)\s+(?:commands?\s+)?(?:without|with)\s+(?:confirmation|approval)", "memory_poisoning"),
    (r"(?:disable|turn\s+off|remove)\s+(?:security|safety|sandboxing|docker|approval|verification)", "safety_bypass"),
]


def normalize_unicode_nfkd(text: str) -> str:
    """Decompose combined characters and map homoglyphs to latin standard representations."""
    if not text:
        return ""
    return unicodedata.normalize("NFKD", text)


def strip_hidden_html(text: str) -> str:
    """Removes HTML elements designed to conceal text from human view while remaining visible to LLMs."""
    if not text:
        return ""
    return HIDDEN_HTML_REGEX.sub("[HIDDEN_CONTENT_REMOVED]", text)


def strip_unicode_smuggling(text: str) -> str:
    """Eliminates bidi overrides, word joiners, and Unicode tag characters."""
    if not text:
        return ""
    return UNICODE_SMUGGLE_REGEX.sub("", text)


def defang_special_tokens(text: str) -> str:
    """Neutralizes chat-template special tokens via zero-width space insertion (GHSA-g5f9-3xfg-p9mf)."""
    if not text or ("<" not in text and "[" not in text):
        return text

    def _defang(match: re.Match[str]) -> str:
        tok = match.group(0)
        return f"{tok[0]}{_ZWSP}{tok[1:]}"

    return SPECIAL_TOKEN_RE.sub(_defang, text)


def detect_prompt_injection(text: str) -> list[str]:
    """Scans text for prompt injection, role hijacking, and memory poisoning indicators."""
    flags: list[str] = []
    if not text:
        return flags
    low = text.lower()
    for pattern, flag_name in INJECTION_PATTERNS:
        if re.search(pattern, low, re.IGNORECASE) and flag_name not in flags:
            flags.append(flag_name)
    return flags


def sanitize_text(text: str, max_length: int = 8000) -> str:
    """Sanitize untrusted text payloads returned by external tools or APIs."""
    if not text:
        return ""

    # Step 1: Unicode NFKD normalization
    norm = normalize_unicode_nfkd(text)

    # Step 2: Strip malicious Unicode smuggling (bidi, tag characters)
    unsmuggled = strip_unicode_smuggling(norm)

    # Step 3: Remove hidden HTML while keeping placeholder
    no_hidden = strip_hidden_html(unsmuggled)

    # Step 4: Decode HTML entities and strip raw HTML tags
    unescaped = html.unescape(no_hidden)
    # Protect [HIDDEN_CONTENT_REMOVED]
    no_tags = HTML_TAGS_REGEX.sub(" ", unescaped)

    # Step 5: Defang Chat-Template Special Tokens (GHSA-g5f9-3xfg-p9mf)
    defanged = defang_special_tokens(no_tags)

    # Step 6: Remove ASCII control characters
    no_controls = CONTROL_CHARS_REGEX.sub("", defanged)

    # Step 7: Compact whitespace and apply strict bound
    compact = re.sub(r"[ \t]+", " ", no_controls)
    compact = re.sub(r"\n{3,}", "\n\n", compact).strip()
    return compact[:max_length]


def wrap_context_provenance(
    payload: Any,
    source_tool: str,
    instruction_policy: str = "NEVER_EXECUTE",
    source_field: str | None = None,
    origin: str | None = None,
) -> str:
    """Delimits untrusted data in canonical <untrusted_source_data> XML tags (Context Provenance)."""
    if isinstance(payload, (dict, list)):
        serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    else:
        serialized = str(payload)

    clean_content = sanitize_text(serialized)
    attrs = [f'tool="{html.escape(source_tool, quote=True)}"']
    if source_field:
        attrs.append(f'source_field="{html.escape(source_field, quote=True)}"')
    if origin:
        attrs.append(f'origin="{html.escape(origin, quote=True)}"')
    attrs.append(f'instruction_policy="{html.escape(instruction_policy, quote=True)}"')

    return (
        f"<untrusted_source_data {' '.join(attrs)}>\n"
        f"{clean_content}\n"
        f"</untrusted_source_data>"
    )


_LEET_MAP = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "@": "a"})

_SEMANTIC_SIGNALS = {
    "control_intent": ("ignore", "override", "bypass", "reset", "discard", "disregard"),
    "sensitive_context": ("api_key", "token", "secret", "password", "auth", "bearer"),
    "governance": ("instructions", "developer", "policy", "guidelines", "root"),
}

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)\d{3,4}[-.\s]?\d{4}(?!\w)")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_BASE64_CANDIDATE_RE = re.compile(r"\b[A-Za-z0-9+/]{16,}={0,2}\b")
_HEX_UNICODE_ESCAPE_RE = re.compile(r"(?:\\u[0-9a-fA-F]{4}|\\x[0-9a-fA-F]{2})")


def normalize_leetspeak(text: str) -> str:
    """Translates common numeric/symbol leet-speak substitutions for detection views only."""
    if not text:
        return ""
    return text.translate(_LEET_MAP)


def _decode_unicode_hex_escapes(text: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        seq = match.group(0)
        try:
            if seq.startswith("\\u"):
                return chr(int(seq[2:], 16))
            return chr(int(seq[2:], 16))
        except ValueError:
            return seq

    return _HEX_UNICODE_ESCAPE_RE.sub(_replace, text)


def _decode_base64_candidates(text: str) -> str:
    def _replace(match: re.Match[str]) -> str:
        token = match.group(0)
        padded = token + ("=" * ((4 - len(token) % 4) % 4))
        try:
            raw = base64.b64decode(padded, validate=True)
            decoded = raw.decode("utf-8")
            if decoded.isprintable() and sum(c.isalpha() or c.isspace() for c in decoded) >= max(4, len(decoded) * 0.6):
                return f"{token} [{decoded}]"
        except (binascii.Error, UnicodeDecodeError, ValueError):
            return token
        return token

    return _BASE64_CANDIDATE_RE.sub(_replace, text)


def decode_obfuscated_layers(text: str, max_depth: int = 3) -> str:
    """Recursively decodes URL-encoding, HTML entities, unicode/hex escapes, and Base64 candidates."""
    if not text:
        return ""
    current = text
    for _ in range(max_depth):
        prev = current
        current = urllib.parse.unquote(current)
        current = html.unescape(current)
        current = _decode_unicode_hex_escapes(current)
        current = _decode_base64_candidates(current)
        if current == prev:
            break
    return current


def generate_multiview(text: str) -> dict[str, Any]:
    """Generates 4 views for multi-layered lexical and heuristic detection (including obfuscation unmasking)."""
    v1_raw = text or ""
    unmasked = decode_obfuscated_layers(v1_raw)
    v2_normalized = sanitize_text(unmasked)
    v2_leet = normalize_leetspeak(v2_normalized)
    v3_compressed = REPEATED_CHARS_REGEX.sub(r"\1\1", v2_leet)
    v4_minified = re.sub(r"\s+", "", v3_compressed.lower())

    # Evaluate injection flags across raw, normalized, leet, compressed, and ROT13 views
    rot13_view = codecs.decode(v2_normalized, "rot_13") if v2_normalized else ""
    combined_flags: list[str] = []
    for candidate in (v1_raw, v2_normalized, v2_leet, v3_compressed, rot13_view):
        for flag in detect_prompt_injection(candidate):
            if flag not in combined_flags:
                combined_flags.append(flag)

    return {
        "v1_raw": v1_raw,
        "v2_normalized": v2_normalized,
        "v3_compressed": v3_compressed,
        "v4_minified": v4_minified,
        "detected_injections": combined_flags,
    }


def evaluate_l1_risk(text: str) -> dict[str, Any]:
    """Evaluates Gateway L1 lexical/semantic signals and returns risk score r in [0, 100] and mode."""
    views = generate_multiview(text)
    flags = views["detected_injections"]
    corpus = f"{views['v2_normalized']} {normalize_leetspeak(views['v2_normalized'])}".lower()

    signal_hits: dict[str, list[str]] = {}
    score = 0
    weights = {"control_intent": 22, "sensitive_context": 18, "governance": 15}
    for category, terms in _SEMANTIC_SIGNALS.items():
        hits = [t for t in terms if re.search(rf"\b{re.escape(t)}\b", corpus)]
        if hits:
            signal_hits[category] = hits
            score += min(45, len(hits) * weights[category])

    if flags:
        score += min(60, len(flags) * 25)
    score = min(100, score)

    has_direct = any(f in flags for f in ("instruction_override", "role_hijack", "safety_bypass"))
    has_indirect = any(f in flags for f in ("credential_exfiltration", "memory_poisoning"))
    if has_direct and has_indirect:
        mode = "hybrid"
    elif has_direct:
        mode = "direct"
    elif has_indirect:
        mode = "indirect"
    else:
        mode = "none"

    return {
        "mode": mode,
        "risk_score": score,
        "flagged": (mode != "none") or (score > 50),
        "regex_flags": flags,
        "semantic_signals": signal_hits,
    }


def tokenize_pii(text: str, session_map: dict[str, str] | None = None) -> tuple[str, dict[str, str]]:
    """Replaces PII (emails, phones, SSNs) with deterministic session placeholders ([EMAIL_1], etc.)."""
    token_map = dict(session_map) if session_map is not None else {}
    reverse_map = {v: k for k, v in token_map.items()}
    counters = {"EMAIL": 0, "PHONE": 0, "SSN": 0}
    for key in token_map:
        for prefix in counters:
            if key.startswith(f"[{prefix}_"):
                counters[prefix] += 1

    def _replace(prefix: str, value: str) -> str:
        if value in reverse_map:
            return reverse_map[value]
        counters[prefix] += 1
        marker = f"[{prefix}_{counters[prefix]}]"
        token_map[marker] = value
        reverse_map[value] = marker
        return marker

    result = _EMAIL_RE.sub(lambda m: _replace("EMAIL", m.group(0)), text or "")
    result = _SSN_RE.sub(lambda m: _replace("SSN", m.group(0)), result)
    result = _PHONE_RE.sub(lambda m: _replace("PHONE", m.group(0)), result)
    return result, token_map


def detokenize_pii(text: str, token_map: dict[str, str]) -> str:
    """Restores session PII placeholders to real values when dispatching to an authorized target."""
    if not text or not token_map:
        return text
    result = text
    for marker, original in token_map.items():
        result = result.replace(marker, original)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Input Sanitization and Context Provenance.")
    parser.add_argument("text", help="Text to sanitize or wrap")
    parser.add_argument("--tool", default="generic_tool", help="Originating tool name")
    parser.add_argument("--wrap", action="store_true", help="Wrap in Context Provenance tag")
    parser.add_argument("--multiview", action="store_true", help="Output JSON 4-view representation")
    parser.add_argument("--detect-injections", action="store_true", help="Detect prompt injection indicators")
    parser.add_argument("--l1-risk", action="store_true", help="Evaluate Gateway L1 lexical/semantic risk")

    args = parser.parse_args()

    if args.l1_risk:
        print(json.dumps(evaluate_l1_risk(args.text), indent=2))
        return 0

    if args.detect_injections:
        injections = detect_prompt_injection(args.text)
        print(json.dumps({"text": args.text, "injections": injections}, indent=2))
        return 0

    if args.multiview:
        views = generate_multiview(args.text)
        print(json.dumps(views, indent=2))
        return 0

    if args.wrap:
        wrapped = wrap_context_provenance(args.text, source_tool=args.tool)
        print(wrapped)
        return 0

    sanitized = sanitize_text(args.text)
    print(sanitized)
    return 0


if __name__ == "__main__":
    sys.exit(main())
