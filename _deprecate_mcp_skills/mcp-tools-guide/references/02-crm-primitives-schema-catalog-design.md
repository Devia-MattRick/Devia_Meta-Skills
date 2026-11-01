# 02 — Ingeniería de Primitivas, Diseño de Esquemas y Gobernanza de Catálogo CRM

> **Propósito:** Definir los estándares canónicos para la selección de primitivas MCP, diseño estricto de esquemas de entrada/salida (JSON Schema 2020-12), preservación del presupuesto de tokens y arquitectura de manejo de errores en servidores MCP para CRM.

---

## 1. Delimitación Semántica de Primitivas MCP

Uno de los errores más graves al construir integraciones MCP consiste en modelar cada interacción como una `Tool`, ignorando la división funcional que establece la especificación.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        PRIMITIVAS MCP CANÓNICAS                        │
├─────────────────┬──────────────────┬───────────────────────────────────┤
│ Primitiva       │ Controlada por   │ Naturaleza y Efecto               │
├─────────────────┼──────────────────┼───────────────────────────────────┤
│ Tools           │ El Modelo (LLM)  │ Invocación activa, muta estado    │
│ Resources       │ La Aplicación    │ Lectura pasiva vía URI, cacheable │
│ Prompts         │ El Usuario       │ Plantillas parametrizadas (/cmd)  │
│ Elicitation     │ El Servidor/User │ Confirmación humana en vuelo      │
└─────────────────┴──────────────────┴───────────────────────────────────┘
```

### Tabla de Responsabilidades en Integraciones CRM

| Primitiva MCP | Entidad Controladora | Naturaleza Operativa | Caso de Uso Canónico en Sistemas CRM / ERP Empresariales |
|:---|:---|:---|:---|
| **Tools** (`tools/list`, `tools/call`) | El Modelo (LLM) | Ejecución activa de funciones con validación JSON Schema; puede leer, calcular o mutar estado externo. | `crm_search_leads`, `crm_create_deal`, `crm_log_call_activity`, `crm_update_contact`. |
| **Resources** (`resources/list`, `resources/read`) | La Aplicación Cliente | Contexto de solo lectura identificado por un URI predecible; carga perezosa (*lazy-loading*) sin efectos secundarios. | `crm://accounts/{id}/summary`, `crm://playbooks/discount_policy`, `crm://catalogs/pricing_matrix`. |
| **Prompts** (`prompts/list`, `prompts/get`) | El Usuario Final | Plantillas estructuradas y versionadas invocadas explícitamente mediante comandos de barra (`/`). | `/preparar_reunion_comercial {account_id}`, `/auditar_pipeline_ventas {quarter}`. |
| **Elicitation** (`elicitation/create` vía MRTR) | El Usuario Final (a petición del Servidor) | Solicitud estructurada en mitad de una petición (`InputRequiredResult`) para confirmar acciones o recabar datos faltantes. | Solicitar aprobación de un gerente antes de aplicar un descuento >15% en una oportunidad comercial. |

### Patrón de Enlaces y Recursos Incrustados (*Resource Links*)
Cuando una herramienta genera un volumen masivo de datos (por ejemplo, el historial de facturas o notas acumuladas de una cuenta de 5 años):
- **PROHIBIDO:** Volcar megabytes de texto plano crudo dentro del `content` de texto de `CallToolResult`, saturando la ventana de contexto del LLM.
- **PATRÓN CANÓNICO:** Devolver un resumen estructurado acompañado de un *Resource Link* o *Embedded Resource* (`resource://crm/accounts/{id}/contracts_archive`). El cliente o el modelo pueden consultar dicho URI de forma granular bajo demanda.

---

## 2. Presupuesto de Tokens y Mitigación de la Sobrecarga de Catálogo

### 2.1 El Antipadrón del "OpenAPI Dump"
Convertir de forma ciega y automática una especificación OpenAPI de un CRM (que comúnmente contiene entre 300 y 600 endpoints) en herramientas MCP individuales desencadena dos fallos fatales:

1. **Agotamiento de Ventana de Contexto y Pérdida de Inteligencia:**
   - La definición de cada herramienta (`name`, `description`, `inputSchema`, `outputSchema`) se inyecta en el contexto del modelo en **cada turno de conversación**.
   - 300 herramientas consumen fácilmente entre 15,000 y 35,000 tokens de entrada antes de que el usuario formule su pregunta.
   - Aumenta drásticamente la latencia hasta el primer token (*TTFT*), dispara los costos de inferencia y degrada la capacidad del LLM para seleccionar la función adecuada (*Tool Selection Confusion*).
2. **Bloqueo por Límite Duro de Clientes (Hard Cap de 128 Tools):**
   - Diversos clientes MCP empresariales aplican restricciones severas al catálogo total.
   - **Visual Studio Code aplica un límite estricto de 128 herramientas por solicitud** sumando todos los servidores MCP activos simultáneamente. Un catálogo CRM no curado causa el fallo inmediato de conexión en VS Code.

### 2.2 Estrategia de Consolidación y Diseño Atómico
En lugar de fragmentar operaciones CRUD en herramientas microscópicas:

```
❌ ANTIPATRÓN FRAGMENTADO (5 Tools):
   - crm_get_contact_by_id
   - crm_get_contact_by_email
   - crm_get_contact_by_phone
   - crm_get_contact_custom_fields
   - crm_get_contact_owner

✅ PATRÓN CONSOLIDADO CANÓNICO (1 Tool Atómica):
   - crm_lookup_contact(
       filter: { id?: string, email?: string, phone?: string },
       fields?: string[],
       include_custom?: boolean
     )
```

### 2.3 Paginación por Cursores y Filtrado Dinámico de Catálogo
- **Paginación en `tools/list`:** Para catálogos legítimamente extensos, el servidor debe implementar paginación basada en cursores opacos (`cursor` en la solicitud, `nextCursor` en la respuesta).
- **Filtrado Dinámico basado en Scopes OAuth:** Al operar bajo el modelo *stateless*, cada petición HTTP incluye el token de autorización. El servidor MCP debe inspeccionar los permisos del usuario activo y filtrar la respuesta de `tools/list` para exponer **únicamente las herramientas autorizadas para su rol**, ocultando herramientas administrativas o de exportación masiva a usuarios sin privilegios.

---

## 3. Normativa Estricta de Esquemas: JSON Schema 2020-12 y Extensiones

### 3.1 Reglas de Nomenclatura de Herramientas
Todo identificador de herramienta (`name`) debe satisfacer de forma estricta:
- **Longitud:** Entre 1 y 128 caracteres inclusive.
- **Juego de Caracteres Permitido:** Exclusivamente ASCII alfanumérico (`A-Z`, `a-z`, `0-9`), guion bajo (`_`), guion medio (`-`) y punto (`.`).
- **Sensibilidad:** Sensible a mayúsculas y minúsculas (*case-sensitive*).
- **Prohibiciones Absolutas:** Espacios, caracteres Unicode especiales, comas, barras o signos de puntuación no autorizados.
- **Expresión Regular Canónica:** `^[a-zA-Z0-9_.-]{1,128}$`

### 3.2 Estándar JSON Schema 2020-12
- Por defecto rige **JSON Schema 2020-12** (se admite `draft-07` únicamente si se declara `$schema`).
- El `inputSchema` debe ser un objeto JSON Schema válido y **NUNCA `null`**.
- **Herramientas sin Parámetros:** Deben declarar obligatoriamente:
  ```json
  {
    "type": "object",
    "additionalProperties": false
  }
  ```
  *Razón:* Si se declara `{ "type": "object" }` abierto, el modelo de lenguaje puede alucinar parámetros inexistentes que pasarán la validación del esquema.

