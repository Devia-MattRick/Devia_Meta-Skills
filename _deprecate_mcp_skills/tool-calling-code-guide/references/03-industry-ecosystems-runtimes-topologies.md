# Dimensión 03: Ecosistemas de la Industria, Runtimes y Topologías de Ejecución

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Analizar exhaustivamente las implementaciones industriales de Programmatic Tool Calling (Anthropic Claude, Cloudflare Dynamic Workers, OpenAI, Hugging Face smolagents, Amazon Bedrock) y formalizar la arquitectura de integración de 3 capas entre el Model Context Protocol (MCP) y los entornos de ejecución en Code Mode.

---

## 1. Anthropic Claude: Programmatic Tool Calling (PTC)

La arquitectura de Programmatic Tool Calling en Claude se fundamenta en la interoperabilidad coordinada entre el motor de inferencia autorregresiva y un contenedor de ejecución de código Python gestionado.

### 1.1 Declaración de Esquema y Directiva `allowed_callers`

La activación del mecanismo exige:
1. Declarar la herramienta especializada de ejecución `code_execution` (en versiones canónicas como `code_execution_20260120`).
2. Incluir el campo directivo `allowed_callers` dentro de las definiciones de herramientas de negocio. Cuando una herramienta especifica `allowed_callers: ["code_execution_20260120"]`, el modelo recibe la instrucción estricta de acceder a ella únicamente a través de código generado:

```json
{
  "tools": [
    {
      "type": "code_execution_20260120",
      "name": "code_execution"
    },
    {
      "name": "query_database",
      "description": "Ejecuta una consulta SQL y retorna las filas resultantes en JSON. Parsear con json.loads().",
      "input_schema": {
        "type": "object",
        "properties": {
          "sql": { "type": "string" }
        },
        "required": ["sql"]
      },
      "allowed_callers": ["code_execution_20260120"]
    }
  ]
}
```

### 1.2 Máquina de Estados y Ciclo de Señalización

El flujo de ejecución en Anthropic opera mediante una máquina de estados coordinada por identificadores de llamada:

```
[Claude LLM] ──(1) Genera server_tool_use──► [Contenedor Python]
                                                     │
                                                     ▼ Evalúa código
                                           rows = json.loads(await query_database(...))
                                                     │
                                                     ▼ Suspende hilo
[Claude API] ◄──(2) Emite tool_use con caller────────┘
  │                 (contiene tool_id)
  ▼
[Host del Usuario] Resuelve query_database contra la BD local
  │
  ▼ (3) Envía tool_result + container_id
[Contenedor Python] Reanuda script suspendido sin remuestrear al LLM
  │
  ▼ Genera salida a stdout
[Claude LLM] ◄──(4) Recibe code_execution_tool_result (Deducción final)
```

1. **Bloque `server_tool_use`:** Claude emite un bloque que transporta el código de orquestación en Python:
   ```python
   import json
   rows = json.loads(await query_database({"sql": "SELECT id, revenue FROM clients WHERE q = 'Q3'"}))
   top_clients = sorted(rows, key=lambda x: x["revenue"], reverse=True)[:5]
   print(f"Top 5: {top_clients}")
   ```
2. **Suspensión de Hilo y Señalización:** Al evaluar la llamada asíncrona `await query_database(...)`, el intérprete suspende su hilo de procesamiento. La API emite una respuesta pausada con un bloque `tool_use` complementado con un objeto `caller` que contiene el `tool_id` asociando la invocación al script activo.
3. **Resolución y Reanudación:** La infraestructura del usuario resuelve la consulta y remite el resultado a la API utilizando bloques `tool_result` y adjuntando el identificador obligatorio del contenedor (`container_id`).
4. **Inyección en Memoria:** El runtime inyecta la carga útil directamente en la memoria del script suspendido y continúa la ejecución sin remuestrear al LLM.
5. **Consolidación en `stdout`:** Al finalizar el script, la salida escrita a `stdout` se encapsula en un bloque `code_execution_tool_result`, convirtiéndose en el único fragmento de información que ingresa a la ventana de atención de Claude para producir la respuesta final.

### 1.3 Restricciones Técnicas del Runtime de Anthropic

