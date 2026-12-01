# Dimensión 10: Registro de Contradicciones Técnicas Pendientes de Resolución (Búfer de Ingesta)

> **Estado del Backlog:** **1 CONTRADICCIÓN ACTIVA REGISTRADA (`CONTRA-AEC-15`) PARA REVISIÓN.**  
> **Área:** Búfer de Detección, Aislamiento y Arbitraje de Divergencias entre `mcp-agentic-execution-core` (v3.6.0 + scripts vivos), especificaciones oficiales MCP (`2026-07-28`, SEPs, SDKs v2), runtimes Code Mode (`@cloudflare/codemode`, PydanticAI/Monty/Temporal) y Anthropic Messages API.  
> **Skill Portadora:** `mcp-agentic-execution-core`  
> **Gobernanza:** Las **14 contradicciones históricas (`CONTRA-AEC-01` a `CONTRA-AEC-14`)** fueron íntegramente consolidadas en `01`–`11` y los scripts vivos, purgándose de la cola activa. Al integrar `CodeMode_Practices_Guide.md` (nov 2026), se detectó y registró `CONTRA-AEC-15` para arbitraje.

---

## 1. Estado Actual de la Cola de Contradicciones

### `CONTRA-AEC-15` — Desfase SDK v1 vs. `2026-07-28` y fallo de `outputSchema` en `@cloudflare/codemode` v0.5.3–v0.5.6
- **Fuente A (SSOT Interno):** [`03-progressive-discovery-bm25-dts.md`](03-progressive-discovery-bm25-dts.md) §3.2 y [`01-unified-architecture-planes.md`](01-unified-architecture-planes.md) §5 establecen como mandato que toda herramienta consumida por Code Mode publique `outputSchema` + `structuredContent` bajo `MCP 2026-07-28` Stateless-First.
- **Fuente B (Evidencia Empírica Migrada — `CodeMode_Practices_Guide.md` §3.3 y §5.2, pruebas `desarrollomcp.com` del 26-nov-2026):**
  1. Los wrappers `codeMcpServer()` y `openApiMcpServer()` de `@cloudflare/codemode` v0.5.6 aún construyen servidores sobre **MCP SDK v1** (`@modelcontextprotocol/sdk` + `createLegacyMcpHandler`), negociando la versión `2025-11-25` y rechazando con **HTTP 400 (`Unsupported protocol version: 2026-07-28`)** las peticiones que exigen `2026-07-28` (mientras `cloudflare/mcp` ya migró a `@modelcontextprotocol/server` v2).
  2. Declarar `outputSchema` en una herramienta envuelta con `codeMcpServer()` en v0.5.3 y v0.5.6 produjo en pruebas locales un error **HTTP 500 (`EvalError: Code generation from strings disallowed for this context`)**.
- **Impacto y Acción Requerida:** Documentado preventivamente como salvedad operativa en [`03`](03-progressive-discovery-bm25-dts.md) y [`12`](12-codemode-implementations-and-ecosystem.md). Pendiente de arbitraje/verificación cuando `@cloudflare/codemode` lance soporte nativo para `@modelcontextprotocol/server` v2 y corrija la evaluación de `outputSchema` en `workerd`.

---

## 2. Protocolo de Ingesta y Arbitraje para Futuras Contradicciones

Toda nueva discrepancia detectada entre especificaciones oficiales (Anthropic, Cloudflare, OpenAI, Linux Foundation MCP `2026-07-28`+), SDKs o código vivo debe seguir este flujo:
1. **Detección y Registro:** Asignar ID secuencial (`CONTRA-AEC-15`, etc.) con citas literales y rutas exactas (`archivo:línea`).
2. **Aislamiento Preventivo:** No aplicar parches de síntoma ni ocultar la discrepancia.
3. **Análisis Forense:** Contrastar evidencia empírica en scripts (`verify_engine.py`), RFCs/SEPs y benchmarks reproducibles.
4. **Resolución y Consolidación en SSOT:** Actualizar las referencias `01`–`11` y los scripts afectados tras validación normativa.
5. **Sanitización del Búfer:** Purgar la entrada resuelta de este documento manteniendo la cola limpia.
