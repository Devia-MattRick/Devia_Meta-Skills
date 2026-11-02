---
name: universal-reverse-engineer
description: Skill universal y soberana de ingeniería inversa, auditoría forense profunda y reconstrucción clean-room de software. Absorbe el 100% del conocimiento de REA (Reverse Engineer Anything) a través de más de 40 formatos: binarios nativos (PE, ELF, Mach-O, Fat64, DOS), aplicaciones JavaScript y Electron (ASAR, Fuses, Source Maps, AST, Wakaru), plataformas móviles (Android APK, DEX, Smali, Flutter Dart, HarmonyOS), máquinas virtuales (.NET CIL, WebAssembly WASM/WAT, EVM Bytecode, Unity IL2CPP, Godot PCK), modelos de IA (GGUF, Safetensors), tráfico y hardware (PCAP/PCAPNG, TShark, Sigrok, Linux Core Dumps, Frida) y auditoría arquitectónica de repositorios completos con replicación clean-room.
metadata:
  version: "1.0.0"
  author: "Antigravity Engineering / REA Knowledge Foundation"
  decoupled: true
---

# Universal Reverse Engineer

Esta skill proporciona las directivas metodológicas, heurísticas forenses, herramientas autónomas en Python y flujos de trabajo de ingeniería inversa para **deconstruir cualquier artefacto de software**, comprender su funcionamiento interno y guiar su reconstrucción sin necesidad de código fuente original.

Es **100% independiente y desacoplada**: puede ser transferida a cualquier repositorio de código o carpeta global de skills (`.agents/skills/` o `~/.gemini/antigravity/builtin/skills/`) manteniendo la totalidad de sus capacidades.

---

## 1. Modelo de Ejecución Tri-Capa

La skill opera bajo una jerarquía adaptativa que garantiza análisis inmediato a costo $0 y sin dependencias obligatorias:

```mermaid
flowchart TD
    TARGET["Objetivo Suministrado (Archivo, Carpeta, Binario, Captura)"] --> ROUTE{"Tri-Capa de Ejecución"}
    
    ROUTE -->|"Capa 1: Inmediata"| SCRIPT["Scripts Autónomos en scripts/<br/>(Python 3 puro, cero dependencias)"]
    SCRIPT -->|"Triage, Entropía, Strings, ASAR, Inventario"| R1["Resultados Estáticos Inmediatos"]
    
    ROUTE -->|"Capa 2: Herramientas del Sistema"| HOST["CLI Instalada en el Host<br/>(strings, objdump, tshark, jadx, gdb)"]
    HOST -->|"Desensamblado, Redes, Depuración"| R2["Análisis Profundo Local"]
    
    ROUTE -->|"Capa 3: Motor REA Global (On-Demand)"| REA["npx -y rea-agents@latest o MCP Global<br/>(Ghidra Headless, Hopper, Call Graphs)"]
    REA -->|"Decompilación C/C++ y Xrefs"| R3["Evidencia Nivel Kernel/AST"]
```

1. **Capa 1 — Scripts Autónomos Embebidos (`scripts/`):**
   - No requieren `pip`, ni `npm`, ni compiladores. Funcionan en cualquier máquina con Python 3.8+:
     - `rea_triage.py`: Detección instantánea de formato, magic bytes, hashes y arquitectura.
     - `entropy_analyzer.py`: Cálculo de entropía de Shannon por ventanas para detectar packers/cifrado.
     - `string_harvester.py`: Extracción semántica clasificada (URLs, IPs, endpoints, keys, tokens).
     - `asar_extractor.py`: Desempaquetado e inspección de aplicaciones Electron ASAR.
     - `inventory_repo.py`: Cartografía y auditoría de repositorios de código fuente.
2. **Capa 2 — Herramientas del Host (Bring Your Own Tools):**
   - Si están en el `PATH`, la skill las orquesta directamente: `objdump`, `readelf`, `tshark`, `jadx`, `apktool`, `sigrok-cli`, `gdb`.
3. **Capa 3 — Motor REA Global (Desacoplado de la ruta física local):**
   - Cuando se requiere decompilación C profunda, puentes inter-proceso o grafos de llamadas avanzados:
     ```bash
     npx -y rea-agents@latest <subcomando> [argumentos] --json
     ```
   - O mediante el servidor MCP `rea` si está registrado en el entorno global del agente.

---

## 2. Los 4 Estados Epistémicos Inmutables (Evidence Ledger)

Toda afirmación en una investigación debe categorizarse rigurosamente conforme a [Reglas del Evidence Ledger](references/01_evidence_ledger_rules.md):

