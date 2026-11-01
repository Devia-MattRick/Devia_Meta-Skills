---
name: mcp-tools-guide
version: 1.1.0-deprecated
description: >
  [DEPRECADA / ABSORBIDA POR AGENTIC-EXECUTION-CORE v3.2.0] Esta skill ha sido consolidada, absorbida
  e integrada formalmente dentro de `agentic-execution-core` (v3.2.0). Todas sus directivas de arquitectura
  stateless-first, enrutamiento Streamable HTTP L7, Solicitudes de Múltiples Viajes (MRTR) con confirmación
  criptográfica HMAC-SHA256, defensa contra la Tríada Letal e inyección indirecta (NFKD + Context Provenance),
  y observabilidad OTel GenAI 1.44.0 con Hash Chains inmutables ahora residen y operan directamente en
  `agentic-execution-core`. No utilizar como skill separada para evitar deriva arquitectónica.
tags:
  - mcp
  - model-context-protocol
  - deprecated
  - absorbed-by-agentic-execution-core
---

# 🌐 MCP Tools Guide — Arquitectura, Seguridad e Integración CRM en Sistemas Agénticos

> [!WARNING]
> **SKILL ABSORBIDA Y DEPRECADA FORMALMENTE (SSOT CONSOLIDADA EN AGENTIC-EXECUTION-CORE v3.2.0)**  
> Todo el cuerpo de conocimiento, especificaciones técnicas (MCP Core `2026-07-28` Stateless-First), defensas ante la Tríada Letal, protocolos criptográficos MRTR (SEP-2322) y Hash Chains han sido absorbidos e implementados directamente en [`agentic-execution-core`](../agentic-execution-core/SKILL.md). Remitirse a dicha skill como la única Fuente Canónica de Verdad (SSOT).

> **Especificación Base Canónica:** MCP Core `2026-07-28` (Stateless-First) gobernado por la *Agentic AI Foundation* de la Linux Foundation.

---

## 🧭 Índice Maestro de Referencias Técnicas

Esta skill organiza el conocimiento técnico en **10 dimensiones especializadas** ubicadas en el subdirectorio `references/`. Cada documento profundiza en su dominio sin redundancias:

