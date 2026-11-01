---
name: mcp-agentic-execution-core
version: 3.4.0
description: 'Motor agéntico definitivo de ejecución unificada, optimización de tokens y gobernanza cross-agent. Fusiona el cómputo procedural determinista en sandbox de dos niveles (Tier 1: QuickJS WebAssembly Isolates 64MB / Tier 0: CPython Safe AST Fallback) con Two-Phase Commit (2PC) Staging Transaccional y Confinamiento Anti-TOCTOU, protocolo canónico MCP Core 2026-07-28 Stateless-First con cabeceras L7 y Fijación de Esquemas (Anti Rug-Pull), defensa ante la Tríada Letal con neutralización de tokens especiales de plantillas de chat (GHSA-g5f9-3xfg-p9mf) y purga de esteganografía Unicode, confirmación humana MRTR (SEP-2322) blindada con HMAC-SHA256, optimización radical de esquemas MCP (COMPACT -99.2%, SLIM -88.5%, TOON v1.1), descubrimiento progresivo BM25 offline en <4ms, trazabilidad forense append-only en Hash Chains, resiliencia total de subprocesos según los 12 Axiomas de mcptoon (escudo anti-deadlock de pipes de 4KB/64KB, drenado asíncrono en chunks, preservación de tail diagnósticos y eliminación de procesos nietos huérfanos en Windows) y sincronización multi-agente con Junctions NTFS sin privilegios (Cursor, Windsurf, Claude Code, Cline).'
---

# ⚡ Agentic Execution Core — Motor Unificado de Cómputo, Optimización y Gobernanza

> **Autoridad:** Fuente de verdad única y canónica (SSOT) para la ejecución agéntica, tokenomics de alta eficiencia, mediación de herramientas bajo la especificación MCP Core `2026-07-28` (Stateless-First) y orquestación multi-agente.  
> **Estado:** **V3.4.0 ENTERPRISE HARDENED & FORENSICALLY SHIELDED.** Absorbe, armoniza y **depreca formalmente** a `mcp-tools-guide`, `tool-calling-code-mode` y `mcptoon`, asimilando los 12 Axiomas Defensivos de mcptoon (resiliencia de procesos OS, drenado asíncrono de buffers stderr, preservación de tail y cero fallos silenciosos) y los modelos de amenaza y directivas criptográficas de `Devia-CyberSecurity` (neutralización de delimitadores estructurales de chat `GHSA-g5f9-3xfg-p9mf`, purga de contrabando Unicode, fijación de firmas de herramientas MCP anti-rug pull, confinamiento de filesystem anti-TOCTOU y evaluación de mutabilidad cerrada por defecto). Opera en simbiosis arquitectónica con `forensic-audit` como inspector y certificador independiente.

---

## 1. Los 8 Pilares Constitucionales de la Ejecución Unificada

Toda interacción agéntica, diseño de conectores o flujo automatizado se somete a estos ocho principios inmutables:

```
┌────────────────────────────────────────────────────────────────────────┐
│             LOS 8 PILARES CONSTITUCIONALES DE LA EJECUCIÓN AGÉNTICA     │
├────────────────────────────────────────────────────────────────────────┤
│ 1. SEPARACIÓN DE PLANOS: Control Plane en Host (Python Stdlib);        │
│    Data Plane en Sandbox Aislado (Tier 1: QuickJS WASM / Tier 0: AST). │
│ 2. MCP CORE 2026-07-28 STATELESS-FIRST & TOOL PINNING: Cero sesiones   │
│    HTTP; cabeceras L7 Mcp-Method/Mcp-Name; digest SHA-256 anti-rug pull│
│ 3. CASCADA DE DESCUBRIMIENTO PROGRESIVO: Nivel 0 (COMPACT) ->          │
│    Nivel 1 (search BM25 offline) -> Nivel 2 (Signaturas .d.ts).        │
│ 4. RESILIENCIA DE PROCESOS OS & DRENADO ASÍNCRONO (mcptoon Axioms):   │
│    Escudo anti-deadlock de pipes (4KB Win/64KB Linux) con chunks crudos;│
│    deadlines finitos, tail de diagnóstico y purga de árboles huérfanos.│
│ 5. SERIALIZACIÓN ENRUTADA: Cómputo procedimental en sandbox; datos     │
│    cognitivos obligatoriamente en formato TOON v1.1 (-35% a -55% BPE). │
│ 6. DEFENSE-IN-DEPTH & ZWSP DEFANGING: Higienización NFKD, defanging de │
│    tokens de chat (GHSA-g5f9), purga Unicode y Context Provenance.     │
│ 7. DOBLE BARRERA HITL / MRTR CRIPTOGRÁFICO: Inspección AST con veto    │
│    Fail-Closed, y requestState firmado con HMAC-SHA256 (SEP-2322).     │
│ 8. GOBERNANZA CROSS-AGENT & ANTI-TOCTOU 2PC: Enlaces NTFS Junctions    │
│    sin admin; staging sin symlinks y ley Archive, Never Delete.        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Matriz Operativa de Decisión Táctica (Routing Determinista)

Aplica esta matriz en cada turno conversacional antes de ejecutar cualquier acción:

| Si la situación del turno presenta... | Nivel de Ejecución Mandatorio | Script / Motor Ejecutable | Referencia Autoritativa |
| :--- | :--- | :--- | :--- |
| **Inicializar sesión con múltiples servidores MCP** | **Nivel 0: Catálogo COMPACT + Tool Pinning** | `python scripts/core_gateway.py --exposure compact` | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) |
| **Buscar herramientas o consultar documentación** | **Nivel 1: Descubrimiento BM25 Offline (<4ms)** | `python scripts/doc_router.py resolve "<query>"` | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) |
| **Flujo simple (1-2 pasos) con análisis cualitativo** | **Nivel 2A: ReAct Optimizado + TOON v1.1** | `python scripts/toon_codec.py compare '<json>'` | [`02-tokenomics-and-bpe-optimization.md`](references/02-tokenomics-and-bpe-optimization.md) |
| **Flujo complejo (>3 pasos, bucles, o datos >50 KB)** | **Nivel 2B: Code Mode en Sandbox ($O(1)$)** | `python scripts/sandbox_adapter.py '<script>'` | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) |
| **Entrada de datos externos (scraping, emails, notas)** | **Blindaje: ZWSP Defanging + Context Provenance** | `python scripts/sanitizer.py '<text>' --wrap` | [`04-sandboxing-egress-zero-trust.md`](references/04-sandboxing-egress-zero-trust.md) |
| **Payload masivo devuelto por herramienta (>1.200 tok)** | **Nivel 2C: Captura Dual CCR + Hash Chain** | `python scripts/ccr_store.py store '<json>'` | [`05-resilience-ccr-staging-rollback.md`](references/05-resilience-ccr-staging-rollback.md) |
| **Verificar autenticidad de auditoría forense** | **Auditoría Forense: Verificación de Cadena** | `python scripts/ccr_store.py verify-chain` | [`08-enterprise-observability-hash-chains.md`](references/08-enterprise-observability-hash-chains.md) |
| **Operación con mutación, borrado o impacto financiero** | **Nivel 3: Pre-Flight AST Fail-Closed + MRTR** | `python scripts/ast_guard.py --test-mrtr` | [`06-hitl-ast-inspection-pausing.md`](references/06-hitl-ast-inspection-pausing.md) |
| **Sincronizar servidores MCP o Skills en 12+ agentes** | **Nivel 4: Sincronización NTFS Junctions** | `python scripts/sync_orchestrator.py sync-servers` | [`07-cross-agent-governance-ntfs.md`](references/07-cross-agent-governance-ntfs.md) |
| **Auditoría de salud y diagnóstico de latencias** | **Diagnóstico Integral de Subentornos** | `python scripts/health_doctor.py` | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) |

---

## 3. Arquitectura del Flujo de Ejecución

```mermaid
flowchart TD
    User([Usuario / Tarea Agéntica]) --> Router{¿Complejidad de la Tarea?}
    
    Router -->|1-2 Pasos / Juicio Semántico| L2A[Tier 1: Tool Calling Atómico + TOON v1.1]
    Router -->|>3 Pasos / Agregaciones / >50KB| L2B[Tier 2: Code Mode Programmatic PTC]
    
    L2A --> MCPBridge[core_gateway.py: Esquema SLIM MCP 2026-07-28 + Tool Pinning]
    MCPBridge --> SanitizerL1[sanitizer.py: ZWSP Defanging GHSA-g5f9 + Anti-Bidi]
    SanitizerL1 --> RespTOON[toon_codec.py: Retorno Tabular -48% tokens]
    RespTOON --> LLMFinal([Respuesta al Usuario])
    
    L2B --> PreFlight[ast_guard.py: Inspección Sintáctica AST Fail-Closed]
    PreFlight -->|Violación / Anti-SSRF| Reject([Veto de Seguridad Inmediato])
    PreFlight -->|Mutativo / No Read-Only| MRTRGate{Requiere Confirmación MRTR}
    MRTRGate -->|InputRequiredResult| HumanInput[Operador Humano: autoriza token firmado]
    HumanInput -->|Valida HMAC + ahash + Single-Use| SandboxSelect{¿WASM Runtime disponible?}
    MRTRGate -->|Lectura / Aprobado| SandboxSelect
    
    SandboxSelect -->|Sí: Hardened Enterprise| WASMSandbox[Tier 1: QuickJS WASM Isolate - 64MB Hard Limit]
    SandboxSelect -->|No: Zero-Deps Fallback| PySandbox[Tier 0: CPython Safe AST Sandbox]
    
    WASMSandbox --> RAMHeap[RAM Heap: 10.000 filas procesadas en 25ms]
    PySandbox --> RAMHeap
    RAMHeap -.->|Auditoría Append-Only| HashChain[ccr_store.py: Hash Chain SHA-256 + OTel traceparent]
    RAMHeap --> StagingCheck{¿Mutaciones de Disco?}
    StagingCheck -->|2PC Anti-TOCTOU .staging_*| Commit[Commit Atómico a Destino]
    StagingCheck -->|Fallo / Symlink Detectado| Rollback[Purga Total sin Huérfanos]
    Commit --> Distilled[Salida Destilada ~180 tokens + Handle CCR]
    Distilled --> LLMFinal
