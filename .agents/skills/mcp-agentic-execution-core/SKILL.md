---
name: mcp-agentic-execution-core
version: 3.7.0
description: 'Motor agéntico definitivo de ejecución unificada, optimización de tokens, ingeniería de producción Code Mode y gobernanza cross-agent. Fusiona el cómputo procedural determinista en sandbox de dos niveles (Tier 1: QuickJS WebAssembly Isolates 64MB / Tier 0: CPython Safe AST Fallback) con las cinco topologías de ecosistema (Cliente, Servidor, Gateway, Provider-Hosted PTC OpenAI/Anthropic, Browser UI), espectro de cinco patrones (MCP Clásico, Tool Search, Code Mode, CLI Inner-Loop y Modo Estabilizado), Two-Phase Commit (2PC) Staging Transaccional Anti-TOCTOU, ejecución durable Abort-and-Replay / Sagas / Temporal, integración CRM/ERP segura (webhooks HMAC-SHA256, anti-SSRF, bloqueo optimista ETag, Circuit Breaker, ETL declarativo), protocolo canónico MCP Core 2026-07-28 Stateless-First con cabeceras L7, handles de negocio, tareas asíncronas SEP-2663, outputSchema/structuredContent, x-mcp-header, manejo dual de errores y Fijación de Esquemas (Anti Rug-Pull), defensa ante la Tríada Letal y modelo MAESTRO con escáner L1/L2, neutralización de tokens de chat (GHSA-g5f9-3xfg-p9mf), higiene OAuth 2.1 + EMA (SEP-990), IFC/GAAP y tokenización PII, confirmación humana MRTR (SEP-2322) y 5 patrones de compuerta HITL, optimización radical de esquemas y modelado TCO (COMPACT -99.2%, SLIM -88.5%, TOON v1.1), descubrimiento progresivo BM25 offline en <4ms, observabilidad OTel GenAI (SEP-414) + Hash Chains append-only, respuesta a incidentes CSIRT + WORM + KPIs, cinco puertas de preparación (pmcp test) + DevSecOps + FastMCP, resiliencia de subprocesos según los 12 Axiomas de mcptoon y sincronización multi-agente con Junctions NTFS sin privilegios y Regla de Ubicación Única.'
tags:
  - mcp
  - model-context-protocol
  - code-mode
  - programmatic-tool-calling
  - progressive-disclosure
  - sandboxing
  - crm-integration
  - prompt-injection-defense
  - oauth21
  - mrtr
  - stateless-architecture
  - opentelemetry
  - finops
  - forensics
  - fastmcp
  - incident-response
---

# ⚡ Agentic Execution Core — Motor Unificado de Cómputo, Optimización y Gobernanza

> **Autoridad:** Fuente de verdad única y canónica (SSOT) para la ejecución agéntica, tokenomics y modelado TCO, mediación e ingeniería de herramientas bajo la especificación MCP Core `2026-07-28` (Stateless-First), ciberseguridad, respuesta forense, integración empresarial/CRM, Code Mode y orquestación multi-agente.  
> **Estado:** **V3.6.0 ENTERPRISE HARDENED, TCO-CALIBRATED & FORENSICALLY SHIELDED.** Absorbe, armoniza y **depreca formalmente** a `mcp-tools-guide` (v1.1.0), `tool-calling-code-mode` y `mcptoon`, asimilando los 12 Axiomas Defensivos de mcptoon, los modelos de amenaza de `Devia-CyberSecurity`, el marco completo de arquitectura/seguridad/DevSecOps/CSIRT/FastMCP de `mcp-tools-guide`, y la evidencia empírica, topologías, TCO, Sagas durables, modelo MAESTRO, IFC/GAAP, observabilidad OTel GenAI SEP-414 y Cinco Puertas de Preparación de Code Mode 2025–2026. Opera en simbiosis arquitectónica con `forensic-audit` como inspector y certificador independiente.

---

## 1. Los 8 Pilares Constitucionales de la Ejecución Unificada

Toda interacción agéntica, diseño de conectores MCP o flujo automatizado se somete a estos ocho principios inmutables:

