# Dimensión 12: Anatomía de Implementación Multi-Stack, Dependencia Cloudflare y Ecosistema de Alternativas (2026)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.7.0).  
> **Propósito:** Proveer la **anatomía universal en 6 capas** para implementar Code Mode en producción, las **tres rutas completas de implementación con código de referencia** (**Ruta A:** Cloudflare Workers `@cloudflare/codemode`; **Ruta B:** Node.js/TypeScript con Vercel AI SDK, TanStack AI o QuickJS WASM; **Ruta C:** Python con FastMCP 3.1+ y Pydantic Monty), el **análisis de dependencia/lock-in frente a Cloudflare** (costos, límites de plataforma y mapa de portabilidad) y la **matriz comparativa y de decisión del ecosistema independiente 2026**.

---

## 1. Anatomía Universal de una Implementación de Code Mode (6 Capas)

Cualquier implementación sólida —sobre Cloudflare Workers, Node.js/TypeScript o Python— se compone de seis capas secuenciales:

1. **Generación de *stubs* y sanitización de identificadores:** Al conectarse a servidores MCP (`tools/list`) o ingerir una especificación OpenAPI 3.x (resolviendo referencias `$ref` en memoria del host), un generador convierte `inputSchema` y `outputSchema` en firmas tipadas TypeScript o Python con comentarios de documentación. Los nombres incompatibles se sanitizan (`list-pull.requests` → `list_pull_requests`, `3d-render` → `_3d_render`, palabras reservadas como `delete` → `delete_`), fallando explícitamente ante colisiones.
2. **Superficie de descubrimiento y herramienta externa:** Se expone al modelo la herramienta de ejecución (junto a herramientas o métodos internos de búsqueda/descripción si el catálogo es grande), manteniendo estable la definición externa para proteger el *prompt caching*.
3. **Normalización y verificación previa (*pre-flight*):** El host limpia bloques Markdown, envuelve expresiones sueltas dentro de una función asíncrona ejecutable mediante análisis AST (como `normalizeCode` con `acorn`) y, de ser posible, ejecuta un chequeo de tipos previo (como `ty` en Pydantic Monty o `tsc` en `pctx`) para rechazar errores de tipado antes de disparar cualquier herramienta real.
4. **Sandbox desechable y puente Proxy/RPC:** Se instancia un entorno aislado por corrida sin red, sin sistema de archivos ni variables de entorno. Un objeto `Proxy` global por espacio de nombres (`codemode`, `github`, `stripe`) intercepta cada llamada, serializa los argumentos en JSON y los despacha al host vía RPC, mensajes entre hilos o suspensión de intérprete.
5. **Broker de autorización, credenciales y estado durable:** El host recibe cada invocación, verifica identidad OAuth/token, valida políticas de riesgo y permisos por llamada, inyecta credenciales en la petición saliente y —si aplica— pausa la ejecución persistiendo el log de *replay* o el *snapshot* de la VM hasta recibir aprobación humana.
6. **Captura de salida, truncado y telemetría:** El host recoge el valor de retorno JSON serializable y los registros de consola, trunca respuestas sobredimensionadas (p. ej., a ~6.000 tokens con marcador explícito de corte), impone *timeouts* estrictos y emite trazas OpenTelemetry y registros de auditoría.

---

## 2. Separación entre el Patrón Abierto y la Pila de Cloudflare

Cloudflare acuñó el término e impulsó `@cloudflare/codemode` bajo licencia MIT, pero **Code Mode no es propiedad de Cloudflare ni introduce modificaciones propietarias sobre MCP**: sobre el cable sigue hablando JSON-RPC 2.0 estándar sobre `stdio` o Streamable HTTP (`tools/list`, `tools/call`, OAuth 2.1). Incluso al usar `@cloudflare/codemode` (v0.5.6), la dependencia varía radicalmente según la capa elegida:

| Componente o Paquete de Cloudflare | Licencia / Modelo | Dependencia de Infraestructura Cloudflare | Portabilidad fuera de Cloudflare |
| :--- | :--- | :--- | :--- |
| **Núcleo `@cloudflare/codemode`** (`normalizeCode`, `sanitizeToolName`, `generateTypesFromJsonSchema`, `Executor`) | MIT, sin *peer dependencies* | **Ninguna.** Corre en cualquier entorno JS/TS. | **Alta.** Puede usarse con ejecutores propios (QuickJS, Deno, Node, contenedores). |
| **Adaptadores `/ai`, `/tanstack-ai` y `/mcp`** (`createCodeTool`, `codeMcpServer`, `openApiMcpServer`) | MIT (requieren *peer deps* de AI SDK, TanStack AI o MCP SDK + Zod) | **Ninguna obligatoria.** Aceptan cualquier `Executor` por inyección. | **Alta.** Proyectos externos como `node-code-mode` los usan con ejecutores ajenos a Workers. |
| **`@cloudflare/codemode/browser`** (`createBrowserCodeTool`, `IframeSandboxExecutor`) | MIT, sin *peer dependencies* | **Ninguna.** Ejecuta el código en un `iframe` aislado del navegador. | **Total** en clientes web (los bucles síncronos infinitos bloquean el *event loop* del navegador). |
| **`DynamicWorkerExecutor`** (binding `worker_loaders` / `env.LOADER`) | Paquete MIT; runtime gestionado en Cloudflare Workers | **Total en producción.** Exige plan Workers Paid (\$5 USD/mes mínimo). En local usa `wrangler dev` (`workerd`). | **Muy baja.** Sustituible únicamente reemplazando la implementación de `Executor`. |
| **`createCodemodeRuntime()` y `CodemodeRuntime`** (aprobaciones durables, *replay*, *rollback*, *snippets*) | Paquete MIT; requiere `DurableObjectState` (`ctx`) y plugin `@cloudflare/codemode/vite` | **Alta.** Depende de *facets* y almacenamiento SQLite de Durable Objects. | **Muy baja** (autoalojable solo en `workerd` experimental, no endurecido). |
| **Cloudflare MCP Server Portals y WriteGuard** | SaaS propietario en Zero Trust / Access (gratis hasta 50 usuarios; \$7/usuario/mes; hasta 80 servidores HTTP remotos por portal) | **Total.** Requiere dominio activo en Cloudflare e IdP en Zero Trust; sin opción *self-hosted* documentada. | **Nula.** Reemplazable por gateways alternativos (Speakeasy, Metorial, IBM Context Forge). |

### 2.1 Restricciones Técnicas y Costos de Plataforma en Cloudflare (Noviembre 2026)
1. **Modelo de Costos y Cuotas:** Dynamic Workers exige **Workers Paid (\$5 USD/mes)**, que incluye 10M solicitudes/mes (\$0,30/M extra), 30M CPU-ms (\$0,02/M extra) y 1.000 Dynamic Workers únicos/mes; cada Dynamic Worker único adicional tiene tarifa publicada de **\$0,002/día** (exonerada temporalmente durante la beta abierta desde marzo 2026, sin fecha comprometida de GA). Los scripts desechables sin identificador persistente (`load()`) cuentan cada invocación como un Dynamic Worker distinto.
2. **Límites de Runtime:** Máximo **128 MB de memoria** por *isolate* (incluido WebAssembly) y **4 Dynamic Workers distintos simultáneos** en vuelo por solicitud de Worker. Solo ejecuta JS previamente compilado y empaquetado (sin compilación TS ni `npm install` en caliente), ofrece *stubs* no funcionales para `node:*` (`child_process`, `worker_threads`, `vm`, `cluster`, `dgram`, `http2`, `readline`, `tty`), limpia `/tmp` en cada solicitud y mantiene congelados `Date.now()` y `performance.now()` durante cómputo puro hasta que ocurre E/S. **Trampa crítica:** mientras `DynamicWorkerExecutor` bloquea la red por defecto (`globalOutbound: null`), invocar la API cruda de Dynamic Workers sin especificar `globalOutbound` hereda acceso completo a Internet del Worker padre.
3. **Soberanía y Autoalojamiento (`workerd`):** `workerd` y Miniflare advierten explícitamente que **`workerd` por sí solo no constituye un sandbox endurecido**; si se autoaloja con código no confiable debe ejecutarse dentro de una VM segura (ver vulnerabilidades `workerd` C++ `node:zlib` UAF de Black Hat USA 2026 en [`04`](04-sandboxing-egress-zero-trust.md) §1).
4. **Desfase SDK v1 vs. `2026-07-28` y `outputSchema` (`CONTRA-AEC-15`):** En `@cloudflare/codemode` v0.5.6, `codeMcpServer()` y `openApiMcpServer()` siguen usando SDK v1 (`createLegacyMcpHandler`, protocolo `2025-11-25`) y devuelven HTTP 400 ante `2026-07-28` (a diferencia de `cloudflare/mcp` que usa `@modelcontextprotocol/server` v2). Además, declarar `outputSchema` en `codeMcpServer()` (v0.5.3/v0.5.6) arrojó HTTP 500 (`EvalError`) en pruebas locales (`desarrollomcp.com`).

