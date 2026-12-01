# Dimensión 06: Human-in-the-Loop (HITL), Cinco Patrones de Compuerta, Inspección AST y Protocolo MRTR (SEP-2322)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Cerrar la brecha crítica de confirmación en acciones destructivas (`arXiv:2611.02527`), formalizar la **doble barrera preventiva** (`ast_guard.py` + **MRTR SEP-2322** HMAC-SHA256 / prohibición de SSE inverso **SEP-2260**) y sistematizar los **cinco patrones deterministas de compuerta HITL** consolidados en producción para evitar pausas bloqueantes en vuelo.

---

## 1. El Dilema de HITL en Ejecuciones Distribuidas y la Brecha de Aprobación

El estudio **`arXiv:2611.02527` (*When Neither Side Confirms*, noviembre de 2026)** constató una brecha crítica: numerosos hosts MCP despachan herramientas destructivas sin confirmación humana en ejecuciones no interactivas, mientras los servidores que intentan solicitar confirmación fallan por incompatibilidad del protocolo.

Al mismo tiempo, en Code Mode **pausar un contenedor o un socket HTTP en vuelo esperando aprobación humana es un anti-patrón operativo** que provoca timeouts de red, agotamiento de pools y fugas de recursos; además, las pausas en memoria basadas en un `executionId` efímero colapsan ante balanceadores de carga o ataques de repetición (*Parameter Tampering*).

La arquitectura unificada implementa la **Doble Barrera Preventiva** y los cinco patrones deterministas del ecosistema:

```
┌────────────────────────────────────────────────────────────────────────┐
│              DOBLE BARRERA PREVENTIVA PARA OPERACIONES HITL            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 1: INSPECCIÓN ESTÁTICA AST PRE-FLIGHT (ast_guard.py)           │
│ • Analizador en microsegundos (<1ms) sobre el AST del código Python.   │
│ • Veta constructores prohibidos (eval, exec, __import__, fs escapes).  │
│ • Detecta llamadas mutativas/destructivas (delete, drop, transfer).    │
│ • Si detecta mutación en contexto no interactivo: CANCELA EJECUCIÓN.   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Pasa validación sintáctica
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 2: PROTOCOLO CRIPTOGRÁFICO MRTR (SEP-2322)                     │
│ • Conector emite InputRequiredResult (resultType: "input_required").   │
│ • Token requestState firmado con HMAC-SHA256 vinculando ahash y nonce. │
│ • Operador humano autoriza los parámetros exactos en interfaz.         │
│ • Reanudación: valida firma, ahash == SHA256(args) y consumo único.   │
│ • Ataques de manipulación o repetición: abortados de inmediato.        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Los Cinco Patrones Deterministas de Compuerta HITL en Producción (2026)

En función de la topología y el radio de impacto, el ecosistema ha consolidado cinco patrones deterministas sin sockets bloqueados en vuelo:

| Patrón de Aprobación | Implementaciones de Referencia | Mecanismo Determinista de Control | Caso de Uso Óptimo |
| :--- | :--- | :--- | :--- |
| **1. Separación Lectura/Escritura + Plan de Acción** | Browserbase; OpenAI PTC; arquitecturas de dos etapas | Code Mode queda restringido estrictamente a lectura, unión y transformación; las mutaciones se devuelven como un plan estructurado hacia herramientas directas con contrato estrecho | Sistemas financieros, despliegues y cambios de permisos con alto radio de impacto |
| **2. Validación Previa + HMAC-SHA256 + Cedar/AVP** | PMCP Rust SDK (`validate_code` / `execute_code`) | `validate_code` parsea SQL/GraphQL/JS/MCP, clasifica en `Read`/`Write`/`Delete`/`Admin`, evalúa políticas Cedar/AVP **fail-closed** y firma un token HMAC-SHA256 (TTL 5 min) con hash del código, usuario, sesión y esquema; cualquier alteración invalida `execute_code` | Consultas de cola larga sobre bases de datos, GraphQL y APIs OpenAPI bajo gobernanza IT continua |
| **3. Inspección AST Total contra *Allowlist*** | Bifrost Gateway (Starlark) | El gateway extrae estáticamente todas las invocaciones de herramientas del script antes de ejecutar; si una sola queda fuera de la lista de autoaprobación, todo el script pasa a revisión manual | Gateways multi-servidor donde la mayoría de los scripts son lecturas compuestas |
| **4. *Abort-and-Replay* Durable o Bloqueo No Destructivo** | Cloudflare `requiresApproval`; Apache Airflow AI Provider 1.0 | Cloudflare aborta el sandbox al tocar una herramienta restringida y reanuda por *replay* tras aprobación (ver [`05-resilience-ccr-staging-rollback.md`](05-resilience-ccr-staging-rollback.md)); en Airflow `CodeMode`, la llamada restringida dentro de `run_code` se bloquea notificando al modelo (y `SandboxToolset` nunca se combina con pausas HITL) | Agentes de larga duración con aprobaciones asíncronas sobre almacenamiento durable |
| **5. Aprobación por Script con Intención Declarada** | Arize Phoenix PXI (`write_description`) | Las lecturas corren sin fricción; cualquier mutación exige `write_description` en lenguaje natural y autorización única del usuario antes de iniciar (omitirla dispara `APPROVAL_REQUIRED`) | Asistentes interactivos de interfaz web donde el usuario supervisa la sesión en tiempo real |

---

## 3. Inspección Sintáctica Pre-Flight con AST/Léxico y Mutabilidad Contract-First

Antes de ejecutar cualquier bloque de código Python o JavaScript en los sandboxes Tier 0 o Tier 1, `SandboxRuntime.run_script()` invoca de forma unificada **`ast_guard.inspect_code(code, language=...)`** **antes** de bifurcar hacia `_run_wasm()` o `_run_python()`:

### 3.1 Mitigación de la Evasión por Verbos (`VULN-ARCH-006`) y Cobertura Dual (Python + JS)
Confiar exclusivamente en una lista de verbos como `delete` o `drop` permite evasiones donde acciones destructivas usan verbos alternativos (`patch_dependency`, `kill_process`, `apply_migration`, `put_s3`, `overwrite_file`). La arquitectura implementa capas combinadas en `scripts/ast_guard.py`:
1. **Evaluación Contract-First de Metadatos Tipados:** Si la herramienta define metadatos tipados (esquemas Zod o contratos MCP), se consultan directamente `isMutating`, `sideEffects` y `riskLevel` (recordando que `ToolAnnotations` del servidor son solo informativas y no autoritativas por sí mismas).
2. **Patrón Fail-Closed por Defecto con Allowlist de Lectura (`_classify_call` compartido):**
   - Métodos reconocidos como solo lectura (`get`, `read`, `list`, `search`, `describe`, `inspect`, `check`, `estimate`, `find`, `query`, `count`, `verify`, `fetch`, `show`, `view`, `diff`) ejecutan sin pausa.
   - Cualquier método no clasificado explícitamente como solo lectura o coincidente con `MUTATIVE_PATTERNS` suspende la ejecución (`enforce_hitl_veto=True`) y exige aprobación HITL vía MRTR.
3. **Veto de Primitivas Inseguras por Lenguaje:**
   - **Python (AST nativo `ast.parse`):** Prohíbe `eval`, `exec`, `compile`, `__import__`, `input` (`VULN-SAST-010`), metaprogramación reflexiva (`__subclasses__`, `__bases__`, `__globals__`, `__code__`, `__closure__`) e IPs privadas anti-SSRF (RFC 1918).
   - **JavaScript / TypeScript (`inspect_js_code` con lexer de máquina de estados):** Analiza literales, plantillas `${...}` y cadenas de invocación bloqueando `eval`, `Function` (`new Function`), `import()` dinámico, `require`, `WebAssembly`, `Reflect.construct`, `Object.setPrototypeOf`, `__proto__`, `*.constructor.*` e IPs privadas RFC 1918.
4. **Determinismo Instantáneo:** El análisis estático pre-flight se ejecuta en menos de 1 ms antes de iniciar el sandbox.

---

## 4. Especificación Criptográfica MRTR (SEP-2322) y Articulación con Tasks (SEP-2663) y Code Mode

En versiones legacy (`2025-11-25`), un servidor que requería confirmación humana enviaba una petición inversa manteniendo un flujo SSE abierto. La especificación `2026-07-28` **prohíbe tajantemente las peticiones iniciadas por el servidor fuera del procesamiento activo de una solicitud del cliente (SEP-2260)** y las sustituye por **MRTR (SEP-2322)** en el núcleo del protocolo.

### 4.0 Matriz de Articulación Normativa: MRTR (SEP-2322) vs. Tasks (SEP-2663) vs. `@cloudflare/codemode`
MRTR (`SEP-2322`) y `io.modelcontextprotocol/tasks` (`SEP-2663`) son mecanismos **complementarios** (no sustitutivos, y sin umbral numérico de tiempo como `>2s`):
- **Regla de Composición SEP-2663:** Todo servidor que requiera interacción MRTR previa a la creación de una tarea **DEBERÍA (`SHOULD`) resolver todos los intercambios MRTR de manera síncrona antes de responder con `CreateTaskResult`**, reservando `tasks/update` para inputs surgidos durante la ejecución en segundo plano.

| Dimensión | SEP-2322: MRTR (Núcleo `2026-07-28`) | SEP-2663: `io.modelcontextprotocol/tasks` | Cloudflare `@cloudflare/codemode 0.5.6` |
| :--- | :--- | :--- | :--- |
| **Nivel** | Núcleo obligatorio de `2026-07-28` | Extensión opcional negociada en `clientCapabilities.extensions` (`-32021` si falta) | Runtime durable de aplicación (`CodemodeRuntime`) |
| **Señal de Pausa** | `InputRequiredResult` (`resultType: "input_required"`, `inputRequests`, `requestState`) | `CreateTaskResult` → `tasks/get` con `status: "input_required"` + `inputRequests` | `ProxyToolOutput` (`status: "paused"`, `executionId`, `pending: PendingAction[]`) |
| **Reanudación** | Reintento de petición con nuevo JSON-RPC `id`, `requestState` y `inputResponses` | Cliente invoca **`tasks/update`** (`{ taskId, inputResponses }`) *(no `tasks/input_response`)* | Host invoca `runtime.approve({ executionId })` (*Abort-and-Replay* desde SQLite) |
| **Uso Óptimo** | Llamadas síncronas o input previo a crear tarea | Input surgido durante ejecución en segundo plano (`tools/call`) | Pausas dentro de scripts Code Mode vinculados vía `executionId` |

```
       CLIENTE MCP (Host / Agente)                    SERVIDOR MCP (Gateway)
                 │                                              │
                 │ 1. tools/call crm.deals.update (id: "req-1") │
                 ├─────────────────────────────────────────────►│
                 │                                              │ ¿Requiere HITL? SÍ.
                 │                                              │ Genera requestState firmado
                 │ 2. InputRequiredResult (resultType: "input_required")
                 │◄─────────────────────────────────────────────┤
                 │                                              │
    [Despliega UI de confirmación                               │
     Operador humano autoriza]                                  │
                 │                                              │
                 │ 3. tools/call crm.deals.update (id: "req-2") │
                 │    + requestState + inputResponses           │
                 ├─────────────────────────────────────────────►│
                 │                                              │ Verifica firma, TTL y
                 │                                              │ consumo único (Single-Use).
                 │                                              │ Ejecuta mutación.
                 │ 4. CallToolResult (resultType: "complete")   │
                 │◄─────────────────────────────────────────────┤