- **Timeout de Herramienta Externa:** El contenedor finaliza con error de tiempo de espera (`TimeoutError`) si la herramienta externa tarda más de **4 minutos** en responder.
- **Recolección de Inactivos:** Los contenedores inactivos se recolectan automáticamente tras **5 minutos** sin interacción.
- **Ventana Máxima de Retención:** Los contenedores no pueden retenerse por más de **30 días**.
- **Regla Estricta de Formato:** El protocolo rechaza mensajes de usuario que contengan bloques de texto junto a los resultados de herramientas pendientes; exige estrictamente texto puro dentro del bloque `tool_result`.

---

## 2. Cloudflare: Patrones de Code Mode sobre Aisladores V8

Cloudflare aborda la sobrecarga de contexto mediante el desacoplamiento de catálogos masivos ejecutados en entornos V8 aislados (*Workers Dynamic Isolates*) dentro del SDK de agentes y sus servidores MCP. La plataforma establece dos patrones de diseño en servidor:

### 2.1 Patrón Single Code Tool (Escala Moderada)

El servidor sustituye la publicación atomizada de cada función por una única herramienta denominada `code`.
- En la descripción de esta herramienta se adjuntan definiciones de tipo TypeScript generadas dinámicamente que modelan el espacio de nombres de las funciones subyacentes (`codemode.*`).
- El LLM emite funciones JavaScript autoejecutables que operan contra esa interfaz tipada.
- El código corre en un Worker aislado donde las llamadas a métodos del espacio de nombres se redirigen internamente a los controladores del host.

### 2.2 Patrón Search and Execute (APIs Hiper-Escaladas)

Diseñado específicamente para APIs hiper-escaladas (como la especificación OpenAPI de Cloudflare con más de 2.500 endpoints). El servidor MCP publica exactamente dos herramientas operativas cuyo costo conjunto permanece fijado en **~1.000 tokens de contexto**:

```typescript
// Implementación conceptual del patrón Search and Execute
import { DynamicWorkerExecutor } from "@cloudflare/codemode";
import { openApiMcpServer } from "@cloudflare/codemode/mcp";

const server = openApiMcpServer({
  spec: fullOpenApiSpecification,
  executor: new DynamicWorkerExecutor({ loader: env.LOADER }),
  name: "enterprise-api",
  version: "1.0.0",
  request: async (options) => {
    // El host gestiona la autenticación de forma segura fuera del sandbox
    return await fetch(`https://api.internal.net${options.path}`, {
      method: options.method,
      headers: { "Authorization": `Bearer ${internalSecretToken}` },
      body: JSON.stringify(options.body)
    });
  }
});
```

- **Fase 1 (`search`):** El agente invoca `search` pasando una función que consulta el objeto OpenAPI pre-resoluto en memoria mediante `await codemode.spec()`. El script filtra rutas por cadenas clave y devuelve únicamente las definiciones y parámetros indispensables.
- **Fase 2 (`execute`):** El agente invoca `execute`, suministrando un script que utiliza `await codemode.request({ method, path, query, body })` para realizar transacciones directas, paginación y transformaciones complejas dentro del Worker.
- **Gobernanza de Secretos:** Las credenciales maestras nunca entran al sandbox.
- **Límite de Truncamiento Automático:** Las respuestas devueltas al cliente MCP están protegidas por un límite de truncamiento automático situado en **~6.000 tokens**.

---

## 3. Paradigmas Convergentes en la Industria

### 3.1 OpenAI: Responses API y V8 Efímeros con Fingerprints

La Responses API de OpenAI incorpora Programmatic Tool Calling ejecutando JavaScript con soporte para `top-level await` sobre entornos V8 efímeros creados de forma limpia para cada ejecución:
- **Aislamiento Estricto:** A diferencia de los contenedores persistentes de Anthropic, OpenAI aísla cada ejecución de manera estricta y sin estado persistente entre programas.
- **Fingerprints Criptográficos:** Emplea huellas criptográficas opacas (*fingerprints*) para reanudar la ejecución de forma determinista cuando una herramienta subordinada resuelve su resultado.

### 3.2 Hugging Face: `smolagents` (`ToolCallingAgent` vs. `CodeAgent`)

El ecosistema open-source formaliza esta divergencia en la biblioteca `smolagents` a través de dos clases especializadas:
- **`ToolCallingAgent`:** Opera bajo el patrón tradicional estructurado en JSON.
- **`CodeAgent`:** Formula las acciones del agente directamente como bloques ejecutables de Python. Puede configurarse para operar sobre un evaluador AST local o delegar la ejecución a micro-contenedores gestionados como E2B, Modal o Docker.

### 3.3 Amazon Bedrock: Arquitectura de Doble Proceso sobre Amazon ECS

Las arquitecturas de referencia en Amazon Bedrock implementan Programmatic Tool Calling sobre Amazon ECS mediante un diseño de doble proceso:
- Un orquestador central gestiona contenedores Docker aislados que interactúan a través de los flujos del sistema operativo (`stdin`, `stderr`).
- Emplea marcadores de límite de protocolo específicos:
  - `__PTC_TOOL_CALL__`: Delimita la emisión de una llamada hacia una herramienta subordinada.
  - `__PTC_OUTPUT__`: Delimita la inyección de la respuesta devuelta por la herramienta.
- Sincroniza la llamada y respuesta de herramientas sin exponer el contexto del LLM a cargas útiles no reducidas.

---

## 4. Integración de Servidores MCP en Entornos Code Mode

La afirmación de que *"MCP no ha muerto"* responde a una separación formal entre el protocolo de interoperabilidad y la superficie cognitiva del modelo de lenguaje:
- **MCP permanece como el SPI (Service Provider Interface) estándar:** Preserva sus especificaciones de transporte (`stdio`, `Stream-based HTTP/SSE`), negociación de capacidades y esquemas de autenticación federada.
- **Evolución en Code Mode:** El cliente MCP ya no transforma cada definición de herramienta en esquemas de Tool Calling para el prompt, sino que compila dichas capacidades en un SDK procedural fuertemente tipado dentro del runtime de ejecución.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   ARQUITECTURA DE INTEGRACIÓN MCP EN CODE MODE         │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    1. Introspección JIT            │ tools/list
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Servidor MCP Remoto / Local (Transición de esquemas JSON a .d.ts)      │
│  Sintetiza definiciones en memoria: namespace github { ... }           │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    2. Inyección de Proxies         │ globalThis.github = new Proxy(...)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Sandbox de Ejecución (V8 Isolate / Wasm)                               │
│  El script ejecuta: await github.get_pull_request({ id: 42 })           │
│  Proxy intercepta llamada y emite RPC local al host                    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    3. Despacho y Cruce Frontera    │ RPC interno (Workers RPC / IPC)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ Gateway / Host Anfitrión                                               │
│  Traduce RPC a JSON-RPC tools/call formal hacia el servidor MCP        │
│  Respuesta vuelve a la memoria del script sin tocar el contexto LLM    │
└────────────────────────────────────────────────────────────────────────┘
```

### 4.1 Capa 1: Introspección y Compilación Tipada JIT
Durante el protocolo de inicio, el arnés de Code Mode consume el endpoint `tools/list` del servidor MCP. A partir de los esquemas JSON-RPC obtenidos, sintetiza un archivo de definiciones de TypeScript (`.d.ts`) en memoria. Cada herramienta registrada en el servidor se convierte en una función asíncrona fuertemente tipada dentro de un espacio de nombres representativo:
```typescript
namespace github {
  export function create_issue(params: { title: string; body?: string }): Promise<Issue>;
  export function get_pull_request(params: { id: number }): Promise<PullRequest>;
}
```

### 4.2 Capa 2: Aislamiento y Enlace por Proxies Dinámicos
El código ejecutado dentro del sandbox no posee acceso directo a canales IPC de bajo nivel, sockets TCP ni descriptores de archivo `stdio` del host por restricciones de seguridad. En su lugar, el runtime inyecta objetos `Proxy` en el entorno global del sandbox (como `globalThis.github` o `codemode.connector`).

### 4.3 Capa 3: Despacho y Cruce de Fronteras
Cuando el script ejecuta una instrucción como `await github.get_pull_request({ id: 42 })`:
1. El `Proxy` intercepta el método y sus argumentos.
2. Los serializa a través del protocolo RPC interno del sandbox (como Workers RPC o canales IPC en memoria) y los transmite al host anfitrión.
3. El anfitrión traduce la petición en una llamada formal JSON-RPC (`tools/call`) dirigida al proceso del servidor MCP subyacente.
4. Devuelve la respuesta deserializada a la memoria del script sin reinyectarla en el contexto del modelo.
