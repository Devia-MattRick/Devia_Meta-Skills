# Dimensión 03: Primitivas MCP, Gobernanza de Esquemas, Descubrimiento Progresivo y Dual Error Handling

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Definir la delimitación semántica de las primitivas MCP y *Resource Links*, la mitigación del límite duro de 128 tools y consolidación atómica, la cascada de descubrimiento progresivo en 3 niveles (BM25 + `.d.ts` + borradores SEP-1821/1881/1888), la normativa estricta **JSON Schema 2020-12** (`x-mcp-header`, **`outputSchema` / `structuredContent`**, stubs `ty`/AST), la estabilidad de *prompt caching* / control de *schema drift*, y la **arquitectura dual de manejo de errores** sin fugas de información.

---

## 0. Delimitación Semántica de Primitivas MCP y Patrón *Resource Links*

Modelar toda interacción empresarial como una `Tool` desperdicia presupuesto de tokens y debilita los controles de acceso. La especificación MCP delimita cuatro primitivas ortogonales:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        PRIMITIVAS MCP CANÓNICAS                        │
├─────────────────┬──────────────────┬───────────────────────────────────┤
│ Primitiva       │ Controlada por   │ Naturaleza y Efecto               │
├─────────────────┼──────────────────┼───────────────────────────────────┤
│ Tools           │ El Modelo (LLM)  │ Invocación activa, muta o consulta│
│ Resources       │ La Aplicación    │ Lectura pasiva vía URI, cacheable │
│ Prompts         │ El Usuario       │ Plantillas parametrizadas (/cmd)  │
│ Elicitation     │ El Servidor/User │ Confirmación humana en vuelo      │
└─────────────────┴──────────────────┴───────────────────────────────────┘
```

| Primitiva MCP | Entidad Controladora | Naturaleza Operativa | Caso de Uso Canónico en Sistemas Empresariales |
| :--- | :--- | :--- | :--- |
| **Tools** (`tools/list`, `tools/call`) | El Modelo (LLM) | Ejecución activa con validación JSON Schema; lee, calcula o muta estado. | `crm_search_leads`, `crm_create_deal`, `crm_update_contact`. |
| **Resources** (`resources/list`, `resources/read`) | La Aplicación Cliente | Contexto de solo lectura por URI predecible; carga perezosa sin efectos secundarios. | `crm://accounts/{id}/summary`, `crm://playbooks/discount_policy`. |
| **Prompts** (`prompts/list`, `prompts/get`) | El Usuario Final | Plantillas estructuradas y versionadas invocadas con comandos (`/`). | `/preparar_reunion_comercial {account_id}`, `/auditar_pipeline {quarter}`. |
| **Elicitation** (`elicitation/create` vía MRTR) | Usuario Final (a petición del Servidor) | Solicitud estructurada en medio de una petición (`InputRequiredResult`). | Aprobación gerencial ante descuento >15% o borrado masivo. |

### Patrón de *Resource Links* y Recursos Incrustados
Cuando una herramienta produce cargas masivas (p. ej. historial de facturas o logs de 5 años):
- **PROHIBIDO:** Volcar megabytes de texto crudo dentro de `content` de `CallToolResult`, saturando la ventana de contexto.
- **PATRÓN CANÓNICO:** Retornar un resumen estructurado acompañado de un *Resource Link* o *Embedded Resource* (`resource://crm/accounts/{id}/contracts_archive`) —o un handle CCR— para consulta granular bajo demanda.

---

## 1. Límite Duro de 128 Tools, Consolidación Atómica y Cascada en 3 Niveles

Convertir automáticamente especificaciones OpenAPI completas (300–600 endpoints) en herramientas MCP individuales dispara el **doble impuesto de contexto** (descrito en [`01`](01-unified-architecture-planes.md) y [`02`](02-tokenomics-and-bpe-optimization.md)) y provoca bloqueos duros de cliente:
- **Hard Cap de 128 Tools (VS Code):** Visual Studio Code impone un límite estricto de **128 herramientas por solicitud** sumando todos los servidores MCP activos simultáneamente (`core_gateway.py` emite advertencia explícita al superarlo).
- **Consolidación Atómica Orientada a Negocio:** En lugar de fragmentar operaciones CRUD en herramientas microscópicas (`crm_get_contact_by_id`, `..._by_email`, `..._by_phone`, `..._custom_fields`, `..._owner`), consolidar en una sola herramienta atómica:
  ```text
  crm_lookup_contact(filter: { id?: string, email?: string, phone?: string }, fields?: string[], include_custom?: boolean)
  ```