- **OBSERVACIÓN:** Hecho medido directamente en los bytes (offset exacto, SHA-256, opcodes, string literal).
- **DERIVACIÓN:** Conclusión matemática/lógica obligada (tamaño sumado, entropía calculada).
- **INFERENCIA:** Hipótesis técnica basada en heurísticas o similitudes (requiere comprobación).
- **DESCONOCIDO (`Unknown`):** Brecha de información explícita donde la evidencia es insuficiente.

---

## 3. Matriz de Enrutamiento por Tipo de Objetivo

Identifica el artefacto suministrado y sigue la guía de referencia correspondiente:

| Tipo de Objetivo | Formatos / Extensiones | Script de Capa 1 | Guía de Referencia SSOT |
| :--- | :--- | :--- | :--- |
| **Binarios Nativos** | `.exe`, `.dll`, `.so`, `.dylib`, ELF, Mach-O, DOS `.com` | `rea_triage.py`, `entropy_analyzer.py` | [02_native_binary_triage.md](references/02_native_binary_triage.md) |
| **Electron & Web** | `.asar`, bundles `.js`, `.map`, Fuses de Electron | `asar_extractor.py`, `string_harvester.py` | [03_javascript_electron_web.md](references/03_javascript_electron_web.md) |
| **Móviles** | `.apk`, `.aab`, `.dex`, Flutter `libapp.so`, `.hap` | `rea_triage.py`, `string_harvester.py` | [04_mobile_android_flutter.md](references/04_mobile_android_flutter.md) |
| **Managed & VMs** | .NET `.dll`, `.wasm`, `.wat`, EVM hex, Unity `global-metadata.dat` | `rea_triage.py` | [05_managed_wasm_evm.md](references/05_managed_wasm_evm.md) |
| **Red, Señales & Crashes** | `.pcap`, `.pcapng`, `.sr` (sigrok), Linux core dumps | `rea_triage.py` | [06_network_hardware_crash.md](references/06_network_hardware_crash.md) |
| **Repositorios de Código** | Carpetas locales de proyectos (cualquier lenguaje) | `inventory_repo.py` | [07_repository_reverse_eng.md](references/07_repository_reverse_eng.md) |
| **Replicación Clean-Room** | Reconstrucción de apps comerciales sin infringir IP | N/A (Metodología de 11 fases) | [08_clean_room_replica.md](references/08_clean_room_replica.md) |

---

## 4. Protocolo Operativo Paso a Paso

```mermaid
flowchart LR
    P1["1. Triage Inicial"] --> P2["2. Extracción & Cosecha"]
    P2 --> P3["3. Análisis Profundo"]
    P3 --> P4["4. Documentación Ledger"]
    P4 --> P5["5. Reconstrucción Clean-Room"]
```

### Paso 1: Triage Inicial
Ejecuta la identificación y verificación de integridad:
```bash
python scripts/rea_triage.py <objetivo>
python scripts/entropy_analyzer.py <objetivo>
```
*Si la entropía supera 7.2, prioriza detectar el algoritmo de compresión/cifrado antes de desensamblar.*

### Paso 2: Cosecha Semántica
Extrae endpoints, URLs, secretos o tokens interesantes:
```bash
python scripts/string_harvester.py <objetivo>
```

### Paso 3: Análisis de Lógica y Decompilación
- Para **Electron**: Desempaqueta con `python scripts/asar_extractor.py <app.asar> --extract ./src_extracted` y analiza los canales IPC y Source Maps.
- Para **Android**: Decompila con JADX o Apktool y busca actividades y servicios exportados en el `AndroidManifest.xml`.
- Para **Binarios Nativos**: Si hay REA global disponible:
  ```bash
  npx -y rea-agents@latest procedure-pseudo-code <procedimiento> --json
  ```
  O desensambla localmente con `objdump -d -M intel`.
- Para **Repositorios**: Cartografía completa con `python scripts/inventory_repo.py <carpeta>`.

### Paso 4: Emisión del Informe con Evidence Ledger
Todo informe final debe estructurarse con:
1. **Resumen Ejecutivo y Arquitectura Global.**
2. **Registro de Evidencia (Evidence Ledger):** Observaciones, Derivaciones, Inferencias y Desconocidos.
3. **Flujos de Datos y Diagramas Mermaid:** Secuencias de llamada y diagramas de componentes.
4. **Matriz de Vulnerabilidades o Puntos Ciegos:** Límites de validación, credenciales embebidas, rutas no autenticadas.

### Paso 5: Reconstrucción Clean-Room (Si el usuario solicita replicar)
Aplica estrictamente las **11 fases del protocolo Replica** ([`08_clean_room_replica.md`](references/08_clean_room_replica.md)) para reconstruir el comportamiento, las pantallas y los modelos relacionales en código moderno limpio, garantizando 0% de infracción de propiedad intelectual.