| # | Dimensión / Área Técnica | Archivo de Referencia | Contenido Clave |
|:--|:---|:---|:---|
| 01 | **Arquitectura Stateless y Transporte** | [`01-mcp-stateless-architecture-transports.md`](references/01-mcp-stateless-architecture-transports.md) | Transición de sesiones persistentes a Stateless-First (SEP-2567/2575), cabeceras HTTP L7 (`Mcp-Method`, `Mcp-Name` SEP-2243), almacenamiento en caché (`ttlMs`, `cacheScope` SEP-2549), `subscriptions/listen`, tareas asíncronas (`io.modelcontextprotocol/tasks` SEP-2663) y deprecaciones estructurales (Roots, Sampling, Logging SEP-2577). |
| 02 | **Primitivas, Esquemas y Catálogo** | [`02-crm-primitives-schema-catalog-design.md`](references/02-crm-primitives-schema-catalog-design.md) | Delimitación semántica (Tools vs Resources vs Prompts vs Elicitation), preservación de ventana de contexto, límite duro de 128 tools en VS Code, consolidación atómica, JSON Schema 2020-12, nomenclatura `^[a-zA-Z0-9_.-]{1,128}$`, extensiones `x-mcp-header` y manejo dual de errores (Protocolo vs Negocio `isError: true`). |
| 03 | **Threat Modeling e Inyección Indirecta** | [`03-threat-modeling-prompt-injection-defense.md`](references/03-threat-modeling-prompt-injection-defense.md) | Análisis forense de la Tríada Letal, inyección indirecta vía web scraping de notas CRM / emails / tickets, tool poisoning, ataques rug pull y contaminación cruzada. Defensa en 4 barreras: higienización determinista Unicode NFKD, escáner léxico/ML en 2 etapas (~10ms CPU), aislamiento de doble modelo en cuarentena y context provenance. |
| 04 | **Human-in-the-Loop y Criptografía MRTR** | [`04-human-in-the-loop-mrtr-cryptographic-state.md`](references/04-human-in-the-loop-mrtr-cryptographic-state.md) | Patrón de Solicitudes de Múltiples Viajes (MRTR - SEP-2322), prohibición de peticiones inversas SSE (SEP-2260), estructura `InputRequiredResult`, token `requestState` firmado con HMAC-SHA256 vinculando `uid`, `tool`, `ahash` y `exp`, e invariante de uso único (*Single-Use*) en Redis/DB contra ataques de repetición. |
| 05 | **Identidad OAuth 2.1, EMA y Aislamiento** | [`05-identity-oauth21-ema-execution-isolation.md`](references/05-identity-oauth21-ema-execution-isolation.md) | Mitigación del Confused Deputy, prohibición terminante de *Token Passthrough*, Servidor de Recursos OAuth 2.1 independiente con PRM (RFC 9728), validación de emisor `iss` (RFC 9207), deprecación de DCR en favor de CIMD, Enterprise-Managed Authorization (EMA - SEP-990) y aislamiento OS (read-only containers, no root, egress filtering). |
| 06 | **Integración CRM, Webhooks y Resiliencia** | [`06-crm-integration-resilience-webhooks-patterns.md`](references/06-crm-integration-resilience-webhooks-patterns.md) | Conexión con Salesforce, HubSpot, Dynamics 365 y plataformas CRM core relacionales, webhooks seguros firmados con HMAC-SHA256, timestamps anti-replay, prevención de SSRF, idempotencia con `Idempotency-Key` UUID v4, bloqueo optimista (`ETags`), retroceso exponencial con jitter y patrón Disyuntor (*Circuit Breaker*). |
| 07 | **Observabilidad OpenTelemetry y Forense** | [`07-opentelemetry-observability-forensics-audit.md`](references/07-opentelemetry-observability-forensics-audit.md) | Propagación W3C Trace Context (`traceparent` en `_meta` SEP-414), convenciones semánticas GenAI (1.44.0): `invoke_agent`, `chat` con `gen_ai.provider.name`, `execute_tool`, Span Links de procedencia de datos, redacción estricta de PII opt-in y registros forenses inmutables append-only encadenados criptográficamente (Hash Chains). |
| 08 | **Respuesta a Incidentes y Métricas** | [`08-incident-response-forensic-playbook-metrics.md`](references/08-incident-response-forensic-playbook-metrics.md) | Plan de respuesta a incidentes (CSIRT), playbook de 6 fases, preservación de evidencia y cadena de custodia con hashes SHA-256 en almacenamiento WORM, KPIs de latencia/disponibilidad y matriz comparativa de riesgos vs mitigaciones por componente. |
| 09 | **DevSecOps e Implementación FastMCP** | [`09-devsecops-testing-reference-implementation.md`](references/09-devsecops-testing-reference-implementation.md) | Pipeline CI/CD con SAST (Bandit/TruffleHog), DAST, Fuzzing JSON-RPC, pruebas de carga (k6/Gatling), MCP Inspector de Anthropic y código completo de producción en Python con FastMCP, Pydantic, normalización Unicode, envoltura de procedencia y MRTR. |
| 10 | **Registro de Contradicciones Pendientes** | [`10-contradictions-pending-resolution.md`](references/10-contradictions-pending-resolution.md) | Registro forense y backlog activo de contradicciones técnicas pendientes de resolución (Backlog actual: 0 pendientes tras la resolución canónica integral de CONTRA-MCP-01 a 09). |

---

## 2. Los 7 Pilares Constitucionales de MCP en Arquitecturas Agénticas