- **Paginación por Cursores y Filtrado por Scopes OAuth:** Implementar `cursor` / `nextCursor` opacos en `tools/list` y filtrar dinámicamente el catálogo inspeccionando los scopes del token OAuth 2.1 entrante para ocultar herramientas administrativas a usuarios sin privilegios.

Frente al dilema entre saturar la ventana de inferencia o dejar al modelo a ciegas, la especificación oficial de clientes MCP (`2026-07-28`) recomienda activar el descubrimiento progresivo cuando las definiciones superan entre el **1% y el 5% de la ventana de contexto** (o **~10.000 tokens y 10+ herramientas** según Anthropic):

```
┌────────────────────────────────────────────────────────────────────────┐
│               CASCADA DE DESCUBRIMIENTO PROGRESIVO DE 3 NIVELES        │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 0: ÍNDICE GLOBAL COMPACT EN PROMPT (~580 tokens para 255 tools)  │
│ • Expone solo calificador servidor:nombre_herramienta.                 │
│ • Huella estática de ~2.2 tokens por herramienta.                      │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 1: BÚSQUEDA LÉXICA BM25 OFFLINE (<4 ms / Cero Tokens de LLM)     │
│ • Invocación a primitiva core:search(query="...").                     │
│ • doc_router.py puntúa con BM25 sin red, sin embeddings y sin coste.   │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 2: ENTREGA DE INTERFAZ TIPADA TYPESCRIPT (.d.ts) + outputSchema  │
│ • Retorna firmas asíncronas fuertemente tipadas con return-shape:      │
│   declare namespace database {                                         │
│     function query(params: { sql: string }): Promise<Row[]>;           │
│   }                                                                    │
│ • Ahorro del 35% al 55% de tokens respecto a JSON Schema OpenAPI.      │
└────────────────────────────────────────────────────────────────────────┘
```

### 1.1 Ortogonalidad de *Tool Search* y Borradores SEP (1821 / 1881 / 1888)
*Tool Search* y *Code Mode* son **capas ortogonales, no mutuamente excluyentes**:
- **Evidencia Anthropic (nov 2025):** Diferir la carga de esquemas (`defer_loading: true`) mediante un *Tool Search Tool* (regex, BM25 o embeddings) redujo los tokens iniciales en **85%** (~77.000 → ~8.700 tokens) y elevó la precisión de selección de **49% → 74%** en Claude Opus 4 y de **79,5% → 88,1%** en Opus 4.5, sin operar ningún sandbox. Si el único cuello de botella es un catálogo extenso con llamadas de un paso y respuestas cortas, Tool Search resuelve el problema sin el riesgo ni la carga operativa de un sandbox.
- **Propuestas de Estandarización MCP (borradores SEP):**
  - **SEP-1821 (*Dynamic Tool Discovery*):** Parámetro `query` nativo sobre `tools/list`.
  - **SEP-1881 (*Scope-Filtered Tool Discovery*):** Impide filtrar metadatos de herramientas fuera del scope OAuth del usuario incluso mediante búsquedas.
  - **SEP-1888 (*Typed Library Discovery*):** Propone `<library>.searchTools` con modos `operations` y `types`, control de profundidad `depth` de `1` a `3` para tipos anidados y filtrado por `riskLevel`.
- **Niveles de Detalle Ajustables en Producción:** Implementaciones como **FastMCP v3.1.0** exponen tres niveles de detalle: `"brief"` (solo nombre y una línea), `"detailed"` (Markdown compacto con tipos, hasta 8 valores literales, obligatoriedad y un nivel de propiedades internas resolviendo `$ref`) y `"full"` (JSON Schema completo).

---

## 2. Comparativa Volumétrica: OpenAPI JSON Schema vs. TypeScript `.d.ts`

