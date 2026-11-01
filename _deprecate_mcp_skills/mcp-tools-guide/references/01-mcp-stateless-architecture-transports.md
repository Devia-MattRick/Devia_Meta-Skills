# 01 — Arquitectura del Protocolo MCP y Evolución hacia el Núcleo Stateless

> **Propósito:** Fuente de verdad única (SSOT) para la arquitectura de transporte, ciclo de vida de conexión y especificación base del Protocolo de Contexto de Modelo (MCP) en integraciones con sistemas CRM empresariales.

---

## 1. Definición y Rol del Protocolo MCP en Ecosistemas CRM

El **Protocolo de Contexto de Modelo (MCP - Model Context Protocol)**, originado por Anthropic y actualmente gobernado como estándar abierto bajo la *Agentic AI Foundation* de la Linux Foundation, constituye la capa de transporte e interoperabilidad estándar para conectar Modelos de Lenguaje de Gran Tamaño (LLMs) y agentes autónomos con sistemas empresariales externos.

Con un volumen de adopción que supera los quinientos millones de descargas mensuales en sus SDKs de primer nivel (TypeScript, Python, Go y C#) y más de mil millones de descargas acumuladas en Python y TypeScript, el protocolo opera como un puente universal basado en mensajes **JSON-RPC 2.0**.

### Axioma Arquitectónico Central
> **MCP no reemplaza a las APIs REST corporativas** (Salesforce, HubSpot, Microsoft Dynamics 365, o sistemas propietarios). MCP opera como una **capa de abstracción semántica** que invoca dichos endpoints REST/GraphQL en nombre del modelo de lenguaje y del usuario autenticado, traduciendo intenciones agénticas en operaciones seguras de red.

---

## 2. Transición Paradigmática: Del Modo Con Estado (Legacy) al Núcleo Stateless (2026-07-28)

### 2.1 El Problema del Estado en la Capa de Transporte (Especificación Legacy)
Desde su concepción inicial hasta la revisión `2025-11-25`, la ejecución de herramientas sobre transporte HTTP requería el establecimiento obligatorio de una sesión con estado a nivel de protocolo:
- Exigía una negociación previa obligatoria mediante el apretón de manos (`initialize` seguido de `notifications/initialized`).
- Requería intercambiar la cabecera `Mcp-Session-Id` en cada solicitud subsecuente.
- Forzaba a los balanceadores de carga a mantener enrutamiento persistente (*sticky sessions*) y a desplegar almacenes de sesión distribuidos (Redis/Memcached) para evitar caídas cuando los nodos escalaban horizontalmente o se reiniciaban.

### 2.2 La Revolución Stateless de la Especificación 2026-07-28
La revisión de la especificación `2026-07-28` introdujo la transformación más profunda en la historia del protocolo mediante seis Propuestas de Mejora de Especificación (**SEPs**), convirtiendo a MCP en un protocolo estrictamente **sin estado en su capa base (Stateless-First)**:

1. **Supresión del Handshake Inicial (SEP-2575):** Se elimina el ciclo obligatorio `initialize` / `notifications/initialized`. Cada solicitud HTTP POST es completamente autodescriptiva e independiente.
2. **Eliminación de la Cabecera `Mcp-Session-Id` (SEP-2567):** El transporte HTTP no almacena ni rastrea sesiones de conexión.
3. **Encapsulamiento en el Objeto `_meta`:** Los metadatos de protocolo viajan en cada mensaje individual:
   - `io.modelcontextprotocol/protocolVersion`: Versión del protocolo utilizada.
   - `io.modelcontextprotocol/clientCapabilities`: Capacidades activas del cliente.
   - `io.modelcontextprotocol/clientInfo`: Identidad y versión del cliente.
   - El servidor responde incluyendo `io.modelcontextprotocol/serverInfo` en el `_meta` del resultado.
   - En caso de discrepancia de versión, el servidor emite el error tipado `UnsupportedProtocolVersionError`.
4. **Descubrimiento Activo (`server/discover`):** Si un cliente requiere conocer las capacidades del servidor antes de emitir operaciones o verificar retrocompatibilidad en transportes locales, invoca explícitamente el método RPC `server/discover`.

---

## 3. Matriz Comparativa de Arquitectura de Protocolo

| Dimensión Arquitectónica | Especificación Legacy (`2025-03-26` / `2025-11-25`) | Especificación Stateless (`2026-07-28`) | Impacto Operativo en Integraciones CRM |
|:---|:---|:---|:---|
| **Negociación de Conexión** | Handshake obligatorio `initialize` / `initialized` al abrir sesión. | Sin handshake; metadatos enviados por petición en `_meta` y consulta vía `server/discover`. | Elimina latencia de conexión inicial y fallos por sockets caídos en invocaciones esporádicas. |
| **Gestión de Sesiones HTTP** | Basada en cabecera `Mcp-Session-Id` vinculada a memoria de nodo. | Sin estado en transporte (SEP-2567); estado de negocio delegado a *handles* explícitos. | Permite escalado horizontal puro tras balanceadores L7 sin *sticky routing*. |
| **Enrutamiento de Tráfico** | Requiere inspección profunda del cuerpo JSON-RPC para identificar la operación. | Cabeceras HTTP obligatorias `Mcp-Method` y `Mcp-Name` (SEP-2243). | Permite aplicar *rate-limiting* y reglas WAF por herramienta CRM sin deserializar el payload. |
| **Interacción Servidor-Cliente** | Peticiones iniciadas por el servidor sobre flujos SSE abiertos. | Solicitudes de Múltiples Viajes (MRTR, SEP-2322) mediante `InputRequiredResult`. | Garantiza confirmación humana transaccional sin mantener conexiones HTTP bloqueadas. |
| **Caché de Descubrimiento** | Listas dinámicas dependientes de la sesión activa y eventos SSE. | Atributos `ttlMs` y `cacheScope` en respuestas de listas y lecturas (SEP-2549). | Reduce drásticamente llamadas repetitivas a `tools/list` y ahorra ancho de banda en gateways. |
| **Resiliencia de Flujos SSE** | Reanudación mediante cabecera `Last-Event-ID` y reentrega de eventos. | Sin reanudación SSE; flujos rotos exigen reemisión con nuevo ID JSON-RPC (SEP-2575). | Obliga a diseñar herramientas de escritura CRM estrictamente idempotentes ante reintentos. |

---

## 4. Gestión del Estado de Negocio mediante Handles Explícitos

En flujos comerciales de CRM que abarcan múltiples turnos conversacionales —como cotizaciones complejas, validación de stock y emisión final de contratos—, el servidor MCP **nunca debe ocultar el estado en memoria volátil de proceso**.

### El Patrón de Handles de Negocio
1. La herramienta inicial (ej. `crm_create_quote_draft`) ejecuta la validación preliminar.
2. El servidor acuña un identificador o *handle* único (ej. `quote_draft_tk_984f1a2`) respaldado en almacenamiento compartido duradero (PostgreSQL / Redis).
3. El *handle* se retorna explícitamente en el `CallToolResult` para que el modelo de lenguaje lo preserve en su contexto y lo suministre como argumento obligatorio en las llamadas subsecuentes (ej. `crm_confirm_quote(quote_handle="quote_draft_tk_984f1a2")`).

> **Ventaja Forense:** Exponer el *handle* directamente al LLM permite al agente razonar sobre múltiples transacciones concurrentes de clientes sin colisiones ni contaminación cruzada de sesiones.

---

## 5. Enrutamiento L7 y Validación de Cabeceras HTTP (SEP-2243)

Bajo el transporte *Streamable HTTP*, el protocolo MCP exige que toda petición HTTP declare cabeceras que hagan transparente la operación para la infraestructura de red perimetral:

- `MCP-Protocol-Version`: Declara la versión normativa (ej. `2026-07-28`).
- `Mcp-Method`: Nombre del método RPC invocado (ej. `tools/call`, `tools/list`, `resources/read`).
- `Mcp-Name`: Nombre específico de la herramienta, recurso o prompt solicitado (ej. `crm_update_deal`).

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
    "arguments": {
      "opportunity_id": "0068d00000abc12",
      "stage": "Negotiation"
    }
  },
  "_meta": {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28"
  }
}
```

### Regla de Seguridad contra Request Smuggling
Los servidores MCP y Gateways **DEBEN validar la coherencia estricta** entre las cabeceras HTTP y el payload JSON-RPC:
$$\texttt{Header}(Mcp-Method) == \texttt{Body}(method) \quad \land \quad \texttt{Header}(Mcp-Name) == \texttt{Body}(params.name)$$
Si existe discrepancia, la petición debe ser rechazada inmediatamente con `HTTP 400 Bad Request` para neutralizar ataques de contrabando de peticiones o evasión de políticas de WAF.

---

## 6. Políticas de Almacenamiento en Caché y Notificaciones Asíncronas (SEP-2549)

Dado que las listas de herramientas y recursos ya no dependen de una sesión efímera, las respuestas a `tools/list`, `resources/list` y `prompts/list` incorporan campos de control de caché semántico:
- `ttlMs`: Tiempo de vida en milisegundos durante el cual el cliente o gateway puede cachear la definición.
- `cacheScope`: Alcance de la validez (`"public"` si es compartible entre usuarios con idénticos permisos, o `"user"` si está acotado al usuario del token).

### Notificaciones de Catálogo vía `subscriptions/listen`
Para informar sobre modificaciones dinámicas del catálogo (ej. adición de nuevos endpoints en el CRM):
- Se sustituye el antiguo endpoint HTTP GET por el método `subscriptions/listen`.
- El cliente abre un flujo POST de larga duración suscribiéndose a eventos específicos (`toolsListChanged`, `resourcesListChanged`).
- Cada notificación recibida viaja etiquetada con `io.modelcontextprotocol/subscriptionId`.
- Las notificaciones locales de progreso (`notifications/progress`) continúan fluyendo exclusivamente sobre la respuesta de la solicitud que las originó.

---

## 7. Extensión de Tareas Asíncronas (`io.modelcontextprotocol/tasks` - SEP-2663)

Para procesos batch de CRM que exceden los umbrales de latencia interactiva (exportación masiva de contactos, deduplicación de base de datos, sincronización de campañas):
- El manejo de tareas sale del núcleo del protocolo y opera como extensión oficial.
- **Métodos eliminados:** Se descartan `tasks/result` (bloqueante) y `tasks/list` (listado global innecesario).
- **Modelo normativo:**
  - `tasks/get`: Sondeo (*polling*) no bloqueante de estado (`pending`, `running`, `complete`, `failed`).
  - `tasks/update`: Modificación o cancelación de la tarea.
  - `tasks/input_response`: Retransmisión de entradas humanas si el estado de la tarea transiciona a `input_required` dentro de un flujo MRTR.
- **Invariante de Persistencia:** Los *handles* de tareas devueltos deben persistirse en bases de datos compartidas (PostgreSQL / Redis / Datastores distribuidos) para garantizar que cualquier réplica del clúster pueda responder al `tasks/get`.

---

## 8. Deprecaciones Estructurales Formales (SEP-2577)

Toda arquitectura moderna de integración CRM debe evitar estrictamente las tres capacidades deprecadas con ventana de retiro de doce meses:

1. **Roots (`roots/list`, `notifications/roots/list_changed`):**
   - *Razón:* Acoplamiento a sistemas de archivos locales inadecuado para servicios cloud.
   - *Sustitución:* Las rutas de almacenamiento, identificadores de tenant o URIs deben suministrarse como argumentos explícitos en herramientas, recursos o parámetros de inicialización del gateway.
2. **Sampling (`sampling/createMessage`):**
   - *Razón:* Riesgo de seguridad al permitir que el servidor delegue inferencia arbitraria de vuelta al cliente.
   - *Sustitución:* El backend del servidor MCP debe conectarse directamente con las APIs de los proveedores de LLM o implementar arquitecturas de doble modelo en el servidor.
3. **Logging Legacy (`logging/setLevel` y `notifications/message` descontrolado):**
   - *Razón:* Saturación de canales y falta de granularidad por petición.
   - *Sustitución:* `logging/setLevel` queda eliminado. El nivel de registro se solicita por mensaje en `_meta.io.modelcontextprotocol/logLevel`. La telemetría operativa se canaliza vía `stderr` (en `stdio`) o mediante canalizaciones nativas de OpenTelemetry (en HTTP).