```
┌────────────────────────────────────────────────────────────────────────┐
│             LOS 8 PILARES CONSTITUCIONALES DE LA EJECUCIÓN AGÉNTICA     │
├────────────────────────────────────────────────────────────────────────┤
│ 1. SEPARACIÓN DE PLANOS Y UBICACIÓN ÚNICA: Control Plane en Host       │
│    (Python Stdlib); Data Plane en Sandbox aislado. Regla de Ubicación  │
│    Única: nunca habilitar Code Mode en harness y gateway a la vez.     │
│ 2. MCP CORE 2026-07-28 STATELESS-FIRST & TOOL PINNING: Cero sesiones   │
│    HTTP; handles explícitos; cabeceras L7; tasks SEP-2663; outputSchema│
│ 3. DISEÑO ATÓMICO, CASCADA PROGRESIVA & TCO HÍBRIDO: Hard cap <128     │
│    tools; COMPACT / Tool Search -> BM25 (<4ms) -> .d.ts + return-shape │
│ 4. RESILIENCIA OS, INTEGRACIÓN CRM & DURABILIDAD: Drenado 4KB/64KB,    │
│    wall_clock_timeout, ETags, Circuit Breaker, Abort-and-Replay/Sagas  │
│ 5. SERIALIZACIÓN ENRUTADA: Cómputo en RAM O(1); datos cognitivos en    │
│    TOON v1.1; manejo dual de errores; destilación a Modo Estabilizado  │
│ 6. DEFENSE-IN-DEPTH, OAUTH 2.1/EMA, MAESTRO & IFC/GAAP: Zero Token     │
│    Passthrough, ZWSP GHSA-g5f9, L1/L2, Provenance, PII & taint-tracking│
│ 7. DOBLE BARRERA HITL / MRTR CRIPTOGRÁFICO: Prohibido SSE inverso      │
│    (SEP-2260); 5 compuertas deterministas; AST Fail-Closed + HMAC.     │
│ 8. OBSERVABILIDAD, CSIRT, 2PC & CROSS-AGENT: OTel SEP-414, Hash Chains │
│    WORM, 5 Puertas pmcp test, Junctions NTFS y Archive Never Delete.   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Matriz Operativa de Decisión Táctica (Routing Híbrido Determinista)

Aplica esta matriz calibrada por TCO y gobernanza en cada turno conversacional antes de ejecutar cualquier acción:

| Si la situación del turno presenta... | Nivel de Ejecución Mandatorio | Script / Motor Ejecutable | Referencia Autoritativa |
| :--- | :--- | :--- | :--- |
| **Inicializar sesión con múltiples servidores MCP** | **Nivel 0: Catálogo COMPACT + Tool Pinning** | `python scripts/core_gateway.py --exposure compact` | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) |
| **Cómputo batch costoso o trabajos externos en segundo plano** | **Extensión Async Tasks (`tasks/get` + `tasks/update`)** | Handles en BD + `io.modelcontextprotocol/tasks` | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) |
| **Herramienta con >20 variantes REST o >128 tools** | **Consolidación Atómica + Paginación + Resource Links** | `core_gateway.validate_x_mcp_headers()` | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) |
| **Catálogo pequeño (<10–15 tools) o flujo lineal 1–2 pasos** | **Nivel 2A: MCP Clásico / ReAct + TOON v1.1** | `python scripts/toon_codec.py compare '<json>'` | [`02-tokenomics-and-bpe-optimization.md`](references/02-tokenomics-and-bpe-optimization.md) |
| **Catálogo amplio (>10K tok / >5% ctx), 1–2 pasos, respuesta corta** | **Nivel 1: Tool Search sin Code Mode (BM25 <4ms)** | `python scripts/doc_router.py resolve "<query>"` | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) |
| **Desarrollo local monousuario (`git`, `gh`, `jq`, `rg`)** | **Bucle Interno: CLI Nativa + `SKILL.md`** | CLI local + archivos `SKILL.md` | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) |
| **Flujo multipaso (>3 pasos, bucles, joins o carga >10K tok / >50 KB)** | **Nivel 2B: Code Mode en Sandbox ($O(1)$)** *(evaluar fallback en 3+ servidores complejos)* | `python scripts/sandbox_adapter.py '<script>'` | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) |
| **Flujo complejo repetitivo ya validado y estable en prod** | **Modo Estabilizado (Snippets / Skills versionados)** | Artefactos congelados / `saveSnippet()` | [`09-decision-framework-testing-roadmap.md`](references/09-decision-framework-testing-roadmap.md) |
| **Autenticación contra CRM / APIs aguas abajo** | **OAuth 2.1 PRM/CIMD + EMA (Zero Token Passthrough)** | RFC 8693 Token Exchange + `validate_l7_headers()` | [`04-sandboxing-egress-zero-trust.md`](references/04-sandboxing-egress-zero-trust.md) |
| **Entrada de datos externos (scraping, emails, notas CRM)** | **Blindaje: ZWSP + L1 Multi-Vista + Provenance + PII/IFC** | `python scripts/sanitizer.py '<text>' --wrap --l1-risk` | [`04-sandboxing-egress-zero-trust.md`](references/04-sandboxing-egress-zero-trust.md) |
| **Webhooks, concurrencia o fallos parciales en APIs/scripts** | **HMAC-SHA256 + Anti-SSRF + ETag + Circuit Breaker + Sagas** | `core_gateway.verify_webhook_hmac()` / `validate_outbound_url_anti_ssrf()` | [`05-resilience-ccr-staging-rollback.md`](references/05-resilience-ccr-staging-rollback.md) |
| **Payload masivo devuelto por herramienta (>1.200 tok)** | **Nivel 2C: Captura Dual CCR + Hash Chain** | `python scripts/ccr_store.py store '<json>'` | [`05-resilience-ccr-staging-rollback.md`](references/05-resilience-ccr-staging-rollback.md) |
| **Verificar autenticidad forense, OTel o respuesta CSIRT** | **Auditoría Forense + Playbook CSIRT / WORM / KPIs** | `python scripts/ccr_store.py verify-chain` | [`08`](references/08-enterprise-observability-hash-chains.md) · [`11`](references/11-incident-response-forensics-kpis.md) |
| **Operación con mutación, borrado o impacto financiero** | **Nivel 3: Pre-Flight AST Fail-Closed + MRTR / Sagas** | `python scripts/ast_guard.py --test-mrtr` | [`06-hitl-ast-inspection-pausing.md`](references/06-hitl-ast-inspection-pausing.md) |
| **Sincronizar servidores MCP o Skills en 12+ agentes** | **Nivel 4: Sincronización NTFS Junctions (Ubicación Única)** | `python scripts/sync_orchestrator.py sync-servers` | [`07-cross-agent-governance-ntfs.md`](references/07-cross-agent-governance-ntfs.md) |
| **Validar pre-deploy (DevSecOps/FastMCP) o contradicciones** | **5 Puertas + Checklist 13 pts + Backlog Contradicciones** | `python scripts/health_doctor.py` | [`09`](references/09-decision-framework-testing-roadmap.md) · [`10`](references/10-contradictions-pending-resolution.md) |
| **Elegir stack Code Mode (Cloudflare vs. Node/TS/Python/MicroVM)** | **Anatomía 6 Capas + Rutas A/B/C + Matriz 2026** | `@cloudflare/codemode` · `@ai-sdk/code-mode` · FastMCP/Monty | [`12-codemode-implementations-and-ecosystem.md`](references/12-codemode-implementations-and-ecosystem.md) |

---

## 3. Arquitectura del Flujo de Ejecución

```mermaid
flowchart TD
    User([Usuario / Tarea Agéntica]) --> Router{¿Perfil de Carga y TCO?}
    
    Router -->|1-2 Pasos / Catálogo <15 tools| L2A[Tier 1: Tool Calling Atómico + TOON v1.1]
    Router -->|Catálogo >10K tok / 1-2 pasos cortos| TS[Tool Search BM25 / SEP-1888 sin Sandbox]
    Router -->|Multipaso / Bucles / Datos >10K-50KB| L2B[Tier 2: Code Mode Programmatic PTC]
    Router -->|Flujo Repetitivo Validado| STAB[Modo Estabilizado: Snippet / Skill Versionado]
    
    L2A --> MCPBridge[core_gateway.py: Esquema SLIM MCP 2026-07-28 + Tool Pinning]
    TS --> MCPBridge
    MCPBridge --> SanitizerL1[sanitizer.py: ZWSP Defanging GHSA-g5f9 + Anti-Bidi + PII]
    SanitizerL1 --> RespTOON[toon_codec.py: Retorno Tabular -53.1% tokens]
    RespTOON --> LLMFinal([Respuesta al Usuario])
    
    L2B --> PreFlight[ast_guard.py: Inspección Sintáctica AST Fail-Closed + outputSchema]
    PreFlight -->|Violación / Anti-SSRF| Reject([Veto de Seguridad Inmediato])
    PreFlight -->|Mutativo / No Read-Only| MRTRGate{Compuerta HITL / MRTR / Abort-and-Replay}
    MRTRGate -->|InputRequiredResult| HumanInput[Operador Humano: autoriza token firmado]
    HumanInput -->|Valida HMAC + ahash + Single-Use| SandboxSelect{¿WASM / VM disponible?}
    MRTRGate -->|Lectura / Aprobado| SandboxSelect
    
    SandboxSelect -->|Sí: Hardened Enterprise| WASMSandbox[Tier 1: QuickJS WASM Isolate - 64MB + wall_clock_timeout]
    SandboxSelect -->|No: Portable Fallback| PySandbox[Tier 0: CPython Safe AST Sandbox]
    
    WASMSandbox --> RAMHeap[RAM Heap: 10.000 filas procesadas en 25ms]
    PySandbox --> RAMHeap
    RAMHeap -.->|4 Artefactos + OTel SEP-414| HashChain[ccr_store.py: Hash Chain SHA-256 + params._meta]
    RAMHeap --> StagingCheck{¿Mutaciones / Sagas?}
    StagingCheck -->|2PC Anti-TOCTOU .staging_*| Commit[Commit Atómico a Destino]
    StagingCheck -->|Fallo / Symlink Detectado| Rollback[Purga Total + Saga revert inverso]
    Commit --> Distilled[Salida Destilada + Handle CCR]
    Distilled --> LLMFinal
