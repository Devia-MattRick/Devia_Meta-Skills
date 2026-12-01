# Dimensión 01: Arquitectura Unificada — Separación Estricta de Planos, Topologías y Espectro de Ejecución

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.5.0).  
> **Propósito:** Formalizar la base estructural del patrón **Code Mode** sobre MCP, la separación entre el **Plano de Control** (Python estándar con cero dependencias) y el **Plano de Datos/Ejecución** (sandboxes en dos tiers con cold-start <5ms), las **cinco topologías de implementación**, el **espectro completo de cinco patrones de ejecución** (MCP clásico, Tool Search, Code Mode, CLI y Modo Estabilizado) y la especificación canónica **MCP Core `2026-07-28` Stateless-First**.

---

## 1. Fundamentos Arquitectónicos: Rol de MCP y por qué Surge Code Mode

El **Model Context Protocol (MCP)**, publicado por Anthropic en noviembre de 2024 y donado posteriormente a la **Agentic AI Foundation (AAIF)** de la Linux Foundation (junto con Goose de Block y `AGENTS.md`), superó los 500 millones de descargas mensuales en sus SDKs de primer nivel (TypeScript, Python, Go y C#) y más de mil millones de descargas acumuladas en Python y TypeScript, operando como puente universal basado en **JSON-RPC 2.0** para resolver el problema de integración $M \times N$.

> **Axioma Arquitectónico Central:** **MCP no reemplaza a las APIs REST o GraphQL corporativas** (Salesforce, HubSpot, Microsoft Dynamics 365 o sistemas propietarios). MCP opera como una **capa de abstracción semántica** que invoca dichos endpoints en nombre del modelo de lenguaje y del usuario autenticado, traduciendo intenciones agénticas en operaciones seguras de red.

Al escalar hacia ecosistemas empresariales con decenas de servidores y miles de endpoints, emergieron dos cuellos de botella estructurales del *tool calling* clásico:

1. **Obesidad de la Ventana de Contexto (*Upfront Context Tax*):** El cliente invoca `tools/list` y serializa nombres, descripciones y JSON Schemas completos en el prompt del sistema antes de leer la petición del usuario.
   - Mediciones de Anthropic muestran que 58 herramientas (GitHub, Slack, Sentry, Grafana, Splunk) consumen ~55.000 tokens iniciales, superando 100.000–134.000 tokens al añadir plataformas como Jira.
   - Exponer los 2.594 endpoints de la API de Cloudflare como herramientas MCP nativas consume **1.170.523 tokens** con esquemas completos (o **244.047 tokens** reduciéndolos únicamente a parámetros obligatorios), diluyendo la atención y elevando alucinaciones entre herramientas similares.
2. **Impuesto de Resultados Intermedios y Latencia Secuencial:** Cada invocación clásica emite tokens sintéticos (`<|tool_call|>`, `<|tool_result|>`) que detienen la generación y devuelven respuestas JSON crudas a la ventana de contexto. Al transferir una transcripción de dos horas (~50.000 tokens) de Google Drive a Salesforce o auditar 140 archivos buscando llamadas `fetch()`, toda la carga intermedia atraviesa la red neuronal en múltiples rondas WAN. A esto se suma una asimetría de preentrenamiento (observada por Cloudflare y Block/Goose): los modelos frontera acumulan millones de repositorios reales de TypeScript y Python frente a conjuntos mucho más acotados y sintéticos de trayectorias JSON-RPC.

**Code Mode** (acuñado el 26 de septiembre de 2025 por Kenton Varda y Sunil Pai en Cloudflare y formalizado el 4 de noviembre de 2025 por Anthropic como *Code Execution with MCP*, seguido de *Programmatic Tool Calling* y *Tool Search* el 24 de noviembre de 2025) separa la **planificación de alto nivel** (que permanece en el LLM) de la **ejecución algorítmica y el movimiento de datos** (delegados a un intérprete determinista capaz de iterar sobre paginación, aplicar condicionales y despachar consultas paralelas con `Promise.all` —en ejecuciones no pausables— o `asyncio.gather` —en actividades Temporal— sin contaminar el contexto). A lo largo de 2026 el patrón se estandarizó en toda la industria: Cloudflare lanzó su servidor MCP unificado (`https://mcp.cloudflare.com/mcp`, >2.500 endpoints) y `@cloudflare/codemode` modular el 20 de febrero, Dynamic Workers en beta en marzo y su runtime durable en junio; OpenAI lanzó PTC en JS sobre V8 con GPT-5.6 en julio; la especificación **MCP `2026-07-28`** lo incorporó en sus *Client Best Practices*; Vercel presentó su Run SDK basado en QuickJS en agosto; Pydantic lanzó Monty 1.0 (adoptado por FastMCP 3.1+); y Anthropic habilitó Code Mode experimental en Claude Code (`v2.1.323`) el 17 de noviembre de 2026. Code Mode **no reemplaza a MCP ni simplifica la gobernanza**: desplaza el riesgo y la complejidad desde la ventana de contexto hacia el plano de ejecución.

---

## 2. El Principio de Separación de Planos y Sandboxing en Dos Niveles

La contradicción histórica entre la flexibilidad de la administración local y la contención estricta de la ejecución de código por IA se resuelve mediante la partición explícita en dos planos desacoplados:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                      ARQUITECTURA UNIFICADA EN DOS PLANOS                              │
├────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                        │
│   PLANO DE CONTROL (Host OS - Python Stdlib - Zero Dependencies)                       │
│   ├── Sincronizador Cross-Agent (NTFS Junctions sin privilegios)                       │
│   ├── Enrutador Documental y Descubrimiento BM25 Offline (<4ms)                        │
│   ├── Agregador y Mediador MCP 2026-07-28 Stateless-First (Stdio / Streamable HTTP)    │
│   ├── Resiliencia de Procesos OS: Drenado Asíncrono Stderr (4KB Win/64KB Linux) y Tail│
│   ├── Terminación en Árbol en Windows (taskkill /T /F) Anti-Procesos Huérfanos         │
│   ├── Almacén de Auditoría CCR + Cadenas Forenses Inmutables (forensic_chain.jsonl)   │
│   ├── Compuerta HITL / MRTR Criptográfica con ahash y Single-Use (ast_guard.py)       │
│   └── Tubería de Higienización Determinista y Context Provenance (sanitizer.py)       │
│                                           │                                            │
│                                           ▼ Cruce Frontera: Proxies RPC Tipados        │
│                                                                                        │
│   PLANO DE DATOS / EJECUCIÓN (Tiered Sandboxing - RAM Heap 64-512 MB)                  │
│   ├── Tier 1 (Hardened Enterprise): QuickJS WebAssembly Isolate                        │
│   │   ├── Memoria Lineal ArrayBuffer (Cuota 64 MB Hard Bound)                          │
│   │   ├── Límite de Pila C (1 MB) y Cero Syscalls POSIX al Host                        │
│   │   └── Concurrencia sin deadlocks de Asyncify vía Module Pool                       │
│   ├── Tier 0 (Portable Fallback): CPython Safe AST Sandbox                             │
│   │   ├── In-Process seguro con safe_builtins y ast_guard.py                           │
│   │   └── Cero dependencias externas adicionales en el host                            │
│   ├── globalOutbound: null (Cero sockets de red directos sin mediación)                │
│   ├── fs: null / OS modules: blocked (Cero acceso directo a disco del host)            │
│   ├── Two-Phase Commit (2PC): Staging Context (.staging_*) + Rollback Hooks            │
│   └── Filtrado Determinista de Cargas Útiles Masivas en RAM (O(1) tokens)             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. La Falacia del Límite de Sandboxing frente al Límite de Autorización

Un error crítico en arquitecturas agénticas consiste en creer que un sandbox aislado (como V8 Isolate, Docker o WebAssembly) protege las operaciones de negocio:
1. **El Sandbox protege la infraestructura del host:** Impide leer `/etc/passwd`, acceder a `C:\Windows`, invocar `cmd.exe` o saturar sockets TCP directos.
2. **El Sandbox NO comprende la semántica de negocio:** Si el script del LLM invoca `api.database.drop_table("users")` o `api.billing.transfer({ amount: 100000 })`, el sandbox lo considera una llamada legítima a un método expuesto y la ejecuta exitosamente.
3. **Ley de Oro Unificada:**  
   > *La gobernanza de autorización (RBAC), el control de concurrencia y las compuertas de intervención humana (HITL) residen exclusivamente en el **Plano de Control en el Host**, interceptando la llamada ANTES de emitirla a los sistemas externos.*

---

## 4. Contrato de Comunicación y Cruce de Fronteras

El código que corre en el sandbox nunca posee descriptores IPC nativos ni credenciales maestras:
1. **Dynamic Proxies:** El entorno inyecta objetos Proxy (`api.<namespace>.<tool>`).
2. **Serialización Local:** Al invocar un método, el Proxy empaqueta los argumentos y los despacha al host mediante un canal de mensajería en memoria.
3. **Intercepción y Validación:**
   - `ast_guard.py` ha clasificado previamente si el método es destructivo (`requiresApproval: true`).
   - El Gateway Sidecar del host inyecta las credenciales reales recuperadas de almacenes seguros (Vault/KMS), sin que jamás hayan estado expuestas en `process.env` o variables globales del sandbox.
   - Si la respuesta externa supera 1.200 tokens, el host genera un hash SHA-256 de 12 caracteres y persiste una copia de auditoría en `ccr_store.py` (`~/.mcptoon/ccr/`), vinculándola a la cadena forense (`forensic_chain.jsonl`), y devuelve la carga al sandbox para su reducción procedimental.
4. **Staging Transaccional 2PC:** Si el script produce archivos locales, estos se escriben en un directorio efímero `.staging_<executionId>`. Solo si el script culmina con éxito (`success: true`), los artefactos se promueven atómicamente a su destino final. Ante cualquier fallo o excepción, el staging se purga inmediatamente sin dejar archivos huérfanos.

---

## 5. El Estándar Canónico MCP `2026-07-28` Stateless-First, Transporte L7 y Tareas Asíncronas

Desde su concepción inicial hasta la revisión legacy `2025-11-25`, la ejecución sobre HTTP exigía handshake obligatorio (`initialize` / `notifications/initialized`), cabecera con estado `Mcp-Session-Id`, *sticky sessions* y almacenes de sesión en Redis/Memcached. El Plano de Control en `core_gateway.py` adopta la revisión oficial **MCP `2026-07-28`** (denominada informalmente *MCP v2* por Cloudflare), transformando el protocolo en **estrictamente sin estado en su capa base (Stateless-First)**:

1. **Supresión del Handshake Inicial (SEP-2575) y de `Mcp-Session-Id` (SEP-2567):** Cada solicitud HTTP POST es autodescriptiva; el transporte no almacena ni rastrea sesiones de conexión. En los SDKs oficiales vigentes (`@modelcontextprotocol/server 2.3.1` en TS v2, `mcp 2.3.0` en Python y FastMCP v4), el sobre de protocolo se encapsula explícitamente dentro de los parámetros y resultados.
2. **Encapsulamiento Obligatorio en `params._meta` / `result._meta` y Descubrimiento (`server/discover`):** En `schema/2026-07-28`, `"_meta"` **nunca** reside en la raíz del objeto JSON-RPC (reservada estrictamente a `jsonrpc`, `id`, `method`, `params`); toda petición exige `params._meta` (`RequestParams._meta`, obligatorio) y las respuestas admiten `result._meta` (`ResultMetaObject`):
   - `io.modelcontextprotocol/protocolVersion` (`MUST`): en HTTP debe coincidir exactamente con `MCP-Protocol-Version` (discrepancia → HTTP `400` / `-32020`; versión no soportada → `-32022`).
   - `io.modelcontextprotocol/clientCapabilities` (`MUST`): `{}` si no hay opcionales; ausencia → `-32021` (`MissingRequiredClientCapabilityError` y HTTP `400`).
   - `io.modelcontextprotocol/clientInfo` (`SHOULD`) en `params._meta` e `io.modelcontextprotocol/serverInfo` (`SHOULD`) en `result._meta` (autodeclarados, nunca para seguridad).
   - `traceparent`, `tracestate` y `baggage` (SEP-414): coexisten **sin prefijo DNS** en el mismo objeto `params._meta`.
   - `io.modelcontextprotocol/logLevel` está **deprecado** en `2026-07-28` (SEP-2577).
   - Si un cliente necesita inspeccionar capacidades antes de emitir operaciones (o verificar retrocompatibilidad local), invoca explícitamente **`server/discover`** (`DiscoverRequest`).
3. **Ordenamiento Determinista y Caché *Fail-Closed* (SEP-2549):** `tools/list`, `resources/list`, `resources/read`, `resources/templates/list`, `prompts/list` y `server/discover` retornan orden determinista con `ttlMs` (`>= 0`) y `cacheScope` como campos requeridos (`CacheableResult`), cuyo enum estricto es **`"public" | "private"`** (el valor `"user"` no existe). El aislamiento `"private"` rige por **contexto de autorización** (tokens de acceso distintos exigen cachés distintas), asumiendo los SDKs v2 un valor por defecto *fail-closed* de **`cacheScope: "private"` y `ttlMs: 0`**. Las guías `2026-07-28` combinan **descubrimiento progresivo** (decide *cuándo* se inyectan esquemas) y **Code Mode** (decide *cómo* se componen).

### 5.1 Matriz Comparativa: Especificación Legacy (`2025-03-26` / `2025-11-25`) vs. Stateless (`2026-07-28`)

| Dimensión Arquitectónica | Especificación Legacy (`2025-03-26` / `2025-11-25`) | Especificación Stateless (`2026-07-28`) | Impacto Operativo |
| :--- | :--- | :--- | :--- |
| **Negociación de Conexión** | Handshake obligatorio `initialize` / `initialized` al abrir sesión. | Sin handshake; metadatos por petición en `_meta` y consulta vía `server/discover`. | Elimina latencia de conexión inicial y fallos por sockets caídos. |
| **Gestión de Sesiones HTTP** | Cabecera `Mcp-Session-Id` vinculada a memoria de nodo. | Sin estado en transporte (SEP-2567); estado de negocio delegado a *handles* explícitos. | Escalado horizontal puro tras balanceadores L7 sin *sticky routing*. |
| **Enrutamiento de Tráfico** | Inspección profunda del cuerpo JSON-RPC para identificar la operación. | Cabeceras HTTP obligatorias `Mcp-Method` y `Mcp-Name` (SEP-2243). | Permite *rate-limiting* y reglas WAF por herramienta sin deserializar payload. |
| **Interacción Servidor-Cliente** | Peticiones iniciadas por el servidor sobre flujos SSE abiertos. | Solicitudes de Múltiples Viajes (MRTR, SEP-2322) mediante `InputRequiredResult`. | Confirmación humana transaccional sin mantener conexiones HTTP bloqueadas. |
| **Caché de Descubrimiento** | Listas dinámicas dependientes de sesión activa y eventos SSE. | Atributos `ttlMs` y `cacheScope` en respuestas de listas y lecturas (SEP-2549). | Reduce llamadas repetitivas a `tools/list` y ahorra ancho de banda. |
| **Resiliencia de Flujos SSE** | Reanudación mediante cabecera `Last-Event-ID`. | Sin reanudación SSE; flujos rotos exigen reemisión con nuevo ID JSON-RPC (SEP-2575). | Obliga a diseñar herramientas de escritura estrictamente idempotentes. |

### 5.2 Gestión del Estado de Negocio mediante Handles Explícitos
En flujos multi-turno (cotizaciones complejas, reservas de stock, flujos de aprobación), el servidor MCP **nunca debe ocultar estado en memoria volátil de proceso**:
1. La herramienta inicial (ej. `crm_create_quote_draft`) valida y acuña un *handle* único (ej. `quote_draft_tk_984f1a2`) respaldado en almacenamiento compartido duradero (PostgreSQL / Redis).
2. El *handle* se devuelve explícitamente en `CallToolResult` para que el modelo lo conserve en su contexto y lo suministre en invocaciones posteriores (`crm_confirm_quote(quote_handle=...)`). Esto permite múltiples transacciones concurrentes sin colisiones ni contaminación cruzada.

### 5.3 Enrutamiento L7 y Validación Anti-Request Smuggling (SEP-2243)
Bajo transporte *Streamable HTTP*, toda petición debe declarar cabeceras inspeccionables por balanceadores y WAFs sin parsear JSON: `MCP-Protocol-Version` (`2026-07-28`), `Mcp-Method` (`tools/call`, `tools/list`, `resources/read`) y `Mcp-Name` (nombre exacto de herramienta, recurso o prompt):

```http
POST /mcp HTTP/1.1
Host: mcp-gateway.empresa.com
Content-Type: application/json
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: salesforce_update_opportunity
Authorization: Bearer eyJhbGciOi...

{
  "jsonrpc": "2.0",
  "id": "req-98231",
  "method": "tools/call",
  "params": {
    "name": "salesforce_update_opportunity",
    "arguments": { "opportunity_id": "0068d00000abc12", "stage": "Negotiation" },
    "_meta": { "io.modelcontextprotocol/protocolVersion": "2026-07-28" }
  }
}
```
> **Regla Anti-Request Smuggling:** Gateways y servidores deben validar coherencia estricta entre cabeceras HTTP y JSON-RPC:
> $$\texttt{Header}(Mcp-Method) == \texttt{Body}(method) \quad \land \quad \texttt{Header}(Mcp-Name) == \texttt{Body}(params.name)$$
> Toda discrepancia debe rechazarse con `HTTP 400 Bad Request` para neutralizar evasiones de WAF o contrabando de peticiones (implementado en `core_gateway.validate_l7_headers()`).

### 5.4 Suscripciones Asíncronas (`subscriptions/listen`) e Invalidación de Caché
- Se sustituye el antiguo endpoint HTTP GET por el método **`subscriptions/listen`** sobre un flujo POST de larga duración para eventos `toolsListChanged` y `resourcesListChanged`, etiquetando cada notificación con `io.modelcontextprotocol/subscriptionId`.
- Al recibir `notifications/tools/list_changed`, los clientes deben **invalidar inmediatamente** la caché del catálogo **incluso si `ttlMs` no ha expirado** (defensa anti-*schema drift*).
- Las notificaciones locales de progreso (`notifications/progress`) fluyen exclusivamente sobre la respuesta de la solicitud que las originó.

### 5.5 Extensión de Tareas Asíncronas (`io.modelcontextprotocol/tasks` - SEP-2663)
Extensión oficial opcional (negociada vía `clientCapabilities.extensions["io.modelcontextprotocol/tasks"]`; error `-32021` si es requerida y falta) para cómputos costosos, procesamiento por lotes y APIs de trabajos externos en `tools/call` (sin fijar un umbral numérico como `>2s` en la norma):
- **Métodos eliminados:** Se descartan `tasks/result` (bloqueante) y `tasks/list` (listado global innecesario) de la antigua versión experimental `2025-11-25` (SEP-1686).
- **Modelo normativo:**
  - `tasks/get`: Sondeo (*polling*) no bloqueante de estado (`pending`, `running`, `complete`, `failed`) y recuperación de resultados.
  - `tasks/update`: Modificación, cancelación o **envío de `inputResponses`** (`{ taskId, inputResponses }` → `UpdateTaskResult`) cuando una tarea en segundo plano entra en estado `input_required` *(nota: `tasks/input_response` no existe en SEP-2663; fue un vestigio histórico del borrador SEP-2322)*.
- **Regla de Composición con MRTR:** Toda interacción MRTR previa a la creación de la tarea **DEBERÍA (`SHOULD`) resolverse de forma síncrona antes de emitir `CreateTaskResult`**, reservando `tasks/update` para solicitudes de entrada surgidas durante la ejecución en segundo plano.
- **Invariante de Persistencia:** Los *handles* de tareas (`taskId`) deben persistirse en almacenamiento compartido (PostgreSQL / Redis) para que cualquier réplica del clúster atienda `tasks/get` y `tasks/update`.

### 5.6 Deprecaciones Estructurales Formales (SEP-2577)
Toda arquitectura MCP moderna debe evitar tres capacidades deprecadas con ventana de retiro de 12 meses:
1. **Roots (`roots/list`, `notifications/roots/list_changed`):** Acoplamiento a FS local inadecuado para cloud. *Sustitución:* suministrar rutas, `tenant_id` o URIs como argumentos explícitos o parámetros de inicialización.
2. **Sampling (`sampling/createMessage`):** Riesgo de seguridad al delegar inferencia arbitraria del servidor hacia el cliente. *Sustitución:* el backend del servidor MCP invoca directamente las APIs LLM o implementa arquitectura Dual-Model en el servidor.
3. **Logging Legacy (`logging/setLevel` y `notifications/message` descontrolado):** Saturación de canales y falta de granularidad por petición. *Sustitución:* `logging/setLevel` queda eliminado; el nivel se solicita por mensaje vía `_meta.io.modelcontextprotocol/logLevel` y la telemetría operativa fluye vía `stderr` (en `stdio`) o canalizaciones OpenTelemetry (en HTTP).

### 5.7 Política de Interoperabilidad Legacy (`2024-11-05` / `2025-11-25`) ↔ `2026-07-28`
En ecosistemas empresariales con servidores activos anteriores a `2026-07-28` (p. ej. gateways Edge sobre `2024-11-05` con herramientas atómicas, confirmación *preview-first* `confirm: false` y ausencia de `outputSchema` o cabeceras L7):
1. **Regla de Veracidad SSOT en Repositorios Downstream:** La documentación operativa de cada servicio (`SSOT_MCP.md`) describe estrictamente el código real desplegado; el estándar `2026-07-28` rige como **arquitectura objetivo** y para todo desarrollo nuevo, nunca como reescritura forzada de contratos estables en producción sin ADR previo.
2. **Puente de Compatibilidad en `CoreGateway` (`scripts/core_gateway.py`):**
   - **Transporte:** En `stdio` local conserva el ciclo `initialize` / `notifications/initialized`, mientras que en HTTP utiliza `server/discover` y cabeceras L7 (`SEP-2243`).
   - **Ausencia de `outputSchema`:** Si un servidor legacy omite `outputSchema`, `generate_dts()` emite `Promise<unknown>` (evitando alucinación de propiedades) y las guías de [`03`](03-progressive-discovery-bm25-dts.md) §3.2 aplican el helper `extract(value, ExpectedType)` validado determinísticamente.
   - **Umbral Progresivo (>10–15 tools):** Cuando un servidor legacy supera ~10–28 herramientas, se activa *Tool Search* / descubrimiento BM25 del lado cliente o gateway (`defer_loading`) sin exigir refactorizar el servidor upstream ni introducir Code Mode si las consultas son de 1–2 pasos.
   - **Ruta de Migración Incremental:** (1) Añadir `outputSchema` + `structuredContent` preservando `TextContent`, (2) validar cabeceras L7 `Mcp-Method`/`Mcp-Name`, y (3) adoptar MRTR (`InputRequiredResult`) cuando el cliente soporte `elicitation/create`.

---

## 6. Las Cinco Topologías de Implementación en el Ecosistema (2025–2026)

La elección de dónde reside el script de orquestación define quién asume el cómputo del sandbox, dónde viven las credenciales y qué marcos de cumplimiento (HIPAA, Zero Data Retention) quedan habilitados o bloqueados:

| Topología | Implementaciones de Referencia (2025–2026) | Lenguaje y Runtime de Ejecución | Mecanismo de Descubrimiento | Frontera de Credenciales y Estado | Consideración Operativa Clave |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Lado del Cliente / Harness** | Anthropic File-Tree; Goose v1.17+ (AAIF); PydanticAI `CodeMode`; Claude Code v2.1.323+; UTCP `@utcp/code-mode`; Pi | TS/JS (Boa JS en Goose, Node VM en UTCP, QuickJS/WASM en Pi, `REPL` en Claude Code); Python en Monty (PydanticAI) | Árbol `./servers/`, `search_modules`/`read_module`, o catálogo dinámico en instrucciones | El host local o harness gestiona el cliente MCP y la sesión; estado en archivos locales, REPL serializable o Temporal | Máxima flexibilidad local; exige que cada cliente opere su propio aislamiento (en Claude Code el JS corre fuera del sandbox shell) |
| **2. Lado del Servidor MCP** | Cloudflare `codeMcpServer` / `openApiMcpServer`; FastMCP v3.1.0 `CodeMode`; PMCP Rust SDK (`validate_code`/`execute_code`) | JS/TS en V8 Isolates (Dynamic Workers); Python en Monty (`MontySandboxProvider`); SQL/GraphQL/JS en PMCP | `search()` + `execute()`; hasta 4 meta-tools (`Search`, `GetSchemas`, `GetTags`, `ListTools`) + `execute`; `describe_schema` | Credenciales alojadas en el servidor/host; el código nunca ve secretos; estado stateless o Durable Object SQLite | Permite que *cualquier* cliente MCP use Code Mode sin sandbox local; arriesga sobreingeniería en servidores pequeños |
| **3. MCP Gateway Centralizado** | Bifrost Gateway; Docker MCP Gateway; IBM ContextForge (issue #2952); StackOne; Agentgateway | Starlark embebido (Bifrost); contenedores Docker + volúmenes; Landlock+seccomp / VM; puente HTTP JSON-RPC | `listToolFiles` / `readToolFile` (`.pyi`) / `getToolDocs`; `mcp-find` + `mcp-add`; VFS `/tools/` | El gateway actúa como broker único de OAuth, RBAC, auditoría y tokenización de PII entre servidores upstream | Punto óptimo empresarial para mover datos entre sistemas (CRM → DWH) y cubrir agentes internos *long-tail* sin harness avanzado |
| **4. PTC Hospedado por Proveedor LLM** | Anthropic Programmatic Tool Calling (`code_execution_20260521` GA); OpenAI GPT-5.6 Responses API (`programmatic_tool_calling`) | Python en contenedor administrado con estado REPL (Anthropic, límite 90s/celda); JS en runtime V8 efímero por ejecución (OpenAI) | Opt-in vía `allowed_callers` combinado con `tool_search` y `defer_loading: true` en nivel superior | El proveedor ejecuta la orquestación sin internet; las herramientas reales siguen ejecutándose en el cliente o servidor MCP | Cero mantenimiento de sandbox, pero asimetría regulatoria: Anthropic PTC no es elegible para ZDR y bloquea HIPAA con HTTP `400`; OpenAI Responses API sí admite ZDR |
| **5. Navegador / UI Code Mode** | Arize Phoenix PXI; Cloudflare `IframeSandboxExecutor` | JavaScript en Web Worker del navegador o `iframe` aislado | `search_browser_actions` (firmas TS con disponibilidad por ruta) + `execute_browser_action` | Sesión activa del usuario en el navegador; validación en 6 pasos en el hilo principal vía `postMessage` | Colapsa flujos complejos de interfaz (58 herramientas → 2), pero añade fricción en acciones triviales de un clic |

### 6.1 Tres Criterios Arquitectónicos Determinantes
1. **Asimetría Servidor Individual vs. Gateway y la Regla de Ubicación Única (Speakeasy):** Construir un sandbox y un buscador propietario dentro de un servidor MCP individual modesto suele ser sobreingeniería (*"un sombrero sobre un sombrero"*), porque los proveedores frontera ya entrenan sus modelos para *Tool Search* en el cliente y una búsqueda en el servidor compite con esa capa y opaca la auditoría por llamada. En entornos corporativos, el **MCP Gateway** es el punto natural para centralizar un único sandbox, aplicar autorización por subllamada y mover miles de registros sin tocar el contexto del LLM. **Restricción estricta (Evitar Code Mode Anidado):** nunca habilitar Code Mode simultáneamente en el harness del cliente y en el gateway (de lo contrario el modelo genera código dentro de cadenas JSON doblemente escapadas, degradando la confiabilidad); los servidores y portales maduros proveen negociación explícita o desactivación (`?codemode=false` en `mcp.cloudflare.com`, o política `default_on` con *opt-out* `?codemode=off` en Cloudflare MCP Server Portals), aplicada determinísticamente en local por `sync_orchestrator.filter_servers_for_agent()` (ver [`07`](07-cross-agent-governance-ntfs.md)).
2. **Restricciones de Retención, Versionado y Cumplimiento en PTC Hospedado:**
   - **Anthropic PTC (`code_execution_20260521` GA, sin cabecera `anthropic-beta`):** Mantiene el runtime con persistencia REPL de `code_execution_20260120` añadiendo divulgación del límite de **90 segundos por celda Python** (`detection_timeout`), frente al timeout global (`execution_time_exceeded`) y ~270s esperando `tool_result` del cliente (`code_execution_20250825` sigue activo solo para Bash/edición de archivos sin PTC GA; Claude Haiku 4.5 carece de PTC/REPL). En `allowed_callers` (`["direct"]`, `["code_execution_20260521"]` o `["code_execution_20260120"]`), las respuestas `tool_use` emiten `caller: "code_execution_20260120"`, no opera como frontera de seguridad, es incompatible con `strict: true`, `$ref` circulares (`HTTP 400`) y `mcp_toolset`. **Cumplimiento:** el contenedor retiene datos hasta **30 días** (y los archivos en la **Files API persisten hasta borrado explícito**); no es elegible para **ZDR** (ejecuta sin error 400 pero fuera de cobertura ZDR; en `web_search`/`web_fetch` ZDR fijar `allowed_callers: ["direct"]`) y está **bloqueado bajo HIPAA con HTTP `400`** (`invalid_request_error`).
   - **OpenAI PTC (Responses API, GPT-5.6 jul 2026):** Instancia un runtime V8 JS fresco y *stateless* por programa (sin Node.js, sin red, sin FS ni estado persistente), compatible con ZDR cuando la política está activada en la organización/proyecto (`store: false` por sí solo no habilita ZDR y la Agents API no es elegible).
3. **Límites Reales de Aislamiento en Harnesses Locales (Claude Code):** La activación experimental en Claude Code (v2.1.323+, `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`) agrupa `Bash`, `Read`, `Edit` y MCP dentro de un `REPL` JS; sin embargo, el sandbox aplica **únicamente a los comandos shell**, mientras el runtime JS y las llamadas a archivos, web y MCP corren **fuera del sandbox**. En modo `auto`, el clasificador evalúa el código previo a su ejecución sin poder inspeccionar rutas calculadas dinámicamente, y la función permanece bloqueada bajo ZDR, HIPAA, Amazon Bedrock, Google Cloud/Foundry y trazado OpenTelemetry (aunque el changelog v2.1.329 reporta compatibilidad con eventos y métricas OTel). Para aislamiento fuerte, el harness completo debe correr dentro de contenedor o VM.

---

## 7. Espectro Completo de Patrones de Ejecución y Modo Estabilizado

Definir cuándo implementar Code Mode exige compararlo frente a los cinco patrones vigentes:

| Dimensión Técnica | MCP Clásico (Direct Tool Calling) | Tool Search / Progressive Discovery | Code Mode / Programmatic Tool Calling | CLI (`bash` + Unix Pipes) | Modo Estabilizado (Skills / Snippets) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Problema que resuelve** | Interoperabilidad y contratos tipados estándar | Inflación de definiciones en contexto (hasta -85% tokens de esquema) | Inflación de esquemas **y** resultados intermedios + flujo multipaso | Mínima sobrecarga de contexto y composición local rápida | Costo, latencia y no determinismo en flujos repetitivos de alto volumen |
| **Datos intermedios en contexto** | Pasan completos por el LLM en cada turno | Pasan completos por el LLM en cada turno | Permanecen en variables del sandbox; solo regresa el resumen | Filtrados en memoria del proceso vía pipes (`\| jq`, `grep`) | Procesados íntegramente en código determinista guardado |
| **Control de flujo y paralelismo** | Secuencial, 1 decisión por turno del LLM | Secuencial tras la fase de búsqueda | Nativo en código (`for`, `if`, `try/catch`, `Promise.all`, `asyncio.gather`) | Scripts de shell y tuberías nativas | Flujo precompilado, probado y versionado |
| **Latencia en tarea simple (1 paso)** | Óptima (0 ms sandbox; ~5 ms socket MCP persistente) | Penalizada (+1 turno de búsqueda) | Penalizada (búsqueda + generación de código + arranque sandbox) | ~200 ms por creación de subproceso OS | Mínima (sin síntesis de código del LLM) |
| **Infraestructura de sandbox** | No | No | Sí (propia o PTC hospedado por el proveedor) | Exige aislamiento de host/contenedor ante input no confiable | Sí, sobre código auditado y congelado |
| **Autenticación multi-tenant y gobernanza** | OAuth 2.1 por usuario, revocación y auditoría por llamada | Idéntica a MCP clásico; filtrado por scope (borrador SEP-1881) | Requiere proxy/broker RPC y políticas por subllamada o firma HMAC | Débil: credenciales de entorno compartidas y logs planos (`bash_history`) | Fuerte: código revisado previamente con permisos mínimos fijos |
| **UX de aprobación humana (HITL)** | Clara e intuitiva por acción individual | Clara por acción individual | Compleja (revisar código); exige planes de acción, HMAC o *replay* | Difícil de gobernar granularmente (reglas regex evadibles) | Aprobación en diseño/despliegue o por parámetros estructurados |
| **Fiabilidad en modelos pequeños / cuantizados** | Alta en catálogos pequeños; cae en catálogos grandes | Mejora sustancialmente la precisión de selección | Muy sensible a la calidad del código generado y al `outputSchema` | Alta alucinación de *flags* en comandos Tier 3 (`sed`, `awk`, `find`) | Máxima (el modelo solo invoca el *skill* por nombre y argumentos) |

### 7.1 Bucle Interno (CLI) vs. Bucle Externo (MCP)
Benchmarks de **Scalekit** (75 corridas en Claude Sonnet 4 comparando `gh` CLI vs. servidor MCP oficial de GitHub con 43 herramientas) midieron **4x a 32x menos tokens** con CLI, costo mensual **17x menor** (3,20 USD vs. 55,20 USD por 10.000 operaciones) y **100% de éxito frente a 72%** en MCP clásico (afectado por timeouts). En **Microsoft Intune**, `mgc` CLI consumió ~4.150 tokens frente a ~145.000 tokens de Microsoft Graph MCP. De igual modo, una auditoría de 11 harnesses de programación (`arXiv:2609.00006`, sep 2026) encontró que 0 de 11 emplean RAG vectorial sobre repositorios y Mini-SWE-Agent supera 74% en SWE-Bench Verified con una sola herramienta `bash`, aunque MCP ya está presente en 8 de los 11 sistemas justo detrás de `SKILL.md` (9 de 11).

No obstante, la CLI expone acceso shell demasiado amplio, carece de OAuth multiusuario con revocación granular y sufre alucinación de flags en modelos pequeños. Por ello, la práctica consolidada separa:
- **Bucle interno local (monousuario):** CLI nativa (`git`, `gh`, `jq`, `ripgrep`, `kubectl`) + `SKILL.md`.
- **Bucle externo multiusuario:** MCP —escalado con Tool Search o Code Mode cuando la carga lo justifique—.

### 7.2 Destilación de Tres Fases hacia el Modo Estabilizado
Code Mode no es el estado estacionario de flujos recurrentes, sino el puente para destilar código determinista (Browserbase, Anthropic, Cloudflare *Snippets*):
1. **Fase 1 — *Tool Mode*:** Operaciones simples y directas de 1–2 pasos.
2. **Fase 2 — *Code Mode*:** Síntesis dinámica de orquestaciones nuevas y analítica de cola larga.
3. **Fase 3 — *Stabilized Mode*:** Promoción curada de scripts validados a artefactos direccionables, versionados y reutilizables (`runtime.saveSnippet()` en Cloudflare; `./skills/*.ts` con `SKILL.md` en Anthropic y Apache Airflow). **Regla de promoción:** verificar siempre que la ejecución haya concluido en estado `completed` antes de guardarla como *snippet* o *skill*. El flujo estabilizado corre sin pagar razonamiento ni generación repetida de código, retornando a Code Mode solo ante cambios de interfaz para autorreparación.