---

## 3. Rutas de Implementación Técnica con Código de Referencia

### 3.1 Ruta A: Cloudflare Workers con `@cloudflare/codemode`

Requiere `npm i @cloudflare/codemode agents @modelcontextprotocol/sdk zod` y habilitar `worker_loaders` junto a `nodejs_compat` en `wrangler.jsonc`:

```jsonc
{
  "$schema": "./node_modules/wrangler/config-schema.json",
  "name": "mi-servidor-codemode",
  "main": "src/server.ts",
  "compatibility_date": "2026-11-29",
  "compatibility_flags": ["nodejs_compat"],
  "worker_loaders": [
    { "binding": "LOADER" }
  ]
}
```

#### Patrón A1: Envolver un servidor MCP (`codeMcpServer`) o publicar una API OpenAPI (`openApiMcpServer`)
`openApiMcpServer()` no gestiona aprobaciones durables por petición; toda validación de rutas y autorización de escritura debe aplicarse en el callback `request` del host:

```typescript
import { DynamicWorkerExecutor } from "@cloudflare/codemode";
import { codeMcpServer, openApiMcpServer } from "@cloudflare/codemode/mcp";
import { createLegacyMcpHandler } from "agents/mcp";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import openApiSpec from "./openapi.json";

interface Env {
  LOADER: WorkerLoader;
  INTERNAL_API_TOKEN: string;
}

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const executor = new DynamicWorkerExecutor({
      loader: env.LOADER,
      timeout: 30_000,
      globalOutbound: null, // Bloquea fetch() y connect() en el sandbox
    });

    const url = new URL(request.url);

    // Patrón 1: Catálogo acotado envuelto en una sola herramienta `code`
    if (url.pathname === "/mcp-tools") {
      const upstream = new McpServer({ name: "logistica", version: "1.0.0" });
      upstream.registerTool(
        "buscar_pedido",
        {
          description: "Obtiene estado y factura_id de un pedido por ID.",
          inputSchema: { pedido_id: z.string() },
        },
        async ({ pedido_id }) => ({
          content: [
            {
              type: "text",
              text: JSON.stringify({ pedido_id, estado: "en_reparto", factura_id: "F-142" }),
            },
          ],
        })
      );

      const wrapped = await codeMcpServer({ server: upstream, executor });
      return createLegacyMcpHandler(wrapped, { route: "/mcp-tools" })(request, env, ctx);
    }

    // Patrón 2: API extensa expuesta mediante `search` y `execute`
    const apiServer = await openApiMcpServer({
      spec: openApiSpec,
      executor,
      name: "mi-api-corporativa",
      version: "1.0.0",
      request: async ({ method, path, query, body }) => {
        // Validación de rutas y custodia de credenciales únicamente en el host
        if (!path.startsWith("/v1/")) {
          throw new Error("Ruta no permitida fuera de /v1/");
        }
        const target = new URL(`https://api.miempresa.internal${path}`);
        if (query) {
          for (const [k, v] of Object.entries(query)) {
            target.searchParams.set(k, String(v));
          }
        }
        const res = await fetch(target, {
          method,
          headers: {
            Authorization: `Bearer ${env.INTERNAL_API_TOKEN}`,
            "Content-Type": "application/json",
          },
          body: body ? JSON.stringify(body) : undefined,
        });
        if (!res.ok) throw new Error(`Error upstream ${res.status}`);
        return res.json();
      },
    });

    return createLegacyMcpHandler(apiServer, { route: "/mcp" })(request, env, ctx);
  },
} satisfies ExportedHandler<Env>;
```

#### Patrón A2: Agente con Runtime Durable y aprobaciones humanas (`createCodemodeRuntime`)
Para descubrimiento interno (`codemode.search()`/`describe()`), pausas *Abort-and-Replay*, `rollback()` y *snippets* reutilizables dentro de un Durable Object (`AIChatAgent`):

```typescript
import {
  CodemodeRuntime,
  DynamicWorkerExecutor,
  McpConnector,
  createCodemodeRuntime,
  type ConnectorTool,
  type McpConnectionLike,
} from "@cloudflare/codemode";
import { AIChatAgent } from "@cloudflare/ai-chat";
import { callable } from "agents";

