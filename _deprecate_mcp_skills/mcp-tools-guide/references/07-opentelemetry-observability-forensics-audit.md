# 07 — Observabilidad Distribuida, Convenciones OpenTelemetry y Auditoría Forense

> **Propósito:** Especificación de instrumentación para la propagación de contexto W3C, observabilidad de extremo a extremo bajo las Convenciones Semánticas GenAI de OpenTelemetry, redacción de PII y construcción de registros forenses inmutables encadenados criptográficamente.

---

## 1. La Problemática de la "Caja Negra" Agéntica

Sin una instrumentación profunda y correlacionada, una llamada a una herramienta MCP opera como una caja negra:
- Si una operación experimenta latencias elevadas o picos de costos por tokens, resulta imposible saber si el cuello de botella se originó en el razonamiento del LLM, en la capa de red del Gateway MCP o en una consulta lenta a la base de datos del CRM.
- Ante un incidente de inyección de prompts, resulta imposible reconstruir forensemente qué leyó el agente antes de tomar una decisión financiera o de mutación de datos.

---

## 2. Propagación de Contexto W3C (SEP-414)

La especificación `2026-07-28` estandariza formalmente la propagación de **W3C Trace Context** dentro del bloque `_meta` de cada mensaje JSON-RPC:
- `traceparent`: `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`
- `tracestate`: Información específica de proveedores (opcional).
- `baggage`: Metadatos contextuales (`tenant_id=t-1002,user_id=usr-849`).

```json
{
  "jsonrpc": "2.0",
  "id": "req-201",
  "method": "tools/call",
  "params": {
    "name": "crm.contacts.get",
    "arguments": { "contact_id": "0038d000009XYZ" }
  },
  "_meta": {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
    "baggage": "tenant_id=t-1002"
  }
}
```

### Viaje de la Traza Distribuida:
La traza se inicia en la interfaz del cliente agéntico (Web / Desktop / Claude), viaja a través del Gateway MCP, ingresa al Servidor MCP, y se proyecta en las cabeceras HTTP salientes (`traceparent`) hacia la API de Salesforce, HubSpot o almacenes de datos relacionales, ensamblando un **árbol de tramos (*span tree*) unificado** en backends OpenTelemetry (SigNoz, Datadog, Elastic APM, ClickHouse).

---

## 3. Convenciones Semánticas GenAI de OpenTelemetry (v1.44.0 / 1.42.0-dev)

Las convenciones semánticas para IA generativa estructuran la jerarquía de tramos respetando los estándares de estabilidad del consorcio:

```
  ┌────────────────────────────────────────────────────────────────────────┐
  │ SPAN RAÍZ: invoke_agent {gen_ai.agent.name} (gen_ai.operation="invoke")│
  │ • gen_ai.agent.id, gen_ai.conversation.id                             │
  └───────────────────────────────────┬────────────────────────────────────┘
                                      │
           ┌──────────────────────────┴──────────────────────────┐
           │                                                     │
           ▼                                                     ▼
┌─────────────────────────────────────┐       ┌─────────────────────────────────────┐
│ SPAN HIJO: chat {provider.name}     │       │ SPAN HIJO: tools/call {tool.name}   │
│ • gen_ai.operation.name = "chat"    │       │ • gen_ai.operation = "execute_tool" │
│ • gen_ai.provider.name = "anthropic"│       │ • gen_ai.tool.name = "crm_get_lead" │
│ • gen_ai.usage.input_tokens = 1420  │       │ • Span Link: from=output to=input   │
│ • gen_ai.usage.output_tokens = 280  │       │ • error.type, server.address        │
└─────────────────────────────────────┘       └─────────────────────────────────────┘
```

### Tabla de Atributos Normativos de OpenTelemetry

| Categoría de Telemetría | Nombre del Span | Atributos Clave de OpenTelemetry | Nivel de Estabilidad / Regla Forense |
|:---|:---|:---|:---|
| **Coordinación de Agente** | `invoke_agent {gen_ai.agent.name}` | `gen_ai.operation.name = "invoke_agent"`, `gen_ai.agent.id`, `gen_ai.agent.name`, `gen_ai.conversation.id`. | `Development`. Agrupa todos los turnos y llamadas a herramientas de una sesión completa. |
| **Inferencia de Modelo (LLM)** | `chat {gen_ai.provider.name}` | `gen_ai.operation.name = "chat"`, `gen_ai.provider.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`. | `Development`. Permite aislar costos y diferenciar tokens de razonamiento (`reasoning.output_tokens`). |
| **Ejecución de Herramienta MCP** | `tools/call {target}` (ej. `tools/call crm.contacts.get`) | `mcp.method.name = "tools/call"`, `gen_ai.operation.name = "execute_tool"`, `gen_ai.tool.name`, `gen_ai.tool.type = "function"`, `gen_ai.tool.call.id`. | `Development` (`error.type`, `server.address` y `server.port` son `Stable`). Debe envolver la operación lógica completa incluyendo reintentos. |
| **Captura de Payloads** | Eventos `gen_ai.content.*` o atributos `gen_ai.tool.call.*` | `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.tool.call.arguments`, `gen_ai.tool.call.result`. | **Estrictamente Opt-In**. Contiene PII del CRM y secretos; requiere redacción en colector perimetral. |

