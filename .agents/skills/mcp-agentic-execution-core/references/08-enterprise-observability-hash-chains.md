# Dimensión 08: Observabilidad Distribuida OpenTelemetry GenAI (SEP-414) y Cadenas Forenses Inmutables

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Eliminar la **"caja negra" agéntica** y la **"trampa del código desechable"** persistiendo los 4 artefactos correlacionados de ejecución, definir la instrumentación distribuida bajo las **Convenciones Semánticas OpenTelemetry GenAI para MCP (v1.44.0 / SEP-414)** (`traceparent` W3C en `params._meta`, tabla de atributos y estabilidad, detección de *Runaway Loops*, histogramas y redacción PII opt-in), documentar las pilas de telemetría en producción (Goose/Jaeger/ClickHouse, Logfire, Arize Phoenix) y formalizar las **Hash Chains SHA-256** append-only para cumplimiento regulatorio (EU AI Act, GDPR, SOC 2 Type II).

---

## 1. La "Trampa del Código Desechable" y los 4 Artefactos Correlacionados

En sistemas agénticos con múltiples turnos y herramientas desacopladas, Code Mode introduce un punto ciego característico denominado la **"trampa del código desechable"**:
- Guardar únicamente la salida final del script oculta filtros erróneos o *joins* vacíos.
- Guardar solo el código fuente sin los datos devueltos por cada subllamada hace irreproducible cualquier fallo contra producción.

Por ello, cada corrida en producción **debe persistir de forma correlacionada cuatro artefactos**:
1. **El código generado exacto** enviado al sandbox.
2. **La versión de los esquemas activos** en ese instante (incluidos digests de *tool pinning*).
3. **El detalle de cada subllamada RPC/herramienta** con sus argumentos/respuestas redactadas y decisiones de política (RBAC, HITL, IFC).
4. **El resultado final junto con los `logs` capturados** (`stdout`/`stderr`) y su handle CCR si excede el umbral.

---

## 2. Propagación de Contexto W3C Trace Context (SEP-414)

Las **Convenciones Semánticas OpenTelemetry GenAI para MCP** y el estándar MCP Core `2026-07-28` (`schema/2026-07-28/schema.ts`, TS SDK `2.3.1`, Python `mcp 2.3.0`) unifican la telemetría distribuida mediante la inyección del contexto W3C (`traceparent`, `tracestate`, `baggage`) **sin prefijo DNS** dentro del campo obligatorio **`params._meta`** (`RequestParams._meta`) de cada mensaje JSON-RPC (**SEP-414**), coexistiendo en el mismo objeto con las claves `io.modelcontextprotocol/*` de **SEP-2575** (mientras `io.modelcontextprotocol/serverInfo` viaja en `result._meta`):

```json
{
  "jsonrpc": "2.0",
  "id": "req-201",
  "method": "tools/call",
  "params": {
    "name": "database.query",
    "arguments": { "sql": "SELECT id, balance FROM accounts WHERE user_id = 'usr_99'" },
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {},
      "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
      "tracestate": "rojo=00f067aa0ba902b7"
    }
  }
}
```
> **Precaución Operativa OTel (TS SDK v2 & Cloudflare Workers):** Nunca ubicar `_meta` en la raíz del objeto JSON-RPC (`core_gateway.build_jsonrpc_request()` lo inyecta en `params._meta`). Además, evitar propagadores por defecto que envíen `baggage` interno hacia servidores MCP externos (usar `W3CTraceContextPropagator`) y verificar banderas de muestreo en Cloudflare Workers (donde `traceparent` puede emitirse con bandera `00`).

La traza se inicia en el cliente agéntico, fluye por el Gateway y se propaga en las cabeceras HTTP hacia las APIs externas, construyendo un árbol unificado de tramos (*spans*).

---

## 3. Convenciones Semánticas OpenTelemetry GenAI para MCP (v1.44.0)

La jerarquía de tramos respeta los lineamientos del consorcio:

```
┌────────────────────────────────────────────────────────────────────────┐
│ SPAN RAÍZ: invoke_agent {gen_ai.agent.name} (gen_ai.operation="invoke")│
│ • gen_ai.agent.id, gen_ai.conversation.id                             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
         ┌──────────────────────────┴──────────────────────────┐
         ▼                                                     ▼
┌─────────────────────────────────────┐       ┌─────────────────────────────────────┐
│ SPAN HIJO: chat {provider.name}     │       │ SPAN HIJO: {mcp.method.name} {target}│
│ • gen_ai.operation.name = "chat"    │       │   (ej. tools/call execute_code)     │
│ • gen_ai.provider.name = "anthropic"│       │ • Integrado con execute_tool        │
│ • gen_ai.usage.input_tokens = 1420  │       │ • mcp.method.name, gen_ai.tool.name │
│ • gen_ai.usage.output_tokens = 280  │       │ • error.type ("tool_error" si isError)│
└─────────────────────────────────────┘       └─────────────────────────────────────┘
```

### 3.1 Tabla de Atributos Normativos de OpenTelemetry (v1.44.0 / 1.42.0-dev)

| Categoría de Telemetría | Nombre del Span | Atributos Clave de OpenTelemetry | Nivel de Estabilidad / Regla Forense |
| :--- | :--- | :--- | :--- |
| **Coordinación de Agente** | `invoke_agent {gen_ai.agent.name}` | `gen_ai.operation.name = "invoke_agent"`, `gen_ai.agent.id`, `gen_ai.agent.name`, `gen_ai.conversation.id`. | `Development`. Agrupa todos los turnos y llamadas a herramientas de una sesión completa. |
| **Inferencia de Modelo (LLM)** | `chat {gen_ai.provider.name}` | `gen_ai.operation.name = "chat"`, `gen_ai.provider.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `reasoning.output_tokens`, `gen_ai.response.finish_reasons`. | `Development`. Aísla costos de razonamiento (`reasoning.output_tokens`) vs. salida visible. |
| **Ejecución de Herramienta MCP** | `{mcp.method.name} {target}` (ej. `tools/call crm.contacts.get`, `tools/call execute_code`; evitar URIs de alta cardinalidad) | `mcp.method.name = "tools/call"`, `gen_ai.operation.name = "execute_tool"`, `gen_ai.tool.name`, `gen_ai.tool.type = "function"`, `gen_ai.tool.call.id`, `error.type`, `server.address`, `server.port`. | `Development` (`error.type`, `server.address` y `server.port` son **`Stable`**). Emite spans `CLIENT` y `SERVER` integrados con `execute_tool`. |
| **Captura de Payloads** | Eventos `gen_ai.content.*` o atributos `gen_ai.tool.call.*` | `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.tool.call.arguments`, `gen_ai.tool.call.result`. | **Estrictamente Opt-In**. Transporta PII/secretos; exige redacción perimetral en Collector. |

### 3.2 Reglas Normativas de Spans, Métricas, Runaway Loops y Redacción PII
1. **Atributo de Proveedor Canónico:** Usar siempre **`gen_ai.provider.name`** (`"anthropic"`, `"openai"`, `"google"`), nunca el obsoleto `gen_ai.system`.
2. **Array en Razones de Finalización:** `gen_ai.response.finish_reasons` es **siempre un arreglo de cadenas** (`["stop"]`, `["tool_use"]`), nunca un escalar.
3. **Mapeo Canónico de `error.type`:** Mapear `error.type` al código JSON-RPC, código HTTP o al valor estándar **`"tool_error"`** cuando la respuesta retorna `isError: true`.
4. **Histogramas de Duración Obligatorios:** Emitir los cuatro histogramas estándar: `mcp.client.operation.duration`, `mcp.server.operation.duration`, `mcp.client.session.duration` y `mcp.server.session.duration`.
5. **Control de Bucles Descontrolados (*Runaway Loops*):** `gen_ai.conversation.id` debe propagarse inmutablemente en todos los tramos de la sesión para disparar alertas automáticas si supera **>15 llamadas recursivas consecutivas** a herramientas sin respuesta al usuario.
6. **Span Links de Procedencia:** Cuando el resultado de una herramienta MCP se reinyecta como observación a un paso subsiguiente del LLM, vincular los tramos hermanos mediante un Span Link `{ "from": "output", "to": "input" }`.
7. **Protocolo de Redacción PII (Privacidad y Compliance):**
   - **Desactivado por Defecto:** `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false` en producción.
   - **Redacción en OpenTelemetry Collector:** Cualquier captura temporal ante incidentes debe atravesar un procesador de redacción perimetral que anonimice correos, teléfonos y tarjetas antes de persistir en el backend (SigNoz, Datadog, Elastic APM, ClickHouse).
   - **Aislamiento de Diagnóstico:** Toda sesión de depuración profunda debe acotarse a **un único servicio**, ventana máxima de **60 minutos** y autorización formal.

### 3.3 Pilas de Telemetría en Producción (2026)
- **Goose → OTLP (puerto 4318) → Jaeger → ClickHouse:** Correlacionando spans `stream_response_from_provider` y `dispatch_tool_call` con el bloque JavaScript exacto enviado a Cloudflare MCP.
- **Pydantic Logfire:** Expuesto incluso como **servidor MCP interno** (como en el despliegue de GuruSup) para diagnóstico asistido de incidentes en producción.
- **Arize Phoenix:** Trazabilidad integrada de ejecuciones de herramientas, UI actions y evaluación de trayectorias.

---

## 4. Cadena Forense Inmutable Encadenada Criptográficamente (*Hash Chains*)

Para garantizar no-repudio y admisibilidad forense ante auditorías legales (EU AI Act, GDPR, SOC 2 Type II), las organizaciones no pueden depender de bases relacionales mutables:

### 4.1 Arquitectura Append-Only y Contenido del Bloque Forense
Cada registro en el almacén de auditoría (`forensic_chain.jsonl`) se enlaza matemáticamente con el hash del bloque previo:

$$\text{RecordHash}_N = \text{SHA256}(\text{Index}_N : \text{Timestamp}_N : \text{PrevHash}_{N-1} : \text{Handle}_N : \text{Server}_N : \text{Tool}_N : \text{Size}_N : \text{Traceparent}_N)$$

```
┌─────────────────────────────────┐       ┌─────────────────────────────────┐
│           REGISTRO N-1          │       │            REGISTRO N           │
├─────────────────────────────────┤       ├─────────────────────────────────┤
│ Index: 10                       │       │ Index: 11                       │
│ PrevHash: a8f4c...              │       │ PrevHash: e3b0c44298fc1c...     │◄── Vinculación
│ RecordHash: e3b0c44298fc1c...   ├──────►│ RecordHash: 78f1a29c3d40...     │    Inquebrantable
└─────────────────────────────────┘       └─────────────────────────────────┘
```

En despliegues empresariales regulados, el registro forense extendido correlaciona los **7 campos mínimos** por operación comercial:
1. Marca temporal precisa en UTC e identificador de traza (`traceparent`).
2. Identidad del usuario autenticado (`sub` del token OAuth 2.1) y del agente (`gen_ai.agent.id`).
3. Nombre de la herramienta y digest SHA-256 de los argumentos canónicos de entrada (`ahash`).
4. Digest SHA-256 del contenido externo que el agente leyó previamente en la misma sesión (vector de procedencia).
5. Resultado numérico $r$ y modo $m$ del motor de inspección léxica/ML ($L_1$).
6. Registro firmado de la decisión de consentimiento humano (`ElicitResult` / `requestState`) en operaciones MRTR.
7. Firma criptográfica del bloque emitida por el módulo de seguridad del servidor.

### 4.2 Verificación de Integridad en Frío
Cualquier modificación, alteración de bytes o eliminación retroactiva de un registro en disco rompe la cadena de hashes de forma inmediata:
```bash
python scripts/ccr_store.py verify-chain
```
*Si la comprobación detecta una discrepancia en el bloque $K$, emite una alarma y retorna código de salida 1 indicando manipulación de evidencias.*