### 3.3 Reglas Normativas para la Extensión `x-mcp-header`
Cuando un parámetro del `inputSchema` se proyecta directamente a una cabecera HTTP hacia el CRM mediante `x-mcp-header`, la especificación exige tres salvaguardas:
1. **Inyección CRLF:** El valor procesado no debe contener caracteres de control (`\r`, `\n`, `\x00`).
2. **Unicidad:** Cada declaración `x-mcp-header` debe ser única sin distinción de mayúsculas/minúsculas dentro de todo el esquema.
3. **Restricción de Tipo Primitivo Exacto:** Solo se permite mapear parámetros de tipo `integer`, `string` o `boolean`. **Queda estrictamente prohibido el tipo `number` (punto flotante)** para evitar ambigüedades en la serialización de cabeceras.

### 3.4 Esquema de Salida (`outputSchema`) y Anotaciones
- **`outputSchema`:** Permite tipar contractualmente el objeto devuelto por la herramienta, permitiendo al cliente validar la integridad de la respuesta y facilitando que el LLM extraiga campos específicos sin alucinaciones de formato.
- **Anotaciones de Comportamiento (`annotations`):** Metadatos como `"readOnly": true` o `"destructive": true` pueden incluirse, pero la especificación advierte:
  > **Principio de Desconfianza:** Los clientes deben tratar las anotaciones de comportamiento como **no confiables** a menos que provengan de un servidor corporativo explícitamente verificado.

---

## 4. Arquitectura Dual de Manejo de Errores

El protocolo MCP establece una frontera inquebrantable entre fallos de protocolo y fallos de ejecución de negocio.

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
   │ Aborta la conexión RPC      │             │   text: "Mensaje limpio..." │
   └─────────────────────────────┘              │ }]                          │
                                                │ El LLM puede autorrecuperar │
                                                └─────────────────────────────┘
```

### 4.1 Errores de Protocolo (JSON-RPC Standard Errors)
Se reservan exclusivamente para transgresiones de la capa de comunicación y serialización:
- Herramienta inexistente (`code: -32602`, `"Unknown tool"`).
- Petición malformada que viola el esquema de `CallToolRequest`.
- Incoherencia entre la cabecera `Mcp-Name` y el cuerpo JSON-RPC.
- Interrumpe el ciclo de ejecución de la llamada a nivel de cliente.

### 4.2 Errores de Ejecución de Negocio (`isError: true` en `CallToolResult`)
Cuando la llamada es sintácticamente válida pero la operación en el CRM falla por causas de negocio:
- Límite de tasa (*Rate Limit*) alcanzado en el CRM aguas abajo (HTTP 429).
- Registro bloqueado por flujo de aprobación activo en Salesforce.
- Identificador de cliente no encontrado en la base de datos comercial.
- Violación de validación de formato (ej. teléfono o código postal inválido).

**Comportamiento Obligatorio:**
El servidor debe responder con un resultado JSON-RPC **exitoso** (`result`) que contenga:
```json
{
  "jsonrpc": "2.0",
  "id": "req-102",
  "result": {
    "isError": true,
    "content": [
      {
        "type": "text",
        "text": "Error operativo en CRM: La oportunidad '0068d000' requiere aprobación de gerencia para modificar la etapa. Solicite autorización antes de reintentar."
      }
    ]
  }
}
```
*Efecto Sistémico:* El LLM recibe la causa del fallo en su flujo de razonamiento y puede autocorregirse (reintentar con otros parámetros, formular una pregunta al usuario o aplicar un retroceso programado) sin que la aplicación anfitriona sufra un colapso por excepción no capturada.

### 4.3 Principio Forense de Sanitización de Errores (Anti-Information Leakage)
> **PROHIBICIÓN ABSOLUTA:** Queda estrictamente prohibido exponer trazas de pila (*stack traces*), volcados de excepciones crudas de bases de datos (SQLERRM, errores SOQL/OData), nombres de tablas internas o tokens de autenticación en las respuestas de error hacia el cliente MCP.

- Toda excepción interna no controlada debe ser capturada por un manejador global del servidor.
- El servidor emite al cliente un mensaje genérico acompañado de un código de correlación unívoco (`incident_id` / `trace_id`).
- El detalle técnico completo debe persistirse exclusivamente en los registros de auditoría y observabilidad internos con nivel de severidad `ERROR`.