Toda implementación, refactorización o auditoría de servidores MCP en sistemas agénticos empresariales debe someterse a estos siete principios innegociables:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   LOS 7 PILARES CONSTITUCIONALES MCP                   │
├────────────────────────────────────────────────────────────────────────┤
│ 1. NÚCLEO STATELESS-FIRST: Cero estado de sesión en transporte HTTP.   │
│ 2. CONFIRMACIÓN MRTR OBLIGATORIA: Mutaciones críticas exigen HITL.     │
│ 3. ZERO TOKEN PASSTHROUGH: Servidor de Recursos OAuth 2.1 propio.      │
│ 4. ESCEPTICISMO ANTE LA TRÍADA LETAL: Todo dato CRM es hostil.         │
│ 5. DISEÑO ATÓMICO DE CATÁLOGO: Hard cap <128 tools, ahorro de tokens.  │
│ 6. OBSERVABILIDAD ESTANDARIZADA: W3C traceparent y OTel GenAI 1.44.0.  │
│ 7. REGISTRO FORENSE INMUTABLE: Hash chains SHA-256 de solo adición.    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Matriz de Decisiones Operativas (Routing de Arquitectura)

| Si te encuentras con... | La Decisión Arquitectónica Mandatoria es... | Referencia Directa |
|:---|:---|:---|
| Una operación de larga duración (>2s) | Emitir un *handle* de tarea asíncrona compatible con `io.modelcontextprotocol/tasks` (`tasks/get`) respaldado en base de datos. | [`ref 01 §7`](references/01-mcp-stateless-architecture-transports.md) |
| Una herramienta con >20 variantes REST | Consolidar en una herramienta atómica orientada a negocio (ej. `crm_lookup_contact`) con paginación por cursor. | [`ref 02 §2`](references/02-crm-primitives-schema-catalog-design.md) |
| Datos enriquecidos desde la web o notas | Aplicar normalización Unicode NFKD, eliminar HTML oculto (`display:none`) y envolver en `<untrusted_crm_data>`. | [`ref 03 §5`](references/03-threat-modeling-prompt-injection-defense.md) |
| Una mutación comercial o borrado crítico | Pausar y devolver `InputRequiredResult` (MRTR) con token `requestState` firmado con HMAC y consumo único en Redis. | [`ref 04 §2`](references/04-human-in-the-loop-mrtr-cryptographic-state.md) |
| Necesidad de autenticar contra el CRM | Prohibir *Token Passthrough*; validar audiencia del token entrante y usar Enterprise-Managed Authorization (EMA) o Token Exchange. | [`ref 05 §2`](references/05-identity-oauth21-ema-execution-isolation.md) |
| Recepción de eventos desde el CRM | Validar firmas HMAC-SHA256 con marcas de tiempo en tiempo constante y aplicar `Idempotency-Key` en mutaciones salientes. | [`ref 06 §3`](references/06-crm-integration-resilience-webhooks-patterns.md) |
| Instrumentación de telemetría | Propagar `traceparent` en `_meta`, usar `gen_ai.provider.name` (nunca `gen_ai.system`) y mantener captura de payloads como opt-in. | [`ref 07 §3`](references/07-opentelemetry-observability-forensics-audit.md) |
| Una nueva discrepancia técnica o divergencia | Registrar en el backlog de contradicciones pendientes para su análisis forense normativo o consultar el reporte canónico en `documentation/`. | [`ref 10`](references/10-contradictions-pending-resolution.md) |

---

## 4. Pipeline de Implementación en 5 Fases