### Reglas de Estilo Críticas de OpenTelemetry:
1. **Sustitución de Atributo Obsoleto:** **PROHIBIDO** usar `gen_ai.system`. El atributo canónico consolidado es **`gen_ai.provider.name`** (`"anthropic"`, `"openai"`, `"google"`, etc.).
2. **Estructura de Array en Razones de Finalización:** `gen_ai.response.finish_reasons` es **siempre un arreglo de cadenas** (`["stop"]`, `["tool_use"]`) y nunca un escalar individual.
3. **Control de Bucles Descontrolados (*Runaway Loops*):** `gen_ai.conversation.id` debe propagarse inmutablemente en todos los tramos de la sesión para activar alarmas automáticas si el conteo de turnos consecutivos supera un umbral de seguridad (ej. >15 llamadas recursivas a tools sin respuesta al usuario).
4. **Span Links de Procedencia de Datos:** Cuando el resultado de una herramienta MCP se inyecta como entrada a un turno subsiguiente del LLM, se deben vincular los tramos hermanos mediante un Span Link con atributos:
   ```json
   { "from": "output", "to": "input" }
   ```

---

## 4. Redacción de Datos Sensibles en Telemetría (Privacidad y Compliance)

La captura de argumentos y resultados de herramientas (`gen_ai.tool.call.arguments` y `gen_ai.tool.call.result`) transporta directamente información confidencial de clientes (PII), teléfonos, números de tarjetas o secretos:

### Salvaguardas Mandatorias para Producción:
1. **Desactivado por Defecto:** La captura de payloads crudos debe estar apagada en producción (`OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false`).
2. **Redacción en el OpenTelemetry Collector:** Si se requiere activar la captura para auditoría temporal de un incidente, el flujo debe pasar por un procesador de redacción en el colector perimetral que anonimice correos, teléfonos y tarjetas de crédito mediante expresiones regulares antes de persistir en el backend.
3. **Aislamiento de Diagnóstico:** Cualquier sesión de captura de depuración profunda debe acotarse a un único servicio y a una ventana temporal máxima de 60 minutos con acceso restringido bajo autorización formal.

---

## 5. Registro Forense Inmutable Encadenado Criptográficamente (*Hash Chains*)

Para satisfacer normativas internacionales de gobernanza de inteligencia artificial (como la **EU AI Act**, GDPR y SOC 2 Type II), las organizaciones no pueden depender de bases de datos relacionales mutables para auditar las acciones de los agentes.

### Arquitectura de Cadena de Hashes (Append-Only)
Cada operación comercial ejecutada por un agente se registra como un bloque forense inmutable donde el hash criptográfico del registro $N$ incorpora de forma determinista el hash del registro anterior $N-1$:

```
┌─────────────────────────────────┐       ┌─────────────────────────────────┐
│           REGISTRO N-1          │       │            REGISTRO N           │
├─────────────────────────────────┤       ├─────────────────────────────────┤
│ ID: log_099                     │       │ ID: log_100                     │
│ Timestamp: 2026-10-14T10:00:00Z │       │ Timestamp: 2026-10-14T10:00:05Z │
│ User: rep_849 (Agent: SalesBot) │       │ User: rep_849 (Agent: SalesBot) │
│ Tool: crm.contacts.get          │       │ Tool: crm.deals.update_stage    │
│ PrevHash: 8f4a2c1...            │       │ PrevHash: e3b0c44298fc1c14...   │◄── Vinculación
│ RecordHash: e3b0c44298fc1c14... ├──────►│ RecordHash: a19d45e6b78c9012... │    Inquebrantable
└─────────────────────────────────┘       └─────────────────────────────────┘
```

### Contenido Mínimo Obligatorio del Bloque Forense:
- Marca temporal precisa en UTC e identificador de traza (`traceparent`).
- Identidad del usuario autenticado (`sub` del token OAuth 2.1) y del agente (`gen_ai.agent.id`).
- Nombre de la herramienta y hash SHA-256 de los argumentos canónicos de entrada.
- Hash SHA-256 del contenido que el agente leyó previamente en la misma sesión (vector de procedencia).
- Resultado numérico y modo de riesgo del motor de inspección léxica/ML ($L_1$).
- Registro firmado de la decisión de consentimiento humano (`ElicitResult`) en operaciones MRTR.
- Firma criptográfica del bloque emitida por el módulo de seguridad del servidor.

> **Propiedad Forense:** Si un atacante o empleado malintencionado modifica retroactivamente un registro de la base de datos para encubrir una acción fraudulenta del agente, la cadena de hashes se rompe en el registro $N$, permitiendo al equipo de seguridad detectar de inmediato cualquier alteración o borrado de evidencias.
