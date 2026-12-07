#!/usr/bin/env python3
"""Comprobador de contraste WCAG 2.x - Herramienta Definitiva Anti-Slop.

Uso:
    python3 contrast-check.py "#FFFFFF" "#777777"
    python3 contrast-check.py FFFFFF 777777
    python3 contrast-check.py --selftest

Imprime el ratio de contraste y un veredicto PASS/FAIL para texto normal (4.5:1)
y texto grande (3:1, 18px+ según la regla R-25 de anti-slop). Código de salida 0
únicamente cuando ambos veredictos aprueban, permitiendo encadenamiento en CI.

--selftest analiza la tabla de referencia en references/05-accessibility-a11y-wcag.md
o SKILL.md y recalcula cada fila con la fórmula oficial de luminosidad relativa.
"""

import os
import re
import sys

REFERENCE_HEADERS = [
    "| Pairing (text on background) | Ratio | Normal text (4.5) | Large text (3.0) |",
    "| Combinación (texto sobre fondo) | Ratio | Texto normal (4.5) | Texto grande (3.0) |",
]
NAMED_COLORS = {"black": (0, 0, 0), "white": (255, 255, 255), "negro": (0, 0, 0), "blanco": (255, 255, 255)}


def parse_hex(value):
    value = value.strip().lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", value):
        raise ValueError(f"se esperaba un color hexadecimal como #FFFFFF, se obtuvo {value!r}")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def parse_pairing(pairing):
    """Convierte 'White on #333333' o '#555555 on black' / 'sobre' en dos tuplas RGB."""
    colors = []
    tokens = re.split(r"\s+(?:on|sobre)\s+", pairing, flags=re.IGNORECASE)
    for token in tokens:
        token = token.strip()
        match = re.search(r"#[0-9A-Fa-f]{3,6}", token)
        if match:
            colors.append(parse_hex(match.group(0)))
        elif token.lower() in NAMED_COLORS:
            colors.append(NAMED_COLORS[token.lower()])
        else:
            raise ValueError(f"no se puede interpretar {token!r} de la combinación {pairing!r}")
    if len(colors) != 2:
        raise ValueError(f"se esperaban dos colores en la combinación {pairing!r}")
    return tuple(colors)


def linearize(channel):
    c = channel / 255.0
    if c <= 0.03928:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (linearize(ch) for ch in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(color_a, color_b):
    lum_a, lum_b = luminance(color_a), luminance(color_b)
    lighter, darker = sorted((lum_a, lum_b), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def reference_doc_paths():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "..", "references", "05-accessibility-a11y-wcag.md"),
        os.path.join(here, "..", "SKILL.md"),
        os.path.join(here, "SKILL.md"),
    ]
    return [c for c in candidates if os.path.isfile(c)]


def parse_reference_rows(path):
    rows = []
    with open(path, encoding="utf-8") as handle:
        in_table = False
        for raw in handle:
            line = raw.rstrip("\n")
            if any(line.startswith(h) for h in REFERENCE_HEADERS):
                in_table = True
                continue
            if not in_table:
                continue
            if not line.startswith("|"):
                break
            if line.startswith("|---"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) != 4:
                continue
            pairing, ratio, normal, large = cells
            # Normalize Pass/Pasa/Fail/Falla
            norm_val = "Pass" if normal.lower() in ("pass", "pasa", "aprobado") else "Fail"
            large_val = "Pass" if large.lower() in ("pass", "pasa", "aprobado") else "Fail"
            rows.append({
                "pairing": pairing,
                "ratio": float(ratio),
                "normal": norm_val,
                "large": large_val,
            })
    return rows


def selftest():
    paths = reference_doc_paths()
    if not paths:
        print("selftest: no se encontró el archivo de documentación de referencia; no se puede comprobar la tabla")
        return 2
    doc = paths[0]
    try:
        rows = parse_reference_rows(doc)
    except (OSError, ValueError) as exc:
        print(f"selftest: no se pudo leer la tabla desde {doc}: {exc}")
        return 1
    if not rows:
        print(f"selftest: no se encontraron filas de referencia en {doc}")
        return 1

    failures = 0
    for row in rows:
        color_a, color_b = parse_pairing(row["pairing"])
        raw = contrast_ratio(color_a, color_b)
        computed = round(raw, 2)
        expected_normal = "Pass" if raw >= 4.5 else "Fail"
        expected_large = "Pass" if raw >= 3.0 else "Fail"
        if f"{computed:.2f}" != f"{row['ratio']:.2f}":
            failures += 1
            print(f"selftest: {row['pairing']}: la tabla indica {row['ratio']}, la fórmula calcula {computed:.2f}")
        if row["normal"] != expected_normal:
            failures += 1
            print(f"selftest: {row['pairing']}: texto normal marcado como {row['normal']}, debería ser {expected_normal}")
        if row["large"] != expected_large:
            failures += 1
            print(f"selftest: {row['pairing']}: texto grande marcado como {row['large']}, debería ser {expected_large}")

    if failures:
        return 1
    print(f"selftest: {len(rows)} pares de referencia CORRECTOS desde {os.path.basename(doc)}")
    return 0


def main(argv):
    if len(argv) == 1 and argv[0] == "--selftest":
        return selftest()
    if len(argv) != 2:
        print("uso: python3 contrast-check.py <hex1> <hex2> | --selftest")
        return 2
    try:
        ratio = contrast_ratio(parse_hex(argv[0]), parse_hex(argv[1]))
    except ValueError as exc:
        print(f"error: {exc}")
        return 2

    normal = ratio >= 4.5
    large = ratio >= 3.0
    print(f"ratio: {ratio:.2f}:1")
    print(f"texto normal (4.5:1): {'PASS' if normal else 'FAIL'}")
    print(f"texto grande (3.0:1): {'PASS' if large else 'FAIL'}")
    return 0 if normal and large else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