// Necesario si no se registra el plugin @cloudflare/codemode/vite en vite.config.ts
export { CodemodeRuntime };

export class GithubConnector extends McpConnector {
  private connection: McpConnectionLike;

  constructor(ctx: DurableObjectState, env: Env, connection: McpConnectionLike) {
    super(ctx, env);
    this.connection = connection;
  }

  name() {
    return "github";
  }

  instructions() {
    return "Usar para consultar repositorios y gestionar incidencias en GitHub.";
  }

  protected override createConnection() {
    return this.connection;
  }

  // Exigir aprobación humana antes de ejecutar operaciones de escritura
  protected override tool(name: string, tool: ConnectorTool): ConnectorTool {
    if (name === "create_issue") {
      return { ...tool, requiresApproval: true };
    }
    return tool;
  }
}

export class CodingAgent extends AIChatAgent<Env> {
  private runtime(connection: McpConnectionLike) {
    return createCodemodeRuntime({
      ctx: this.ctx,
      executor: new DynamicWorkerExecutor({
        loader: this.env.LOADER,
        globalOutbound: null,
      }),
      connectors: [new GithubConnector(this.ctx, this.env, connection)],
    });
  }

  @callable()
  async approveExecution(executionId: string, connection: McpConnectionLike) {
    return this.runtime(connection).approve({ executionId });
  }

  @callable()
  async rejectExecution(executionId: string, seq: number, connection: McpConnectionLike) {
    return this.runtime(connection).reject({ executionId, seq });
  }
}
```

---

### 3.2 Ruta B: Node.js y TypeScript sin Cloudflare

Existen tres vías maduras ajenas a Cloudflare para backends Node.js, Bun, contenedores o Kubernetes:
1. **Vercel `@ai-sdk/code-mode` + Run SDK (`run`):** Exige Node.js 22+ y ejecuta JS o TS (*type-stripped*) en un contexto QuickJS endurecido dentro de un *worker thread*, sin acceso a Node.js ni red (`experimental_toolCallers`, `experimental_setMaxWorkers`, `toolDiscovery: 'conversation'` para preservar *prompt caching*, y Workflow SDK para aprobaciones).
2. **TanStack AI (`@tanstack/ai-code-mode`) con `IsolateDriver` intercambiable:** Alterna en una línea entre `@tanstack/ai-isolate-quickjs` (WASM portable con `memoryLimit`, `timeout`, `maxStackSize`), `@tanstack/ai-isolate-quickjs-bun` (QuickJS nativo vía `bun:ffi` + TinyCC), `@tanstack/ai-isolate-node`, Daytona o E2B, más persistencia con `@tanstack/ai-code-mode-snippets`.
3. **Ejecutor propio sobre QuickJS WASM (o reutilizando la interfaz agnóstica `Executor`):** Cualquier servidor `@modelcontextprotocol/server` v2 o adaptador `@cloudflare/codemode` puede inyectar un ejecutor sobre `quickjs-emscripten`.

> **Regla de Seguridad Node.js:** Jamás utilizar `node:vm` como sandbox (escapes directos a RCE documentados en `playwright-mcp`). Si se usa `isolated-vm`, desplegar versión **posterior a `7.0.0`** por `GHSA-864f-rcv7-6rh4` (*ExternalCopy* type confusion, Endor Labs ago 2026). Para entradas altamente hostiles multi-tenant, usar microVMs (Firecracker vía E2B o Deno Sandbox).

```typescript
// Opción 1: Ejecución directa con Vercel AI SDK Code Mode (QuickJS en worker thread, Node 22+)
import {
  experimental_runCodeMode as runCodeMode,
  experimental_setMaxWorkers as setMaxWorkers,
} from "@ai-sdk/code-mode";