Al proyectar una superficie empresarial de 2.500 endpoints de API (ej. infraestructura Cloudflare o catálogos ERP masivos), las divergencias volumétricas demuestran la inviabilidad de los esquemas declarativos completos en el prompt:

| Métrica | JSON Schema Indentado | JSON Schema Minificado | TypeScript `.d.ts` | Ventaja Neta de `.d.ts` |
| :--- | :---: | :---: | :---: | :---: |
| **Bytes promedio / endpoint** | ~1.525 B | ~1.093 B | **~460 – 695 B** | -36.4% a -57.9% en bytes |
| **Tokens BPE / endpoint** | ~450 – 480 tok | ~390 – 425 tok | **~190 – 290 tok** | **-31.7% a -55.2% en tokens** |
| **Catálogo de 2.500 endpoints**| ~1.170.000 tokens | ~1.010.000 tokens | **~475.000 tokens** | Ahorro masivo de >500.000 tokens |

Al combinar `.d.ts` con `search()`, el modelo nunca carga los 475.000 tokens simultáneamente: **mantiene una huella estática fijada en ~1.000 tokens constantes**.

---

## 3. Normativa Estricta de Esquemas (`JSON Schema 2020-12`), `outputSchema` y Stubs Seguros

La fiabilidad tanto de llamadas directas como del código sintetizado por el LLM depende de contratos estrictamente cerrados:

### 3.1 Nomenclatura de Herramientas y Blindaje de `inputSchema`
1. **Reglas de Nomenclatura:** Todo identificador (`name`) debe ser *case-sensitive*, de **1 a 128 caracteres** ASCII (`A-Z`, `a-z`, `0-9`, `_`, `-`, `.`), prohibiendo espacios, Unicode, comas o barras:
   - **Expresión Regular Canónica:** `^[a-zA-Z0-9_.-]{1,128}$` (validada en `core_gateway.py`).
2. **Estándar JSON Schema 2020-12:** Por defecto rige **JSON Schema 2020-12** (`draft-07` solo si se declara `$schema`). El `inputSchema` debe ser un objeto válido y **NUNCA `null`**.
   - **Herramientas sin Parámetros:** Deben declarar obligatoriamente `{ "type": "object", "additionalProperties": false }`; un objeto abierto permite al LLM alucinar parámetros inexistentes que pasarían validación.
3. **Reglas Normativas para la Extensión `x-mcp-header`:** Cuando un parámetro del `inputSchema` se proyecta a una cabecera HTTP aguas abajo (`core_gateway.validate_x_mcp_headers()` / `sanitize_header_value()`):
   - **Inyección CRLF:** El valor procesado no debe contener `\r`, `\n` ni `\x00`.
   - **Unicidad:** Cada declaración `x-mcp-header` debe ser única (*case-insensitive*) dentro del esquema.
   - **Tipo Primitivo Estricto:** Solo se permite `integer`, `string` o `boolean`. **Queda estrictamente prohibido `number` (punto flotante)** para evitar ambigüedades de serialización en cabeceras.

