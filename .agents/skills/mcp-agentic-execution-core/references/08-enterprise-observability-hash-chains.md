# Dimensión 08: Observabilidad Distribuida OpenTelemetry (v1.44.0) y Cadenas Forenses Inmutables (Hash Chains)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core` (v3.2.0).  
> **Propósito:** Definir los requisitos de instrumentación distribuida para la propagación de contexto W3C (`traceparent`), observabilidad unificada bajo las Convenciones Semánticas GenAI de OpenTelemetry y la persistencia de registros de auditoría inmutables encadenados criptográficamente (*Hash Chains*) para cumplimiento regulatorio (EU AI Act, SOC 2 Type II).

---

## 1. La Problemática de la "Caja Negra" Agéntica

En sistemas agénticos con múltiples turnos de inferencia y herramientas desacopladas:
- Sin correlación de trazas, resulta imposible discernir si un cuello de botella proviene del proveedor de LLM, de la latencia de red del Gateway o de un endpoint externo.
- Ante un incidente de seguridad o inyección indirecta de prompts, es indispensable reconstruir de forma concluyente qué leyó el agente antes de autorizar o ejecutar una mutación.

---

## 2. Propagación de Contexto W3C Trace Context (SEP-414)

El estándar MCP Core `2026-07-28` estandariza formalmente la propagación de **W3C Trace Context** dentro del bloque `_meta` de cada mensaje JSON-RPC:
- `traceparent`: `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`
- `tracestate`: Información específica de proveedores (opcional).

```json
{
  "jsonrpc": "2.0",
  "id": "req-201",
  "method": "tools/call",
  "params": {
    "name": "database.query",
    "arguments": { "sql": "SELECT id, balance FROM accounts WHERE user_id = 'usr_99'" }
  },
  "_meta": {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
  }
}
```

La traza se inicia en el cliente agéntico, fluye por el Gateway y se propaga en las cabeceras HTTP hacia las APIs externas, construyendo un árbol unificado de tramos (*spans*).

---

## 3. Convenciones Semánticas OpenTelemetry GenAI (v1.44.0)

La jerarquía de tramos respeta los lineamientos del consorcio:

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
│ • gen_ai.provider.name = "anthropic"│       │ • gen_ai.tool.name = "db_query"     │
│ • gen_ai.usage.input_tokens = 1420  │       │ • Span Link: from=output to=input   │
│ • gen_ai.usage.output_tokens = 280  │       │ • error.type, server.address        │
└─────────────────────────────────────┘       └─────────────────────────────────────┘
```

### Reglas Normativas OTel:
1. **Atributo de Proveedor Canónico:** Usar siempre `gen_ai.provider.name` (nunca el obsoleto `gen_ai.system`).
2. **Span Links de Procedencia:** Cuando el resultado de una herramienta MCP se reinyecta como observación a un paso subsiguiente del LLM, se vinculan los tramos hermanos mediante un Span Link con atributos:
   ```json
   { "from": "output", "to": "input" }
   ```
3. **Privacidad por Defecto:** La captura de argumentos crudos (`gen_ai.tool.call.arguments`) es estrictamente *opt-in* y debe pasar por redacción de datos sensibles (PII).

---

## 4. Cadena Forense Inmutable Encadenada Criptográficamente (*Hash Chains*)

Para garantizar no-repudio y admisibilidad forense ante auditorías legales (EU AI Act, SOC 2):

### 4.1 Arquitectura Append-Only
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

### 4.2 Verificación de Integridad en Frío
Cualquier modificación, alteración de bytes o eliminación retroactiva de un registro en disco rompe la cadena de hashes de forma inmediata:
```bash
python scripts/ccr_store.py verify-chain
```
*Si la comprobación detecta una discrepancia en el bloque $K$, emite una alarma y retorna código de salida 1 indicando manipulación de evidencias.*
