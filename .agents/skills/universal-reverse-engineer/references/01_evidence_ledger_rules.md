# SSOT: Reglas del Evidence Ledger y Epistemología Forense

Este documento establece la constitución epistémica obligatoria para toda investigación conducida bajo la skill **`universal-reverse-engineer`**. Se fundamenta en la arquitectura formal de REA (`rea-agents`).

---

## 1. Los Cuatro Estados Epistémicos Inmutables

Todo informe, conclusión, tabla o bloque de código DEBE clasificar estrictamente cada afirmación en uno de estos cuatro estados:

| Estado | Definición Técnica | Ejemplos en Investigación |
| :--- | :--- | :--- |
| **OBSERVACIÓN** (`Observation`) | Hecho físico o digital medido directamente en los bytes, sin interpretación ni suposición. | Bytes exactos de cabecera (`0x7F 'E' 'L' 'F'`), SHA-256 del archivo, offsets de secciones, strings literales encontrados, códigos de retorno HTTP o códigos de error de SO. |
| **DERIVACIÓN** (`Derivation`) | Conclusión matemática o lógica directa y necesaria deducida de una o más observaciones. | Tamaño desempaquetado de un archivo ASAR sumando los offsets del header, número de funciones exportadas en una tabla PE, entropía de Shannon calculada por ventana. |
| **INFERENCIA** (`Inference`) | Hipótesis técnica fundamentada basada en patrones, heurísticas o experiencia previa, sujeta a confirmación. | "El binario fue probablemente compilado con Go 1.22 debido a las cadenas en pclntab", "La ofuscación parece corresponder a JavaScript Obfuscator por los arrays de cadenas rotadas". |
| **DESCONOCIDO** (`Unknown`) | Brecha de información identificada donde no existe evidencia suficiente para concluir, documentada explícitamente. | "Se desconoce el contenido del payload cifrado en offset 0x4000", "No se observan símbolos de depuración", "La dirección de salto indirecto no pudo resolverse estáticamente". |

> [!CAUTION]
> **Prohibición Absoluta de Alucinación:** Queda terminantemente prohibido transformar una *Inferencia* en una *Observación*. Si un símbolo o una dirección es calculada dinámicamente en tiempo de ejecución, DEBE documentarse como `Unknown` en el análisis estático.

---

## 2. Estructura del Evidence Ledger

Toda investigación profunda debe mantener un registro de evidencia estructurado (en memoria o en informe final):

```json
{
  "evidence_id": "ev_20261102_001",
  "target": {
    "file_name": "target.exe",
    "sha256": "8e8f498fe11ff1740c2cd7d74b2bf101039f04c36e1ae2bab11122ef9cf5e344",
    "size_bytes": 1048576
  },
  "observations": [
    { "type": "magic_bytes", "offset": "0x00", "value": "MZ (0x4D 0x5A)" },
    { "type": "section_entropy", "section": ".text", "entropy": 6.42 },
    { "type": "section_entropy", "section": ".rsrc", "entropy": 7.89 }
  ],
  "derivations": [
    { "conclusion": "La sección .rsrc contiene datos comprimidos o cifrados debido a entropía > 7.5." }
  ],
  "inferences": [
    { "hypothesis": "Empaquetado con UPX o packer propietario.", "confidence": "medium" }
  ],
  "unknowns": [
    { "question": "¿Existe clave simétrica hardcodeada en .text para descifrar .rsrc?", "status": "unresolved" }
  ]
}
```

---

## 3. Manejo de Limitaciones y Contradicciones

1. **Limitaciones de Herramientas:** Si una herramienta devuelve resultados parciales (por ejemplo, Ghidra trunca una función debido a una asunción de `no-return`), la limitación debe registrarse explícitamente.
2. **Contradicciones:** Si dos fuentes difieren (por ejemplo, la cabecera PE indica 32-bit pero los opcodes contienen instrucciones de 64-bit), se documenta como una *Contradicción Abierta* sin forzar una resolución arbitraria.

---

## 4. Mitigación CWE-1236 en Exportaciones

Al exportar hallazgos a formatos tabulares (CSV, TSV, Markdown):
- Todo campo que comience con los caracteres `=`, `+`, `-`, `@`, `\t`, `\r`, `|`, `%` debe ser prefijado con un apóstrofo defensivo `'` para neutralizar inyecciones de fórmulas en hojas de cálculo.