### 3.2 `outputSchema`, `structuredContent`, `ToolAnnotations` y Stubs Seguros
1. **Mandato de `outputSchema` y `structuredContent` (MCP `2026-07-28`):**
   - Toda herramienta consumida por Code Mode debe declarar su `outputSchema` (JSON Schema 2020-12) junto con **entre 1 y 5 ejemplos realistas de entrada/salida** (*Client Best Practices* `2026-07-28` y Anthropic) y retornar datos validados en `structuredContent`, preservando una serialización en `TextContent` por retrocompatibilidad.
   - Priorizar el **diseño semántico de superficie**: exponer herramientas de alto nivel orientadas a flujos de trabajo reales (reservando volcados OpenAPI completos como respaldo de descubrimiento progresivo) con identificadores claros y discriminables (evitando variantes ambiguas como `do_thing_v2`), dado que los buscadores léxicos operan sobre el nombre y las primeras oraciones de la descripción.
   - Omitir el `return-shape` en los stubs colapsa el éxito en **-22,7 pts (Gemma)** y **-39,5 pts (Nemotron)** (`arXiv:2611.19123`) porque el modelo alucina propiedades o falla al desempaquetar `.content`. Por ello, `CoreGateway` (`scripts/core_gateway.py`) **preserva obligatoriamente la forma estructural de `outputSchema`** tanto en exposiciones `slim` como en `compact` (proyectando únicamente claves y tipos de retorno vía `_slim_schema()`) y sintetiza el tipo de retorno exacto en `.d.ts` mediante `generate_dts()`.
   - Cuando el servidor upstream omite `outputSchema`, el SDK de Cloudflare y `core_gateway.generate_dts()` tipan el retorno como `Promise<unknown>` (emitiendo `CodeModeReturnSchemaWarning` en PydanticAI) en lugar de `any`. Para servidores heredados sin `outputSchema`, las guías oficiales recomiendan inyectar un helper interceptado por stub (`extract(value, ExpectedType)`) respaldado por un modelo ligero y rápido cuya salida se valide determinísticamente contra el tipo esperado antes de entrar al flujo del script. *(Nota: ver `CONTRA-AEC-15` en [`10`](10-contradictions-pending-resolution.md) sobre `EvalError` HTTP 500 en `codeMcpServer()` v0.5.3/v0.5.6 al declarar `outputSchema`.)*
2. **Anotaciones de Comportamiento (`ToolAnnotations`):** Metadatos como `readOnlyHint`, `destructiveHint`, `idempotentHint` y `openWorldHint` (con valores por defecto pesimistas) sirven únicamente como pista descriptiva:
   > **Principio de Desconfianza:** Las `ToolAnnotations` son pistas no autenticadas que un servidor comprometido puede falsificar; los clientes y gateways jamás deben usarlas como barrera de seguridad o autorización.
3. **Sanitización de Identificadores y Colisiones con Builtins:**
   - El traductor a TS o Python debe normalizar identificadores inválidos (`list-pull.requests` → `list_pull_requests`, `3d-render` → `_3d_render`, palabras reservadas como `delete` → `delete_`, como hacen `@cloudflare/codemode`, UTCP y StackOne), fallando explícitamente ante colisiones.
   - Bloquear colisiones con palabras reservadas o funciones *builtin* del lenguaje (`list`, `open`, `print`), ante las cuales PydanticAI lanza `UserError` para impedir que el script invoque el *builtin* en lugar de la herramienta.
   - Serializar explícitamente tipos sin representación JSON directa (`Decimal`, `UUID`, `datetime`) mediante convenciones canónicas (ISO 8601 y cadenas) y documentar que las claves de diccionario llegan stringificadas.
4. **Compuertas Estáticas Pre-Ejecución en Milisegundos:**
   - **Pydantic Monty:** Incorpora el verificador de tipos **`ty`** en el propio binario, validando el script en **4,8 ms** antes de compilar.
   - **`mcp-codegen` (`Edison-Watch/mcp-code-mode`):** Aplica una compuerta AST (`validate_before_execution=True`) sobre Deno que rechaza `eval()`, `new Function()`, `import()` dinámico, `Reflect.construct`, alteraciones de prototipos y carga de WebAssembly.

---

## 4. Estabilidad de *Prompt Caching* y Control de *Schema Drift*

1. **Preservación de la Caché de Prefijos del LLM:** Reordenar o mutar el array `tools` a mitad de conversación invalida la caché de prefijos del proveedor. Las arquitecturas robustas fijan una superficie constante de meta-herramientas (`search`, `get_schema`/`describe`, `execute`) y entregan los esquemas descubiertos dentro del flujo de ejecución (`codemode.search`/`describe`) o mediante mensajes de conversación (como `toolDiscovery: 'conversation'` en el AI SDK de Vercel, o anexando **después** del punto de corte de caché con `dynamic_catalog=True` y `on_change='append'` en PydanticAI).
2. **Mitigación de *Schema Drift*:**
   - Suscribirse a `notifications/tools/list_changed` (o `resources/updated`) e invalidar la caché de inmediato al recibir la notificación —aunque el `ttlMs` (SEP-2549) no haya expirado—.
   - Respetar estrictamente el enum normativo de `cacheScope` (**`"public" | "private"`**, descartando el valor inválido `"user"`), aplicando por defecto *fail-closed* **`cacheScope: "private"` y `ttlMs: 0`** cuando no se declare política explícita, manteniendo el mismo `cacheScope` en todas las páginas `nextCursor` y aislando por contexto de autorización (`cachePartition` en almacenes compartidos como Redis).
   - Ejecutar **diffs estructurales en CI/CD** que fallen cualquier *pull request* ante divergencias de esquema no versionadas.

