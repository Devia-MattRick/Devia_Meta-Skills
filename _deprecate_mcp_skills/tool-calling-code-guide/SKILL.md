---
name: tool-calling-code-mode
version: 1.0.0-deprecated
description: >
  [DEPRECADA / SUPERADA] Esta skill ha sido consolidada y deprecada en favor de
  agentic-execution-core (v3.0.0). No utilizar directamente para evitar inconsistencias
  arquitectónicas. Consultar agentic-execution-core para la ejecución unificada en sandbox,
  tokenomics BPE, descubrimiento BM25 y gobernanza cross-agent sin contradicciones.
tags:
  - deprecated
  - code-mode
  - mcp
---

# ⚠️ [SKILL DEPRECADA] — Consolidada en `agentic-execution-core`

> [!WARNING]
> **ESTA SKILL HA SIDO DEPRECADA Y REEMPLAZADA FORMALMENTE.**  
> Todas las directivas de arquitectura, modelado matemático $O(1)$, sandboxing V8/Wasm, Egress Zero-Trust, AST pre-flight y promesas suspendibles han sido absorbidas, armonizadas y perfeccionadas en la nueva skill canónica y definitiva:  
> 🔗 **[`agentic-execution-core`](file:///k:/mcp-tools-fix/.agents/skills/agentic-execution-core/SKILL.md)**.
>
> **Motivo de la Deprecación:** Resolver las tensiones operativas y contradicciones entre el cómputo en memoria efímera y la persistencia de auditoría, integrando la suite local sin dependencias (TOON v1.1, CCR Store, BM25 offline y Junctions NTFS).

---
> **Paradigmas Gobernados:** *Tool Calling Atómico Tradicional* (ReAct / JSON-RPC MCP) y *Code Mode / Programmatic Tool Calling* (PTC sobre V8 Isolates y WebAssembly).
> **Ecosistema y Runtimes de Referencia:** Runtimes V8 Isolates (Deno Core / Cloudflare Workers Dynamic Isolates), WebAssembly (Wasmtime), micro-contenedores (Firecracker / Docker), Model Context Protocol (MCP Core 2026-07-28), TypeScript / JavaScript y Python.

---

## 🧭 Índice Maestro de Referencias Especializadas por Dimensión

Esta skill estructura todo el conocimiento técnico extraído de la documentación forense en **8 dimensiones especializadas** ubicadas en el subdirectorio `references/`. Cada documento profundiza exhaustivamente en su dominio técnico sin pérdida de detalle ni redundancias:

| # | Dimensión / Área Técnica | Archivo de Referencia | Contenido Clave |
|:---|:---|:---|:---|
| 01 | **Fundamentos y Protocolos de Descubrimiento** | [`01-architectural-foundations-discovery-protocols.md`](references/01-architectural-foundations-discovery-protocols.md) | Análisis de interfaces declarativas vs. tipadas (`.d.ts`), sobrecarga volumétrica en 2.500 endpoints (~1.17M tokens en JSON Schema vs. ~475K en `.d.ts`), prevención del *context rot*, modelo de *Progressive Disclosure*, las primitivas `search()` y `execute()`, los 3 motores de descubrimiento (BM25 sub-4ms, reflexión dinámica en sandbox 2-8ms, búsqueda vectorial densa 12-45ms) y distribución de tráfico en producción (Single-Turn 65-70% vs. Two-Turn 30-35%). |
| 02 | **Ciclo de Vida, Latencia y Modelado Matemático** | [`02-execution-lifecycle-latency-mathematical-modeling.md`](references/02-execution-lifecycle-latency-mathematical-modeling.md) | Topología WAN vs. LAN troncal ($t_{\text{LAN}} < 2\text{ ms}$), escenario de 4 pasos (`search_customer`, `get_transactions`, `calculate_risk`, `post_summary`), formalización matemática de complejidad cuadrática $T_{\text{in}}^{\text{total}} \in O(N^2)$ y latencia $L_{\text{ReAct}}$ vs. colapso a $O(1)$ en Code Mode, benchmarks de Anthropic (ahorro 37% E2E, 98,7% en sobrecarga de contexto, aumento de precisión GIA 46,5% a 51,2%, Opus 4 49% a 74%), métricas de Cloudflare (reducción 99,9% en catálogo) y procesamiento de volcados masivos (20 MB / 15.000 filas en heap de 128-512 MB con filtrado a 180 tokens). |
| 03 | **Ecosistemas de la Industria y Runtimes** | [`03-industry-ecosystems-runtimes-topologies.md`](references/03-industry-ecosystems-runtimes-topologies.md) | Arquitectura de Anthropic Claude PTC (`code_execution_20260120`, `allowed_callers`, `server_tool_use`, suspensión con `caller.tool_id`, `container_id`, `code_execution_tool_result`, timeout 4 min, recolección 5 min, retención 30 días), patrones Cloudflare (*Single Code Tool* `codemode.*` vs. *Search and Execute* con `@cloudflare/codemode` y límite de 6.000 tokens), paradigmas convergentes (OpenAI Responses API con V8 efímero y fingerprints, Hugging Face `smolagents` `ToolCallingAgent` vs. `CodeAgent`, Amazon Bedrock ECS con doble proceso y marcadores `__PTC_TOOL_CALL__` / `__PTC_OUTPUT__`), y arquitectura de 3 capas de MCP en Code Mode (compilación JIT de `.d.ts`, Dynamic Proxies y cruce RPC hacia `tools/call`). |
| 04 | **Seguridad, Sandboxing y Gobernanza de Secretos** | [`04-security-sandboxing-egress-credential-governance.md`](references/04-security-sandboxing-egress-credential-governance.md) | La falacia del límite de sandboxing frente al límite de autorización (RBAC en host, no en sandbox), matriz comparativa de 4 tecnologías (V8 Isolates 1-3ms cold start, Wasm 1-4ms, MicroVMs Firecracker 120-250ms, Contenedores Seguros gVisor 150-350ms), hardening de V8 (supresión de `fs`/`net`/`os`, inhabilitación de `eval`/`new Function`/JIT reflexivo, `globalOutbound: null`), vectores de inyección indirecta (*Data-as-Code*, *Agent Hijackers*), red Egress Zero-Trust con Domain Allowlist y bloqueo RFC 1918 (anti-SSRF), y arquitectura Gateway / Sidecar con inyección opaca de credenciales desde Vault (cero secretos en `process.env`). |
| 05 | **Resiliencia, Errores y Determinismo Cognitivo** | [`05-resilience-error-handling-cognitive-limits.md`](references/05-resilience-error-handling-cognitive-limits.md) | Manejo de excepciones en tiempo de ejecución, telemetría estructurada de trazas e inspección de variables locales, inconsistencia de estado por fallos intermedios, transaccionalidad durable con Rollback Hooks (`revertAction()`) y Buffer de Intenciones (`stagingContext`), economía FinOps de reintentos (tokens de salida 3-4x costo de entrada, umbral crítico de fallo del 25%-30%), tipología de fallas algorítmicas del LLM (paginación infinita por cursores, concurrencia masiva sin limitador disparando HTTP 429 de WAFs, pérdida de precisión con `Number` IEEE 754), y Patrón Jerárquico Agéntico (`await ai.classify(chunk)` para cognición semántica). |
| 06 | **Human-in-the-Loop, AST y Operaciones Destructivas** | [`06-hitl-ast-inspection-destructive-operations.md`](references/06-hitl-ast-inspection-destructive-operations.md) | El dilema de HITL en programas monolíticos de código, inspección sintáctica Pre-Flight basada en AST (`oxc_parser` en Rust / `acorn`) sobre `CallExpression`/`MemberExpression` y veto de accesos dinámicos `obj[userString]()`, suspensión asíncrona de promesas en tiempo de ejecución (`requiresApproval: true`, `status: paused`, `runtime.approve()`, `runtime.reject()` con `PermissionDeniedError`), matriz comparativa de compensaciones en 7 ejes de arquitectura y los 6 requisitos mínimos obligatorios para habilitación en plataformas SaaS. |
| 07 | **Metodología de Migración y Mejores Prácticas** | [`07-migration-methodology-engineering-best-practices.md`](references/07-migration-methodology-engineering-best-practices.md) | Pipeline sistemático de migración en 4 fases (Fase 1: Partición funcional; Fase 2: Enriquecimiento de contratos con `output_schema`; Fase 3: Aprovisionamiento de sandboxes y proxies; Fase 4: Despliegue híbrido canary con `allowed_callers` y telemetría de *First-Try Success Rate*), principios de diseño funcional y concurrencia no bloqueante (`Promise.all` / `asyncio.gather`), límites de truncamiento en runtime, observabilidad FinOps desacoplada (tokens vs. microsegundos de CPU/RAM), taxonomía forense de fallos en 3 dominios (Sintácticos, Timeouts, Seguridad) y sesiones efímeras bajo OAuth 2.1. |
| 08 | **Búfer de Contradicciones Pendientes (Cola Limpia)** | [`08-contradictions-pending-resolution.md`](references/08-contradictions-pending-resolution.md) | Búfer de ingesta y arbitraje de discrepancias técnicas (Cola limpia: 0 pendientes tras la resolución canónica integral de CONTRA-CM-01 a 08 consolidada en sus SSOTs temáticos y ratificada en el informe de arbitraje). Protocolo de registro y plantilla para nuevas divergencias. |

---

## 2. Los 7 Pilares Fundamentales de Code Mode y Programmatic Tool Calling

Toda implementación, refactorización o diseño agéntico que utilice Code Mode o Programmatic Tool Calling en arquitecturas empresariales debe someterse a estos siete principios inmutables:

```
┌────────────────────────────────────────────────────────────────────────┐
│              LOS 7 PILARES CONSTITUCIONALES DE CODE MODE              │
├────────────────────────────────────────────────────────────────────────┤
│ 1. SEPARACIÓN DE RAZONAMIENTO Y CÓMPUTO: Deducción en el LLM,          │
│    transformación, aritmética y bucles en runtimes deterministas.     │
│ 2. DESCUBRIMIENTO PROGRESIVO MANDATORIO: Catálogo indexado fuera de    │
│    contexto; exposición estricta mediante primitivas search/execute.   │
│ 3. SANDBOXING SUB-5MS: Uso exclusivo de V8 Isolates o WebAssembly      │
│    para cargas interactivas; prohibidos contenedores pesados en UI.    │
│ 4. EGRESS ZERO-TRUST Y CERO SECRETOS: Proxy de salida con allowlist    │
│    inmutable; secretos inyectados por el Gateway, jamás en process.env.│
│ 5. DOBLE BARRERA HITL: Validación sintáctica AST pre-flight y         │
│    suspensión asíncrona de promesas (requiresApproval) en runtime.    │
│ 6. TRANSACCIONALIDAD DURABLE: Rollback Hooks (revertAction) y buffer   │
│    de intenciones (stagingContext) obligatorios ante mutaciones.       │
│ 7. GOBERNANZA FINOPS Y FALLBACK ATÓMICO: Monitoreo de First-Try        │
│    Success Rate; retroceso a atómico si la tasa de fallos supera 25%.  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Matriz de Decisiones Operativas (Routing de Paradigma)

Aplica este árbol de decisiones antes de implementar o diseñar una herramienta para agentes:

| Si la tarea presenta... | El Paradigma de Integración Obligatorio es... | Referencia Directa |
|:---|:---|:---|
| Flujo exploratorio de alta entropía, 1 o 2 pasos, respuestas ligeras (<500 tokens) o juicio semántico continuo | **Tool Calling Atómico Tradicional (JSON-RPC MCP)** | [`ref 06 §5.1`](references/06-hitl-ast-inspection-destructive-operations.md) |
| Catálogo extenso (>20 endpoints), necesidad de paginación o correlación de más de 3 servicios | **Code Mode con Descubrimiento Progresivo (`search` + `execute`)** | [`ref 01 §3`](references/01-architectural-foundations-discovery-protocols.md) |
| Retorno de grandes volúmenes de datos (>50 KB o tablas de >1.000 registros en bases de datos empresariales) | **Code Mode con Filtrado en Heap de Memoria (128-512 MB RAM)** | [`ref 02 §5`](references/02-execution-lifecycle-latency-mathematical-modeling.md) |
| Integración con servidores MCP existentes vía `stdio` o Streamable HTTP | **Compilación Tipada JIT a `.d.ts` + Dynamic Proxies en Sandbox** | [`ref 03 §4`](references/03-industry-ecosystems-runtimes-topologies.md) |
| Necesidad de invocar herramientas en paralelo no bloqueante | **Code Mode con `Promise.all` y Limitador de Concurrencia (Chunking)** | [`ref 05 §4.2`](references/05-resilience-error-handling-cognitive-limits.md) |
| Operación con mutación crítica, borrado masivo o impacto financiero | **Code Mode con Doble Barrera: AST Pre-Flight + `requiresApproval: true`** | [`ref 06 §2-3`](references/06-hitl-ast-inspection-destructive-operations.md) |
| Flujo mixto que requiere ingesta masiva seguida de análisis cualitativo o sentimental | **Patrón Jerárquico Agéntico (`await ai.classify(chunk)` en Sandbox)** | [`ref 05 §5`](references/05-resilience-error-handling-cognitive-limits.md) |
| Tasa de fallos sintácticos en ejecución recurrente superior al 25% – 30% | **Reversión Inmediata a Modo Atómico Tradicional (FinOps Safeguard)** | [`ref 05 §3`](references/05-resilience-error-handling-cognitive-limits.md) |
| Nueva discrepancia técnica, tensión de SDKs o divergencia | **Registrar en el Búfer de Contradicciones Pendientes (0 pendientes actuales)** | [`ref 08`](references/08-contradictions-pending-resolution.md) |

---

## 4. Pipeline de Implementación en 5 Fases

```
┌────────────────────────────────────────────────────────────────────────┐
│                        PIPELINE DE DESARROLLO CODE MODE                │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 1: CLASIFICACIÓN DE CAPACIDADES Y PARTICIÓN FUNCIONAL             │
│ • Auditar inventario: Lectura/Filtro a Code Mode, Destructivas a HITL. │
│ • Identificar si el catálogo supera 20 operaciones para usar search(). │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 2: CONTRATOS FUERTEMENTE TIPADOS (.d.ts) Y OUTPUT SCHEMAS         │
│ • Generar definiciones TypeScript con interfaces y namespaces limpios. │
│ • Declarar output_schema explícito indicando tipos y parseo requerido. │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 3: APROVISIONAMIENTO Y HARDENING DEL SANDBOX                      │
│ • Configurar V8 Isolate (Deno Core / Workers) con cold start <5 ms.    │
│ • Enforce globalOutbound: null; canalizar I/O a través de Proxies.     │
│ • Desplegar Egress Gateway con Domain Allowlist y bloqueo anti-SSRF.   │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 4: BLINDAJE DE SEGURIDAD, AST PARSER Y HITL                       │
│ • Integrar parser sintáctico AST (oxc_parser) previo a la compilación. │
│ • Implementar puntos de control requiresApproval y Rollback Hooks.     │
│ • Inyectar credenciales de forma opaca perimetral desde Vault.         │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 5: TELEMETRÍA DISTRIBUIDA, FINOPS Y QUALITY GATES                 │
│ • Instrumentar spans de OpenTelemetry GenAI (tokens vs microsegundos). │
│ • Validar límites de truncamiento (~6.000 tokens en la salida).        │
│ • Ejecutar pruebas de regresión y monitorear First-Try Success Rate.   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Checklist Maestro Pre-Deploy de Code Mode

Antes de desplegar cualquier flujo o conector agéntico basado en Code Mode en entornos de producción, validar el cumplimiento estricto de cada punto:

### 5.1 Aislamiento de Ejecución y Rendimiento
- [ ] ¿El entorno de ejecución garantiza un *cold start* inferior a 5 ms (V8 Isolates / WebAssembly)?
- [ ] ¿La cuota de memoria heap está limitada a un máximo de 128 MB a 256 MB por instancia?
- [ ] ¿Existe un límite de tiempo de CPU estricto (timeout de 1.000 ms a 5.000 ms) para evitar bucles infinitos?
- [ ] ¿Se ha configurado un límite de truncamiento automático de salida fijado en ~6.000 tokens?

### 5.2 Ciberseguridad y Perímetro
- [ ] ¿Se eliminaron todos los módulos nativos del OS (`fs`, `child_process`, `os`, `net`) y funciones peligrosas (`eval`, `new Function`)?
- [ ] ¿La conectividad de red nativa está bloqueada a nivel de motor (`globalOutbound: null`)?
- [ ] ¿Todo el tráfico HTTP saliente transita por un Egress Proxy que descarta direcciones privadas RFC 1918 (anti-SSRF) y valida una Domain Allowlist?
- [ ] ¿El sandbox está completamente desprovisto de secretos en memoria (`process.env`), delegando la autenticación al Gateway Sidecar?

### 5.3 Gobernanza de Negocio y Transaccionalidad
- [ ] ¿Se ejecuta un análisis sintáctico AST previo (`oxc_parser` / `acorn`) que bloquee accesos dinámicos computados `obj[prop]()` y métodos no autorizados?
- [ ] ¿Las operaciones mutativas o destructivas declaran `requiresApproval: true` y soportan suspensión asíncrona de promesas (`status: paused`)?
- [ ] ¿Los conectores de modificación definen funciones simétricas de compensación (`revertAction()`) vinculadas a `rollback({ executionId })`?
- [ ] ¿Las operaciones en bucles concurrentes utilizan limitadores de concurrencia para prevenir bloqueos por WAF (HTTP 429)?

### 5.4 FinOps y Observabilidad
- [ ] ¿Se instrumenta OpenTelemetry GenAI desagregando tokens de inferencia de microsegundos de CPU de sandbox?
- [ ] ¿La tasa de éxito en el primer intento (*First-Try Success Rate*) se mantiene documentada por encima del 75%?
- [ ] ¿Se ha previsto el mecanismo de repliegue (*fallback*) automático a Tool Calling atómico si la tasa de fallos supera el 25%?