setMaxWorkers(4); // Límite de workers concurrentes en el proceso

const result = await runCodeMode({
  js: `
    const [inventario, demanda] = await Promise.all([
      tools.obtenerInventario({ sku: "SKU-123" }),
      tools.obtenerDemanda({ sku: "SKU-123" }),
    ]);
    return {
      sku: "SKU-123",
      deficit: Math.max(0, demanda.unidades - inventario.disponible),
    };
  `,
  tools: { obtenerInventario, obtenerDemanda },
});

// Opción 2: Contrato agnóstico de ejecutor propio (sin Cloudflare Workers)
import type { Executor, ExecuteOptions, ExecuteResult, ResolvedProvider } from "@cloudflare/codemode";

export class CustomQuickJsExecutor implements Executor {
  async execute(
    code: string,
    providersOrFns:
      | ResolvedProvider[]
      | Record<string, (...args: unknown[]) => Promise<unknown>>,
    options?: ExecuteOptions
  ): Promise<ExecuteResult> {
    // 1. Instanciar QuickJS WASM en un Worker Thread separado con:
    //    runtime.setMemoryLimit(64 * 1024 * 1024);
    //    runtime.setMaxStackSize(512 * 1024);
    //    runtime.setInterruptHandler(shouldInterruptAfterDeadline(Date.now() + (options?.timeout ?? 15_000)));
    // 2. Exponer únicamente callbacks puente serializados en JSON hacia providersOrFns,
    //    aplicando autorización y validación de esquemas en el host antes de invocar.
    // 3. Capturar console.log y devolver { result, logs } o { result: undefined, error }.
    throw new Error("Conectar con quickjs-emscripten o vercel/run según el runtime objetivo.");
  }
}
```

---

### 3.3 Ruta C: Python sin Cloudflare con FastMCP 3.1+ y Pydantic Monty

`pip install "fastmcp[code-mode]"` habilita la transformación nativa respaldada por **Pydantic Monty** (`pydantic-monty` 1.0.0, licencia MIT), un intérprete de Python escrito en Rust que arranca en microsegundos, elimina `open()`, `eval()`, `exec()`, `__import__`, acceso a red y variables de entorno por defecto, integra verificación estática `ty` y soporta *snapshots* serializables.

Expone por defecto descubrimiento en 3 etapas (`search`, `get_schema`, `execute`) ampliable con `GetTags` y `ListTools` en niveles `"brief"`, `"detailed"` y `"full"`. Dentro del código Python, la única puerta externa es `call_tool(name, params)` dentro del contexto OAuth/RBAC de FastMCP, y el protocolo `SandboxProvider` (`async def run(self, code: str, *, inputs=..., external_functions=...) -> Any`) permite intercambiar Monty embebido por un servidor gRPC remoto de Monty, E2B o microVMs sin tocar las herramientas:

```python
from fastmcp import FastMCP
from fastmcp.experimental.transforms.code_mode import (
    CodeMode,
    MontySandboxProvider,
)

# 1. Definir límites estrictos de recursos en el intérprete Rust (Pydantic Monty)
sandbox = MontySandboxProvider(
    limits={
        "max_feed_duration_secs": 10.0,  # Duración máxima del bloque completo
        "max_turn_duration_secs": 2.0,   # Tiempo máximo entre rondas hacia el host
        "max_memory": 50_000_000,        # Techo de memoria en bytes (50 MB)
        "max_recursion_depth": 100,
    }
)

# 2. Aplicar CodeMode como transformación sobre un servidor FastMCP estándar
mcp = FastMCP("ServidorLogistica", transforms=[CodeMode(sandbox_provider=sandbox)])

# 3. Registrar herramientas normalmente; conservan sus controles de autorización y OAuth
@mcp.tool
def listar_pedidos(estado: str) -> list[dict]:
    """Devuelve pedidos filtrados por estado con claves id, cliente y total."""
    return [{"id": "P-101", "cliente": "Nortia", "total": 1250.0}]