```

---

## 4. Índice Canónico de Referencias Especializadas (`references/`)

| # | Archivo | Dimensión Técnica y Contenido Clave |
|:---|:---|:---|
| 01 | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) | Separación formal: Control Plane en Host (Python Stdlib) vs. Data Plane en Sandbox. Adopción de MCP Core `2026-07-28` Stateless-First, cabeceras HTTP L7 (`Mcp-Method`/`Mcp-Name` SEP-2243) y `server/discover`. |
| 02 | [`02-tokenomics-and-bpe-optimization.md`](references/02-tokenomics-and-bpe-optimization.md) | Modelado matemático de complejidad: $O(N^2)$ en ReAct vs. $O(1)$ en Code Mode. Benchmarks BPE (`cl100k`/`o200k`), especificación formal TOON v1.1 y reducción 53% en tablas. |
| 03 | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) | Cascada en 3 niveles: COMPACT (~2.2 tok/tool) -> `search()` con BM25 offline en <4ms -> Entrega tipada en TypeScript `.d.ts` (ahorro 50% vs OpenAPI) con `additionalProperties: false`. |
| 04 | [`04-sandboxing-egress-zero-trust.md`](references/04-sandboxing-egress-zero-trust.md) | Sandboxing sub-5ms (QuickJS WASM / Python Safe AST), Egress Zero-Trust anti-SSRF (RFC 1918), mitigación de la Tríada Letal, ZWSP defanging ante special tokens (`GHSA-g5f9-3xfg-p9mf`), purga Unicode steganography y Context Provenance (`sanitizer.py`). |
| 05 | [`05-resilience-ccr-staging-rollback.md`](references/05-resilience-ccr-staging-rollback.md) | Armonización CCR dual: cómputo en RAM y persistencia en disco (cuota LRU 200 MB). Two-Phase Commit (2PC) Staging Context (.staging_*) con confinamiento Anti-TOCTOU, Rollback Hooks simétricos y salvaguarda FinOps. |
| 06 | [`06-hitl-ast-inspection-pausing.md`](references/06-hitl-ast-inspection-pausing.md) | Doble barrera HITL: inspección AST pre-flight con mutabilidad tipada contract-first y fallback Fail-Closed (`ast_guard.py`), y protocolo normativo MRTR (SEP-2322) con token `requestState` firmado (HMAC-SHA256). |
| 07 | [`07-cross-agent-governance-ntfs.md`](references/07-cross-agent-governance-ntfs.md) | Sincronización en 12+ agentes (Cursor, Windsurf, Claude Code, Cline, Roo, Zed). NTFS Directory Junctions sin privilegios en Windows, Drift Gate (código 2) y ley *Archive, Never Delete*. |
| 08 | [`08-enterprise-observability-hash-chains.md`](references/08-enterprise-observability-hash-chains.md) | Observabilidad OpenTelemetry GenAI 1.44.0, propagación W3C `traceparent` en `_meta` (SEP-414), Span Links de procedencia y cadenas forenses append-only inmutables (*Hash Chains* SHA-256). |

---

## 5. Harness de Verificación de Integridad

Para verificar que todos los motores de cálculo, codificación y seguridad operan al 100% en la máquina local:
```bash
python scripts/verify_engine.py
```
*Garantiza en frío: Cero dependencias externas en Control Plane (Stdlib Only), fidelidad round-trip TOON, persistencia CCR sin pérdida, cadenas forenses inmutables (Hash Chains), scoring BM25 offline, veto de seguridad AST Fail-Closed, MRTR criptográfico con defensa anti-tampering y anti-replay, higienización determinista con ZWSP defanging de tokens de chat, purga Unicode steganography y Context Provenance, MCP Core 2026-07-28 Stateless Gateway con fijación de esquemas (Anti Rug-Pull), ejecución determinista en Tier 1 (QuickJS WASM) y Tier 0 (CPython), y transaccionalidad Two-Phase Commit (2PC) con confinamiento anti-TOCTOU.*