```

---

## 4. Índice Canónico de Referencias Especializadas (`references/`)

| # | Archivo | Dimensión Técnica y Contenido Clave |
| :--- | :--- | :--- |
| 01 | [`01-unified-architecture-planes.md`](references/01-unified-architecture-planes.md) | Axioma MCP sobre APIs REST, Control vs. Data Plane, MCP Core `2026-07-28` (`SEP-2575`/`2567`/`2243`/`2549`/`2663` Async Tasks/`2577` Deprecaciones), handles de negocio, `subscriptions/listen`, **5 topologías** (ZDR/HIPAA y Claude Code) y **espectro de 5 patrones** (CLI inner-loop vs. MCP y Modo Estabilizado). |
| 02 | [`02-tokenomics-and-bpe-optimization.md`](references/02-tokenomics-and-bpe-optimization.md) | Complejidad $O(N^2)$ vs. $O(1)$, **tabla empírica de 11 fuentes (2025–2026)**, **4 leyes de TCO y punto de equilibrio** (asimetría 3x–8x + *prompt caching*, Paradoja de Latencia, `return-shape`, degradación en 3 servidores), benchmarks BPE (`cl100k`/`o200k`) y especificación **TOON v1.1**. |
| 03 | [`03-progressive-discovery-bm25-dts.md`](references/03-progressive-discovery-bm25-dts.md) | 4 primitivas MCP y *Resource Links*, hard cap 128 tools y consolidación atómica, cascada en 3 niveles (**SEP-1821/1881/1888** + BM25 <4ms + `.d.ts`), **JSON Schema 2020-12** (`x-mcp-header`, **`outputSchema`/`structuredContent`**), stubs `ty`/AST, caché y **manejo dual de errores** sin fuga de trazas. |
| 04 | [`04-sandboxing-egress-zero-trust.md`](references/04-sandboxing-egress-zero-trust.md) | **Matriz de 7 sustratos + CVEs hasta nov 2026**, `sandbox-per-task`, `wall_clock_timeout_secs`, **5 vectores forenses CRM y cadena de suministro**, **MAESTRO (16 clases)**, flujo **OAuth 2.1 (`2026-07-28`) PRM/CIMD + EMA (SEP-990)**, endurecimiento OS/contenedor, **4 barreras + motor L1/L2 (93 regex/50 señales)**, PII e **IFC/GAAP**. |
| 05 | [`05-resilience-ccr-staging-rollback.md`](references/05-resilience-ccr-staging-rollback.md) | Protocolo CCR dual (RAM + disco LRU 200 MB), 2PC Staging Anti-TOCTOU, **durabilidad en producción** (`@cloudflare/codemode` *Abort-and-Replay* + Sagas `revert`, PydanticAI + Temporal `ModelRetry`), **integración CRM segura** (TLS/mTLS, webhooks HMAC-SHA256, anti-SSRF, `Idempotency-Key`, bloqueo optimista `ETag`, backoff + *Circuit Breaker*, ETL `strip_fields`) y FinOps fallback. |
| 06 | [`06-hitl-ast-inspection-pausing.md`](references/06-hitl-ast-inspection-pausing.md) | Brecha de aprobación (`arXiv:2611.02527`), prohibición SSE inverso (**SEP-2260**), **5 patrones deterministas de compuerta HITL**, inspección AST pre-flight `ast_guard.py`, protocolo **MRTR (SEP-2322)** (`InputRequiredResult`, Regla de Caja Negra, vectores sobre `requestState`, 3 invariantes criptográficos y respuestas parciales). |
| 07 | [`07-cross-agent-governance-ntfs.md`](references/07-cross-agent-governance-ntfs.md) | Sincronización en 12+ agentes (Cursor, Windsurf, Claude Code, Cline, Roo, Zed, Antigravity), **Regla de Ubicación Única** (Speakeasy), NTFS Directory Junctions sin privilegios, Drift Gate (exit 2) y ley *Archive, Never Delete*. |
| 08 | [`08-enterprise-observability-hash-chains.md`](references/08-enterprise-observability-hash-chains.md) | Solución a la **"trampa del código desechable"** (4 artefactos), **OTel GenAI v1.44.0 / SEP-414** (`params._meta`, tabla de estabilidad, *Runaway Loops* >15 turnos, redacción PII opt-in), pilas Goose/Jaeger/ClickHouse, Logfire y Phoenix, y **Hash Chains SHA-256** append-only (7 campos forenses). |
| 09 | [`09-decision-framework-testing-roadmap.md`](references/09-decision-framework-testing-roadmap.md) | **Marco de decisión híbrida (7 perfiles)**, **4 compuertas DevSecOps + 5 Puertas `pmcp test` + Promptfoo**, GitHub Actions CI/CD, **pipeline en 5 fases + hoja de ruta en 6 pasos**, **10 anti-patrones**, **checklist forense pre-deploy de 13 puntos** e **implementación de referencia FastMCP en Python**. |
| 10 | [`10-contradictions-pending-resolution.md`](references/10-contradictions-pending-resolution.md) | **Cola de arbitraje técnico (1 activa: `CONTRA-AEC-15`):** Las 14 históricas (`CONTRA-AEC-01`–`14`) fueron resueltas y purgadas; `CONTRA-AEC-15` registra el desfase SDK v1 vs. `2026-07-28` y fallo de `outputSchema` (`EvalError`) en `@cloudflare/codemode` v0.5.3–v0.5.6. |
| 11 | [`11-incident-response-forensics-kpis.md`](references/11-incident-response-forensics-kpis.md) | **Playbook CSIRT en 6 fases** (0d–8d), preservación de evidencia forense, cadena de custodia y **almacenamiento WORM** (SHA-256 / RAM / `dd`), **7 KPIs operativos y umbrales de alerta**, y **matriz de riesgos vs. mitigaciones en 10 capas**. |
| 12 | [`12-codemode-implementations-and-ecosystem.md`](references/12-codemode-implementations-and-ecosystem.md) | **Anatomía en 6 capas, Rutas A/B/C con código completo** (Cloudflare `@cloudflare/codemode`, Node/TS Vercel/TanStack/QuickJS, Python FastMCP 3.1+ + Monty), **mapa de dependencia/costos Cloudflare** (`workerd`, $5/mes, 128 MB) y **matriz comparativa/decisión 2026** (Rivet, `pctx`, `mcp-use`, Deno Sandbox, Daytona, Metorial). |

---

## 5. Harness de Verificación de Integridad

Para verificar que todos los motores de cálculo, codificación, gateway y seguridad operan al 100% en la máquina local:
```bash
python scripts/verify_engine.py
python scripts/health_doctor.py
```
*Garantiza en frío: Cero dependencias externas en Control Plane (Stdlib Only), fidelidad round-trip TOON, persistencia CCR sin pérdida, cadenas forenses inmutables (Hash Chains), scoring BM25 offline, veto de seguridad AST Fail-Closed, MRTR criptográfico con defensa anti-tampering y anti-replay, higienización determinista con ZWSP defanging de tokens de chat, tokenización bidireccional PII, detección L1 multi-vista con Leet-speak/Base64, purga Unicode steganography y Context Provenance, MCP Core 2026-07-28 Stateless Gateway con validación L7 SEP-2243, `x-mcp-header`, anti-SSRF, HMAC webhooks, errores duales y fijación de esquemas (Anti Rug-Pull), ejecución determinista en Tier 1 (QuickJS WASM) y Tier 0 (CPython), y transaccionalidad Two-Phase Commit (2PC) con confinamiento anti-TOCTOU.*
