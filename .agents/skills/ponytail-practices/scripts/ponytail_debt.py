#!/usr/bin/env python3
"""
ponytail_debt.py - Escáner autónomo de deuda técnica y atajos de Ponytail.
Totalmente desacoplado: cero dependencias externas (utiliza únicamente la librería estándar de Python).

Rastrea comentarios 'shortcut:', 'atajo:' y el histórico 'ponytail:', analiza techos operativos (ceiling)
y disparadores de actualización (upgrade trigger), alerta sobre riesgos de degradación silenciosa ('no-trigger')
y genera el libro mayor de deuda técnica en texto plano, JSON o Markdown.

Uso:
    python ponytail_debt.py [--dir .] [--marker atajo|shortcut] [--json] [--markdown] [--out PONYTAIL-DEBT.md]
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Asegurar codificación UTF-8 en consolas Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CARPETAS_IGNORADAS = {
    '.git', 'node_modules', 'dist', 'build', '.next', '.nuxt', '__pycache__',
    '.venv', 'venv', 'env', '.turbo', '.cache', 'coverage', '.idea', '.vscode'
}

EXTENSIONES_BINARIAS = {
    '.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz',
    '.lock', '.exe', '.dll', '.so', '.dylib', '.bin', '.parquet', '.db'
}

def ejecutar_git_grep(directorio_raiz: str, patron_regex: str):
    """Intenta utilizar git grep primero por velocidad y respeto a .gitignore."""
    cmd = [
        'git', 'grep', '--no-index', '--exclude-standard', '-nE',
        patron_regex
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=directorio_raiz,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        if proc.returncode in (0, 1):
            return proc.stdout.splitlines()
    except Exception:
        pass
    return None

def escaneo_recursivo_fallback(directorio_raiz: str, regex_compilada: re.Pattern):
    """Escáner de reserva cuando git no está disponible."""
    lineas_encontradas = []
    raiz = Path(directorio_raiz)
    for ruta_actual, carpetas, archivos in os.walk(raiz):
        carpetas[:] = [c for c in carpetas if c not in CARPETAS_IGNORADAS and not c.startswith('.')]
        for archivo in archivos:
            ruta_archivo = Path(ruta_actual) / archivo
            if ruta_archivo.suffix.lower() in EXTENSIONES_BINARIAS:
                continue
            try:
                with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f:
                    for num_linea, linea in enumerate(f, start=1):
                        coincidencia = regex_compilada.search(linea)
                        if coincidencia:
                            ruta_relativa = os.path.relpath(ruta_archivo, directorio_raiz).replace('\\', '/')
                            lineas_encontradas.append(f"{ruta_relativa}:{num_linea}:{linea.strip()}")
            except (OSError, UnicodeDecodeError):
                continue
    return lineas_encontradas

def parsear_linea_deuda(linea_cruda: str, regex_compilada: re.Pattern):
    """
    Parsea `<archivo>:<linea>:<contenido>` en un elemento estructurado de deuda.
    Convención esperada: `shortcut: <techo operativo>, <disparador de actualización>`
    o en español: `atajo: <techo operativo>, <disparador>`
    """
    partes = linea_cruda.split(':', 2)
    if len(partes) < 3:
        return None
    archivo, num_linea, contenido = partes[0], partes[1], partes[2].strip()

    coincidencia = regex_compilada.search(contenido)
    if not coincidencia:
        return None

    detalle = coincidencia.group(1).strip()
    detalle = re.sub(r'\s*\*/$', '', detalle)

    if ',' in detalle:
        parte_techo, parte_disparador = detalle.split(',', 1)
        techo = parte_techo.strip()
        disparador = parte_disparador.strip()
    else:
        techo = detalle.strip()
        disparador = ""

    sin_disparador = False
    if not disparador or disparador.lower() in ('none', 'ninguno', 'tbd', 'todo', 'later', 'despues', 'más adelante'):
        sin_disparador = True
        disparador = "sin-disparador (riesgo de degradación)"

    return {
        "archivo": archivo,
        "linea": int(num_linea) if num_linea.isdigit() else num_linea,
        "detalle": detalle,
        "techo": techo,
        "disparador": disparador,
        "sin_disparador": sin_disparador
    }

def escanear_deuda(directorio_raiz: str = ".", marcador_personalizado: str = None):
    if marcador_personalizado:
        regex_cruda = rf'(?:#|//|/\*)\s*{re.escape(marcador_personalizado)}:\s*(.*)'
        regex_git = rf'(#|//|/[*]) ?{re.escape(marcador_personalizado)}:'
    else:
        # Acepta tanto shortcut como atajo y el histórico ponytail
        regex_cruda = r'(?:#|//|/\*)\s*(?:shortcut|atajo|ponytail):\s*(.*)'
        regex_git = r'(#|//|/[*]) ?(shortcut|atajo|ponytail):'

    regex_compilada = re.compile(regex_cruda, re.IGNORECASE)

    lineas_crudas = ejecutar_git_grep(directorio_raiz, regex_git)
    if lineas_crudas is None:
        lineas_crudas = escaneo_recursivo_fallback(directorio_raiz, regex_compilada)

    elementos = []
    for linea in lineas_crudas:
        analizado = parsear_linea_deuda(linea, regex_compilada)
        if analizado:
            # Omitir menciones meta en documentación que explican la sintaxis del comando
            if '<el límite>' in analizado["detalle"] or '<the limit>' in analizado["detalle"] or '<techo>' in analizado["detalle"]:
                continue
            if analizado["archivo"].endswith(('SKILL.md', 'README.md', 'ponytail_debt.py', 'AGENTS.md')) and ('the limit' in analizado["detalle"] or 'límite' in analizado["detalle"]):
                continue
            elementos.append(analizado)

    return elementos

def formatear_texto(elementos):
    if not elementos:
        return "Sin deuda técnica de atajos. Libro de registro limpio."

    lineas = []
    mapa_archivos = {}
    for item in elementos:
        mapa_archivos.setdefault(item["archivo"], []).append(item)

    conteo_sin_disparador = 0
    for ruta, items_archivo in mapa_archivos.items():
        lineas.append(f"### {ruta}")
        for it in items_archivo:
            alerta_rot = " [RIESGO: sin-disparador]" if it["sin_disparador"] else ""
            lineas.append(f"- L{it['linea']}: techo: {it['techo']} | disparador: {it['disparador']}{alerta_rot}")
            if it["sin_disparador"]:
                conteo_sin_disparador += 1
        lineas.append("")

    lineas.append(f"**Total:** {len(elementos)} marcadores registrados, {conteo_sin_disparador} sin disparador de actualización.")
    return "\n".join(lineas)

def formatear_markdown(elementos):
    if not elementos:
        return "# Libro Mayor de Deuda Técnica (Ponytail)\n\nSin deuda técnica de atajos. Libro limpio.\n"

    lineas = [
        "# Libro Mayor de Deuda Técnica de Ponytail",
        "",
        "> Atajos y simplificaciones deliberadas registradas por Ponytail. Cada entrada define su techo operativo y su disparador de actualización.",
        "",
        "| Archivo | Línea | Techo Operativo / Simplificación | Disparador de Actualización | Estado |",
        "| :--- | :--- | :--- | :--- | :--- |"
    ]

    conteo_sin_disparador = 0
    for it in elementos:
        estado = "⚠️ `sin-disparador` (Riesgo de degradación)" if it["sin_disparador"] else "✅ Rastreado"
        if it["sin_disparador"]:
            conteo_sin_disparador += 1
        lineas.append(f"| `{it['archivo']}` | L{it['linea']} | {it['techo']} | {it['disparador']} | {estado} |")

    lineas.append("")
    lineas.append(f"**Resumen:** {len(elementos)} atajos rastreados ({conteo_sin_disparador} sin disparador definido).")
    return "\n".join(lineas)

def main():
    parser = argparse.ArgumentParser(description="Ponytail Debt Scanner - Escáner de Deuda Técnica")
    parser.add_argument("--dir", default=".", help="Directorio raíz a escanear (por defecto: .)")
    parser.add_argument("--marker", default=None, help="Marcador personalizado (por defecto: shortcut / atajo / ponytail)")
    parser.add_argument("--json", action="store_true", help="Salida en formato JSON estructurado")
    parser.add_argument("--markdown", action="store_true", help="Salida en tabla Markdown")
    parser.add_argument("--out", help="Ruta de archivo para guardar el reporte")

    args = parser.parse_args()
    elementos = escanear_deuda(args.dir, args.marker)

    if args.json:
        salida = json.dumps({"conteo": len(elementos), "elementos": elementos}, indent=2, ensure_ascii=False)
    elif args.markdown or (args.out and args.out.endswith('.md')):
        salida = formatear_markdown(elementos)
    else:
        salida = formatear_texto(elementos)

    if args.out:
        ruta_salida = Path(args.out)
        ruta_salida.parent.mkdir(parents=True, exist_ok=True)
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write(salida + "\n")
        print(f"Libro de deuda guardado en {args.out} ({len(elementos)} elementos).")
    else:
        print(salida)

if __name__ == "__main__":
    main()