```

### 4.1 Anatomía de `InputRequiredResult` y Regla de Caja Negra
Toda respuesta bajo MRTR declara `resultType`: `"complete"` (finalizada con éxito o `isError: true`) o `"input_required"` (suspendida esperando confirmación o datos):
```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "result": {
    "resultType": "input_required",
    "requestState": "eyJnZW5fdGltZSI...|f8a3c9b4e1d...",
    "inputRequests": {
      "confirm_action": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "ALERTA: ¿Autoriza transferir 5,000 USD a la cuenta 'acc_99'?",
          "requestedSchema": {
            "type": "object",
            "properties": {
              "approved": { "type": "boolean" },
              "notes": { "type": "string" }
            },
            "required": ["approved"],
            "additionalProperties": false
          }
        }
      }
    }
  }
}
```
- **`inputRequests`:** Mapa de solicitudes locales hacia el cliente: `ElicitRequest` (`elicitation/create`), `CreateMessageRequest` (muestreo controlado) o `ListRootsRequest` (legacy).
- **`requestState` — Regla de Caja Negra para el Cliente:** Cadena opaca exclusiva del servidor; los clientes tienen **estrictamente prohibido** inspeccionar, decodificar, alterar o asumir su estructura y deben devolverla intacta.

### 4.2 El Ciclo de Reintento del Cliente
Tras capturar la aprobación humana, el cliente:
1. **NO reutiliza el `id` JSON-RPC original**; genera un nuevo `id` (ej. `"req-002"`).
2. Reenvía los argumentos originales junto a `requestState` intacto y el mapa `inputResponses` emparejado con las claves de `inputRequests`:
```json
{
  "jsonrpc": "2.0",
  "id": "req-002",
  "method": "tools/call",
  "params": {
    "name": "crm.deals.update_stage",
    "arguments": { "opportunity_id": "OPP-9481", "stage": "Closed Won", "discount_percent": 25.0 },
    "requestState": "eyJnZW5fdGltZSI6MTc4Njg5...|f8a3c9b4e1d...",
    "inputResponses": {
      "confirm_action": {
        "action": "accept",
        "content": { "approved": true, "notes": "Aprobado por el Director Regional" }
      }
    }
  }
}
```

### 4.3 Vectores de Ataque Forenses sobre `requestState`
Dado que `requestState` transita por el cliente (potencialmente comprometido), existen tres vectores críticos:
1. **Manipulación de Argumentos (*Privilege Escalation* / *Parameter Tampering*):** El operador aprueba 10% de descuento, pero el cliente manipula la segunda petición enviando `discount_percent: 100.0` o cambiando el ID destino.
2. **Ataques de Repetición (*Replay Attacks*):** Reenvío paralelo de un `requestState` ya aprobado dentro de su ventana de vigencia para duplicar créditos o borrados.
3. **Suplantación de Usuario (*User Misbinding*):** Un usuario básico intercepta el `requestState` emitido para un administrador y lo presenta bajo su propia sesión.

### 4.4 Los Invariantes Criptográficos Mandatorios y Resiliencia
Implementados de referencia en `scripts/ast_guard.py` (`mint_signed_request_state`, `verify_and_consume_request_state`, `create_input_required_result`):

1. **Autenticación, Integridad, Sujeto y Vinculación de Parámetros (`ahash`):**  
   El `requestState` es un token firmado (**HMAC-SHA256**) o cifrado (**JWE con AES-256-GCM**) con clave rotativa exclusiva del servidor vinculando:
   $$\texttt{Payload} = \{ \texttt{uid}: \text{ID del usuario}, \ \texttt{tool}: \text{Nombre exacto}, \ \texttt{ahash}: \text{SHA256}(\text{canonicalize}(args)), \ \texttt{nonce}: \text{UUID}, \ \texttt{exp}: \text{TS} + \text{TTL} \}$$
   Cualquier cambio de un solo byte en `uid`, `tool` o `args` colapsa con `PermissionError: Parameter tampering detected`. El TTL máximo permitido es **300 segundos (5 minutos)**.
2. **Cumplimiento de Uso Único (*Single-Use Enforcement*):**  
   Antes de ejecutar la mutación, el servidor consume atómicamente el `nonce` / `jti` en un almacén compartido (**Redis** `SET key value NX EX 300` o **PostgreSQL** `INSERT ... ON CONFLICT DO NOTHING`; en pruebas locales, `ast_guard._CONSUMED_NONCES`). Todo reenvío (`Replay Attack`) es rechazado inmediatamente.
3. **Resiliencia ante Respuestas Parciales:**  
   Si el cliente retorna `inputResponses` con campos faltantes o incompletos, el servidor no colapsa la conexión con error de protocolo: debe emitir un **nuevo `InputRequiredResult`** solicitando únicamente los campos pendientes.