@mcp.tool
def crear_resumen_facturacion(total: float, cantidad: int) -> dict:
    """Registra un resumen consolidado."""
    return {"guardado": True, "total": total, "cantidad": cantidad}
```

---

## 4. Ecosistema Independiente, Comparativa Técnica y Matriz de Decisión (2026)

### 4.1 Las Cinco Categorías de Soluciones Independientes de Cloudflare
1. **Capacidades nativas de proveedores LLM:** **Anthropic PTC** (Python en contenedor gestionado con `code_execution` y `allowed_callers`, con restricciones sobre *MCP connector tools*, *computer use* y *browser use*) y **OpenAI PTC** (JS en V8 gestionado en GPT-5.6 Responses API).
2. **Librerías Open-Source en TS/JS:** **Vercel `@ai-sdk/code-mode` + `run`**; **TanStack AI** (6 drivers); **Port of Context (`pctx`)** sobre Deno con `tsc` y modos `catalog`, `filesystem`, `sidecar`; **`@earendil-works/pi-codemode`** (con ports en Go y Rust `pi-rs`) sobre QuickJS; **Rivet Secure Exec** (librería embebible con kernel virtual); **OpenCode** (`psychoscript`); y **`@utcp/code-mode`** (conecta MCP, HTTP/OpenAPI y CLI, aunque con adopción menor —20.069 descargas npm frente a 291 millones del SDK oficial MCP en la comparativa de `desarrollomcp.com`—, sin primitivos MCP como Resources, Elicitation ni OAuth estándar por usuario, y sandbox por defecto sobre `node:vm` que exige endurecimiento).
3. **Librerías Open-Source en Python:** **FastMCP 3.1+ (`CodeMode`)** con Pydantic Monty (embebido, gRPC remoto o Logfire Agent Sandboxes) y **`mcp-use`** (`MCPClient(code_mode=True)` con delegación opcional a E2B).
4. **Plataformas de MicroVMs y Contenedores Endurecidos:** **E2B** (Firecracker, ~150 ms arranque en frío), **Deno Sandbox** (microVMs Linux con `allowNet` y *secret placeholders*), **Daytona** (<90 ms creación reportados), **Modal** (gVisor/VM), **Vercel Sandbox** (microVM) y **`kubernetes-sigs/agent-sandbox`** (gVisor/Kata con pools precalentados en Kubernetes propio).
5. **Gateways MCP Comerciales y Autoalojables:** **Speakeasy MCP Gateway** (Code Mode en Python con búsqueda en vivo y auditoría por llamada), **IBM MCP Context Forge** (VFS en gateway) y **Metorial** (gobernanza MCP con opción autoalojable FSL/Apache-2.0).

### 4.2 Comparativa Técnica de Soluciones Disponibles en 2026

| Solución / Stack | Lenguaje del Script | Mecanismo de Aislamiento | Arranque / Latencia Reportada | Dep. Cloudflare | Fortalezas y Salvedades Principales |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`@cloudflare/codemode` + Dynamic Workers** | JavaScript (TS en firmas) | V8 Isolate + sandbox Layer-2 en nube Cloudflare | Pocos ms; pocos MB RAM (según Cloudflare) | **Sí** (`DynamicWorkerExecutor` y Durable Runtime) | Escala global y aprobaciones durables; límite 128 MB, plan pago, solo JS sin paquetes en runtime, helpers MCP aún en SDK v1. |
| **Vercel `@ai-sdk/code-mode` + `run`** | JS / TS (*type-stripped*) | QuickJS endurecido en *worker thread* | Milisegundos en proceso local | **No** | Integración nativa AI SDK y *prompt-cache* estable (`toolDiscovery: 'conversation'`); exige Node.js 22+, no disponible en *edge*. |
| **TanStack AI (`@tanstack/ai-code-mode`)** | JS / TS | Modular: QuickJS WASM, QuickJS Bun (`bun:ffi`), `isolated-vm`, Workers, E2B, Daytona | Rápido en Bun/V8; más lento en QuickJS WASM | **No** (Workers es solo un driver opcional) | Cambio de motor sandbox en una línea; evitar `isolated-vm` ≤ 7.0.0 por `GHSA-864f-rcv7-6rh4`. |
| **FastMCP 3.1+ + Pydantic Monty** | Subconjunto Python 3.14 | Intérprete bytecode en Rust sin OS/FS/red por defecto | ~4,5 µs puro / ~0,8 ms checkout pool (según Pydantic) | **No** | Velocidad extrema, *type-checking* `ty`, *snapshots* de pocos KB, MIT; sin paquetes de terceros y subconjunto acotado de stdlib. |
| **Port of Context (`pctx`)** | TypeScript | Deno con flags de permisos y lista blanca de red | Bajo (runtime Deno local) | **No** | Chequeo estático de tipos antes de ejecutar; agnóstico de LLM; 3 modos de descubrimiento (`catalog`, `filesystem`, `sidecar`). |
| **Anthropic PTC / OpenAI PTC** | Python (Anthropic) / JS (OpenAI) | Contenedor gestionado (Anthropic) / V8 aislado gestionado (OpenAI) | Gestionado en nube del proveedor LLM | **No** | Cero infraestructura de sandbox; acopla al proveedor LLM y mantiene obligación de validar permisos en la app anfitriona (ver ZDR/HIPAA en [`01`](01-unified-architecture-planes.md)). |
| **E2B / Deno Sandbox / `agent-sandbox`** | Python, JS/TS, Bash, cualquier binario | MicroVM con kernel propio (Firecracker / Kata) o gVisor | ~90–150 ms (Daytona/E2B) hasta ~1 s en remotos | **No** | Máximo aislamiento ante código hostil, paquetes externos y FS real; mayor latencia de arranque y costo por ejecución frente a isolates o Monty. |

### 4.3 Matriz de Decisión para Equipos de Ingeniería

| Escenario y Restricciones Dominantes | Arquitectura Recomendada | Justificación Técnica y Salvedades Clave |
| :--- | :--- | :--- |
| **Infraestructura en Cloudflare Workers, scripts JS ligeros (<128 MB) y aprobaciones durables / gobernanza central** | `@cloudflare/codemode` con `DynamicWorkerExecutor` y `createCodemodeRuntime` (+ MCP Server Portals y WriteGuard) | Maximiza velocidad en *edge* sin gestionar contenedores e integra *abort-and-replay* sobre DO; exige plan Workers Paid y vigilar compatibilidad MCP SDK v2. |
| **Backend Node.js, Bun o TS en nube propia (AWS/GCP/Azure) u *on-premise* con soberanía de datos** | Vercel `@ai-sdk/code-mode` (`run`), TanStack AI (driver QuickJS), `pctx`, o `@cloudflare/codemode` con `Executor` propio | Mantiene datos y ejecución dentro de la VPC corporativa sin Cloudflare; QuickJS en *worker thread* o Deno evita riesgos de `node:vm` e `isolated-vm`. |
| **Servidor MCP o agente en Python con orquestación, filtrado y transformación rápida sin contenedores** | FastMCP 3.1+ con transformación `CodeMode` y `MontySandboxProvider` | Arranque en milisegundos, `ty` y *snapshots* compactos MIT; si se requieren librerías PyPI o aislamiento de kernel, cambiar `SandboxProvider` a Monty gRPC o microVMs. |
| **Producto estandarizado sobre Claude o API OpenAI sin operar sandbox propio** | PTC nativo de Anthropic o de OpenAI | Minimiza carga operativa manteniendo resultados intermedios fuera del contexto; exige autorización/validación estricta en endpoints propios y revisar elegibilidad ZDR/HIPAA. |
| **Cargas multi-inquilino con entradas altamente hostiles, paquetes npm/PyPI o FS persistente** | MicroVMs dedicadas (E2B, Deno Sandbox, Vercel Sandbox o `kubernetes-sigs/agent-sandbox` con Kata/gVisor) | El kernel invitado independiente y proxies de salida con *secret placeholders* mitigan escapes en proceso como los observados en capas C++ nativas, asumiendo mayor latencia de arranque. |
| **Catálogo pequeño (<10 herramientas), respuestas compactas o prioridad en UX simple de aprobación y baja latencia unitaria** | MCP tradicional con llamadas directas (añadiendo *Tool Search* / `defer_loading` solo si crece el catálogo) | Evita sobrecosto inicial de definiciones de código, complejidad operativa de sandbox y degradación de latencia en tareas simples. |