---

## 5. Dinámica en Producción: Single-Turn vs. Two-Turn

La experiencia empírica demuestra que no todas las solicitudes requieren ronda previa de búsqueda:

- **Resolución en Un Solo Viaje (*Single-Turn*: 65% – 70% del Tráfico):** El modelo sintetiza directamente la llamada a `core:execute` sin invocar `search()`, cuando las herramientas pertenecen a namespaces comunes (`github.*`, `database.*`, `file.*`) o ya fueron observadas en turnos previos de la sesión.
- **Resolución en Dos Viajes (*Two-Turn*: 30% – 35% del Tráfico):** Turno 1 invoca `core:search({ query: "..." })` y BM25 entrega en ~3 ms las signaturas `.d.ts` con JSDoc y `outputSchema`; Turno 2 sintetiza el script orquestador en `core:execute` sin alucinaciones de parámetros ni propiedades de retorno.

---

## 6. Arquitectura Dual de Manejo de Errores y Anti-Information Leakage

El protocolo MCP traza una frontera estricta entre fallos estructurales de protocolo y fallos operativos de negocio:

```
                  ┌──────────────────────────────┐
                  │    Petición MCP Recibida     │
                  └──────────────┬───────────────┘
                                 │
                  ¿Fallo estructural o de red?
                                 │
                  ├── SÍ ──────────────────────────────── NO ──┐
                  │                                            │
                  ▼                                            ▼
   ┌─────────────────────────────┐              ┌─────────────────────────────┐
   │     ERROR DE PROTOCOLO      │              │     ERROR DE HERRAMIENTA    │
   │       JSON-RPC 2.0          │              │        CallToolResult       │
   ├─────────────────────────────┤              ├─────────────────────────────┤
   │ code: -32602 (Invalid Params)│             │ isError: true               │
   │ code: -32601 (Method NotFound│             │ content: [{                 │
   │ Discrepancia Mcp-Name/Body   │             │   type: "text",             │
   │ Aborta la invocación RPC    │             │   text: "Mensaje limpio..." │
   └─────────────────────────────┘              │ }]                          │
                                                │ El LLM puede autorrecuperar │
                                                └─────────────────────────────┘
```

1. **Errores de Protocolo (JSON-RPC Standard Errors):** Reservados para fallos de transporte/serialización: herramienta inexistente (`-32602`), método desconocido (`-32601`), JSON inválido (`-32700`) o discrepancia `Mcp-Name`/cuerpo. Interrumpe el ciclo RPC.
2. **Errores de Ejecución de Negocio (`CallToolResult` con `isError: true`):** Cuando la llamada es válida pero falla por lógica aguas abajo (HTTP 429, registro bloqueado, validación de formato, conflicto de concurrencia), el servidor responde un `result` JSON-RPC exitoso con `isError: true` y un mensaje accionable para que el LLM pueda autocorregirse:
   ```json
   {
     "jsonrpc": "2.0",
     "id": "req-102",
     "result": {
       "isError": true,
       "content": [{
         "type": "text",
         "text": "Error operativo en CRM: La oportunidad '0068d000' requiere aprobación de gerencia para modificar la etapa."
       }]
     }
   }
   ```
3. **Principio Forense Anti-Information Leakage:** Queda **terminantemente prohibido** exponer trazas de pila (*stack traces*), excepciones crudas de BD (`SQLERRM`, `SOQL`/`OData`), nombres de tablas internas o tokens al cliente MCP. Toda excepción no controlada se captura globalmente, emite al cliente un mensaje genérico con `incident_id` / `trace_id` y persiste el detalle completo únicamente en los logs internos de auditoría (`ERROR`). *(Ver helpers `core_gateway.format_business_error()` y `core_gateway.format_protocol_error()`).*