```
┌────────────────────────────────────────────────────────────────────────┐
│                        PIPELINE DE DESARROLLO MCP                      │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 1: MODELADO DE PRIMITIVAS Y CATÁLOGO                              │
│ • Delimitar Tools (mutación), Resources (lectura), Prompts (plantillas)│
│ • Consolidar herramientas para mantenerse holgadamente bajo 128 tools  │
│ • Validar nombres contra ^[a-zA-Z0-9_.-]{1,128}$                       │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 2: BLINDAJE DE ENTRADA Y ESQUEMAS CERRADOS                        │
│ • JSON Schema 2020-12 con additionalProperties: false en inputs        │
│ • Extensiones x-mcp-header restringidas a integer, string y boolean    │
│ • Manejo dual: Protocol Error vs CallToolResult(isError: true)         │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 3: HIGIENIZACIÓN Y DEFENSA ANTE INYECCIONES                       │
│ • Normalización Unicode NFKD en campos enriquecidos de texto libre     │
│ • Eliminación de etiquetas HTML invisibles (display:none / opacity:0)  │
│ • Envoltura obligatoria Context Provenance (<untrusted_crm_data>)      │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 4: CONFIRMACIÓN HUMANA (MRTR) Y GESTIÓN DE IDENTIDAD              │
│ • InputRequiredResult para mutaciones financieras o destructivas       │
│ • requestState firmado con HMAC-SHA256 + Single-Use en Redis/DB        │
│ • Servidor de Recursos OAuth 2.1 (PRM RFC 9728, iss RFC 9207, no pass) │
├────────────────────────────────────────────────────────────────────────┤
│ FASE 5: OBSERVABILIDAD, PRUEBAS Y AUDITORÍA INMUTABLE                  │
│ • W3C traceparent propagado en bloque _meta de cada petición           │
│ • Atributos OpenTelemetry GenAI 1.44.0 (gen_ai.provider.name)          │
│ • Validación estricta con MCP Inspector, k6 y Bandit en CI/CD          │
│ • Persistencia de hash chains SHA-256 en registro forense append-only  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Checklist Maestro de Auditoría Forense Pre-Deploy

Antes de autorizar el pase a producción de cualquier servidor o herramienta MCP:

- [ ] **Stateless Compliance:** ¿El servidor opera 100% sin estado de sesión en HTTP, utilizando `_meta` y *handles* explícitos?
- [ ] **L7 Header Matching:** ¿El balanceador o Gateway valida que `Mcp-Method` y `Mcp-Name` coincidan exactamente con el cuerpo JSON-RPC?
- [ ] **Catálogo Optimizado:** ¿El número total de herramientas expuestas es estrictamente inferior a 128 y los esquemas son cerrados (`additionalProperties: false`)?
- [ ] **Higienización de Texto:** ¿Todo dato enriquecido de CRM es filtrado para remover HTML oculto y normalizado con Unicode NFKD?
- [ ] **Context Provenance:** ¿Las salidas de herramientas no confiables están envueltas en etiquetas delimitadoras estructurales firmadas?
- [ ] **MRTR & Single-Use:** ¿Toda mutación sensible retorna `InputRequiredResult` con un `requestState` firmado cuya consumición es atómica y de uso único?
- [ ] **Zero Token Passthrough:** ¿Se valida que el servidor MCP no reenvíe tokens crudos de usuario hacia el CRM aguas abajo?
- [ ] **OAuth 2.1 Hardening:** ¿El endpoint PRM (`/.well-known/oauth-protected-resource`) valida audiencia (`aud`), emisor (`iss` RFC 9207) y emplea CIMD?
- [ ] **Aislamiento OS:** ¿El contenedor corre sin root, con filesystem de solo lectura y `shell=False` en cualquier invocación de subproceso?
- [ ] **Webhooks e Idempotencia:** ¿Los webhooks validan firmas HMAC-SHA256 con marcas de tiempo y las escrituras usan `Idempotency-Key` UUID v4?
- [ ] **Telemetría OTel:** ¿Se utiliza `gen_ai.provider.name`, se propaga `traceparent` y la captura de payloads crudos se mantiene apagada por defecto?
- [ ] **Registro Inmutable:** ¿Cada decisión y mutación se almacena en una cadena de hashes criptográfica (Hash Chain SHA-256) append-only?
