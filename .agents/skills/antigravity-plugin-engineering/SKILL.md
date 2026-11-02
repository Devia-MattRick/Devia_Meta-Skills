---
name: antigravity-plugin-engineering
version: 1.1.0
description: Protocolo procedimental agnóstico definitivo de arquitectura, adopción, empaquetado, mitigación de fallos y ciclo de vida de Plugins para Google Antigravity. Establece el estándar canónico para transformar repositorios o subsistemas en plugins oficiales autocontenidos, gobernando la estructura de manifiestos (plugin.json con cota <=3 de suggestedPrompts), servidores MCP (mcp_config.json con desacoplamiento estricto de claves anti-colisión y cota dura de 64 caracteres en identificadores eager de Go para prevenir disabledTools), distribución de skills (reemplazo mandatorio de Junctions NTFS por directorios físicos para evitar el fallo de os.ReadDir y la supresión de la pestaña Skills en el frontend React), reglas constitucionales (rules/AGENTS.md), registro global (~/.gemini/config/plugins.json), comandos de diagnóstico RPC en vivo (GetAllPlugins, GetMcpServerStates, RefreshMcpServers) y verificación E2E sin derivas.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# 🧩 Antigravity Plugin Engineering — Manual Maestro de Arquitectura, Adopción y Gobernanza de Plugins

> **Autoridad:** Fuente de verdad única y canónica (SSOT) para la ingeniería, adopción, despliegue, diagnóstico y resolución de problemas de plugins en el entorno de desarrollo **Google Antigravity**.  
> **Estado:** **V1.0.0 ENTERPRISE HARDENED & REVERSE-ENGINEERED CERTIFIED.** Desarrollado a partir de la ingeniería inversa del Language Server en Go (`language_server.exe`), los bundles React del frontend IDE (`jetskiAgent/main.js`) y las lecciones aprendidas durante la adopción de `ultra-video-creator`, `socials-media-control` y `deepsearch-leadscraping`.

---

## 1. Resumen Ejecutivo y Arquitectura Multi-Plano

Un **Plugin de Antigravity** es una unidad modular autocontenida que empaqueta herramientas MCP, habilidades agénticas (*Agent Skills*), reglas de gobernanza (*Agent Rules*) y sugerencias de interacción, permitiendo que cualquier repositorio, herramienta o flujo de trabajo se integre de forma nativa en la barra de herramientas, paleta y contexto conversacional de Antigravity.

El ecosistema de plugins opera sobre la interacción sincrónica de cuatro planos arquitectónicos:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        ARQUITECTURA MULTI-PLANO DE ANTIGRAVITY                         │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  1. PLANO DE CONFIGURACIÓN & DESCUBRIMIENTO (~/.gemini/config/plugins.json)            │
│     └─► Registra las rutas absolutas donde residen los plugins instalados.             │
│                                         │                                              │
│                                         ▼                                              │
│  2. PLANO DE CONTROL: Language Server Go (language_server.exe :54525)                  │
│     ├─► Cortex / Customizations: Lee plugin.json, rules/ y skills/ (os.ReadDir).       │
│     └─► MCP Manager: Lanza procesos STDIO de mcp_config.json y resuelve tools/list.    │
│                                         │                                              │
│                                         ▼                                              │
│  3. PLANO DE DATOS Y CACHÉ LOCAL (~/.gemini/antigravity/mcp/<server_composite_id>/)   │
│     └─► Materializa los esquemas JSON ligeros de cada herramienta para lazy-loading.   │
│                                         │                                              │
│                                         ▼                                              │
│  4. PLANO DE PRESENTACIÓN: Frontend React IDE (jetskiAgent/main.js)                    │
│     ├─► Renderiza la tarjeta del plugin, Overview, Rules, MCP Tools y pestaña Skills.  │
│     └─► Condición crítica: t?.skills?.length > 0 para mostrar la pestaña Skills.       │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Las 6 Leyes Inmutables de la Ingeniería de Plugins

Cualquier violación a estas 5 leyes desencadena bloqueos silenciosos en la IDE, herramientas deshabilitadas (`0 tools enabled`) o pestañas faltantes en la interfaz:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                LAS 5 LEYES INMUTABLES CONTRA FALLOS EN PLUGINS ANTIGRAVITY             │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  LEY 1: DESACOPLAMIENTO ESTRICTO DE CLAVES MCP (ANTI-COLISIÓN GO)                      │
│         Prohibido nombrar la clave del servidor en mcp_config.json idéntica a la       │
│         carpeta del plugin. Usar siglas canónicas cortas (uvc, smc, dsls).             │
│                                                                                        │
│  LEY 2: INVARIANTE FÍSICO DE DIRECTORIOS DE SKILLS (ANTI-REPARSE POINT OS.READDIR)     │
│         Prohibido usar NTFS Directory Junctions (mklink /J) o symlinks en skills/.     │
│         os.ReadDir en Go marca !entry.IsDir() en uniones Windows y omite la carpeta.   │
│                                                                                        │
│  LEY 3: COTA DURA DE SUGGESTED PROMPTS (MÁXIMO 3 PROMPTS)                              │
│         plugin.json debe contener estrictamente entre 1 y 3 prompts representativos.    │
│         Cualquier número superior es truncado o emite advertencia en el Language Srv.  │
│                                                                                        │
│  LEY 4: HIGIENE LIMPIA DE HERRAMIENTAS MCP (CERO FILTROS RESTRICTIVOS POR DEFECTO)     │
│         No definir enabledTools ni disabledTools en mcp_config.json a menos que sea    │
│         deliberado; dejar el objeto libre para activación limpia del 100% de tools.    │
│                                                                                        │
│  LEY 5: PURGA DE PROCESOS STDIO HUÉRFANOS Y RECARGA DETERMINISTA                       │
│         Tras modificar mcp_config.json, eliminar procesos node.exe/tsx residuales      │
│         antes de RefreshMcpServers para garantizar instanciación con el nuevo estado.  │
│                                                                                        │
│  LEY 6: COTA DE 64 CARACTERES EN IDENTIFICADORES EAGER DE MCP (ANTI-DISABLED TOOLS)    │
│         Go registra tools eager como: mcp___ y       │
│         valida contra ^[a-zA-Z0-9_-]{1,64}$. Si len(pluginId)+len(serverKey) es largo, │
│         tools descriptivas exceden 64 chars y Go las marca disabled. Mantener           │
│         len(pluginId) + len(serverKey) <= 24 caracteres (ej: deepsearch + dsls = 14).   │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Anatomía Canónica del Directorio de un Plugin

La raíz de un plugin siempre reside en `.agents/plugins/<plugin-id>/` dentro del repositorio anfitrión, o en un directorio centralizado de plugins. Debe cumplir con la siguiente estructura de archivos:

```
<repo-root>/
├── .agents/
│   └── plugins/
│       └── <plugin-id>/                      # Ej: socials-media-control, deepsearch-leadscraping
│           ├── plugin.json                   # [OBLIGATORIO] Manifiesto formal del plugin
│           ├── mcp_config.json               # [OPCIONAL/CORE] Configuración del servidor MCP
│           ├── README.md                     # [RECOMENDADO] Documentación de bienvenida en UI
│           ├── rules/                        # [RECOMENDADO] Reglas de gobernanza para agentes
│           │   └── AGENTS.md                 # Directivas inmutables y de seguridad
│           └── skills/                       # [RECOMENDADO] Habilidades agénticas empaquetadas
│               ├── <skill-1>/                # [DIRECTORIO FÍSICO - NUNCA JUNCTION NTFS]
│               │   └── SKILL.md              # Definición de la habilidad
│               └── <skill-2>/
│                   └── SKILL.md
```

---

## 4. Especificación Forense de Archivos de Configuración

### 4.1. Manifiesto `plugin.json`

El archivo `plugin.json` gobierna los metadatos visuales y funcionales en el Marketplace y la pantalla de detalles de Antigravity:

```json
{
  "name": "<plugin-id>",
  "displayName": "Nombre Descriptivo de Alto Impacto",
  "version": "1.0.0",
  "description": "Descripción concisa (1-2 frases) del valor agéntico, herramientas y alcance del plugin.",
  "author": {
    "name": "Devia Agency",
    "email": "devia@agency.com"
  },
  "keywords": ["mcp", "automation", "b2b", "lead-scraping"],
  "homepage": "https://github.com/...",
  "repository": "https://github.com/...",
  "license": "MIT",
  "suggestedPrompts": [
    "Prompt de acción primaria rápida y representativa",
    "Prompt de acción secundaria orientada a flujo profundo",
    "Prompt de diagnóstico, auditoría o informe"
  ]
}
```

> [!CAUTION]
> **REGLA DE ORO DE `suggestedPrompts`:**
> El Language Server de Antigravity valida estrictamente la lista de `suggestedPrompts`. Si se definen **más de 3 prompts**, el servidor emitirá advertencias de truncamiento y degradará la experiencia en UI. Limitar siempre a exactamente **1, 2 o 3 prompts**.

---

### 4.2. Manifiesto MCP `mcp_config.json` y Desacoplamiento de Clave

Este archivo define cómo el Language Server de Antigravity lanza e interactúa con el servidor de herramientas MCP asociado.

```json
{
  "mcpServers": {
    "<server-short-key>": {
      "command": "node",
      "args": [
        "k:/ruta-del-proyecto/node_modules/tsx/dist/cli.mjs",
        "k:/ruta-del-proyecto/mcp/index.ts"
      ],
      "env": {
        "MCP_EXPOSURE_MODE": "full"
      }
    }
  }
}
```

#### 🚨 Análisis Forense del Mecanismo de Falla (Deduplication Collision Bug)
* **El Problema:** Si el `<plugin-id>` es `socials-media-control` y en `mcp_config.json` la clave es `"socials-media-control"`, el Language Server de Go calcula el identificador unificado como:
  $$\text{CompositeID} = \text{PluginID} + \text{"\_"} + \text{ServerKey} \implies \text{"socials-media-control\_socials-media-control"}$$
* **El Fallo:** La lógica interna de Go confunde el servidor del plugin con una instancia duplicada colisionante. Para evitar doble registro, activa su mecanismo defensivo y rellena la estructura `disabledTools` con la totalidad o casi la totalidad de herramientas del servidor.
* **El Síntoma en UI:** La IDE muestra la etiqueta **`0 tools enabled`** o **`2 tools enabled`**, apareciendo todas las píldoras de herramientas atenuadas en gris e imposibles de invocar.
* **La Solución Canónica:** Asignar una clave corta y única que **NUNCA sea idéntica** al nombre del directorio del plugin:
  * `ultra-video-creator` $\to$ `"uvc"` $\implies$ Composite ID: `ultra-video-creator_uvc` ✅
  * `socials-media-control` $\to$ `"smc"` $\implies$ Composite ID: `socials-media-control_smc` ✅
  * `deepsearch-leadscraping` $\to$ `"dsls"` $\implies$ Composite ID: `deepsearch-leadscraping_dsls` ✅

---

### 4.3. Regla Crítica de Almacenamiento de `skills/` (Bug de Uniones NTFS en Go)

#### 🚨 Análisis Forense del Fallo de Detección de Skills
* **El Problema:** En entornos Windows, es común utilizar Directory Junctions (`mklink /J`) para espejar skills entre la carpeta raíz `.agents/skills/` y la carpeta `.agents/plugins/<id>/skills/`.
* **El Fallo en Go:** El Language Server (`language_server.exe`) implementa el descubrimiento de plugins mediante la llamada estándar `os.ReadDir(skillsPath)`. En Windows:
  * Las carpetas normales devuelven `entry.IsDir() == true` y `entry.Type() == 0`.
  * Los junctions NTFS (reparse points) devuelven `entry.IsDir() == false` y `entry.Type() == os.ModeIrregular | os.ModeSymlink`.
  * La rutina de Go contiene:
    ```go
    for _, entry := range entries {
        if !entry.IsDir() {
            continue // ❌ OMITIDO SILENCIOSAMENTE!
        }
        // ... lectura de SKILL.md
    }
    ```
* **El Síntoma en UI:** `GetAllPlugins` reporta `skills: []` (`length: 0`). El frontend React (`jetskiAgent/main.js`) evalúa:
  ```javascript
  t?.skills?.length > 0 && d(Tab, { label: "Skills", ... })
  ```
  Al ser la longitud cero, **la pestaña "Skills" desaparece por completo del encabezado del plugin**, mostrando únicamente `Overview | MCP | Rules`.
* **La Solución Canónica:** Las carpetas dentro de `.agents/plugins/<id>/skills/` **DEBEN SER DIRECTORIOS FÍSICOS REALES**.
  * Si se requiere sincronización automatizada con la raíz de skills, debe implementarse un script en Node.js que realice una copia física recursiva (`fs.cpSync(src, dest, { recursive: true })`), nunca un junction NTFS.

---

### 4.4. Regla Constitucional de Dimensión de Nombres Eager (Cota de 64 Caracteres en Go)

#### 🚨 Análisis Forense del Mecanismo de Falla (Eager Tool Identifier Overflow)
* **El Problema:** Cuando el Language Server de Go (`language_server.exe`) procesa las herramientas declaradas por un servidor MCP dentro de un plugin, genera para cada herramienta un identificador eager global para registrarla ante el modelo de IA:
  $\text{Identificador Eager} = \text{"mcp\_"} + \text{PluginID} + \text{"\_"} + \text{ServerKey} + \text{"\_"} + \text{ToolName}$
* **El Fallo en Go (`mcp_client_session_instance.go:195`):** El estándar de Function Calling (OpenAI / Gemini) restringe los nombres de herramientas a un máximo de **64 caracteres**, validado estrictamente en Go mediante la expresión regular:
  $\wedge[a-zA-Z0-9\_-]{1,64}\$
  Si la concatenación supera los 64 caracteres, el Language Server registra en `AppData/Roaming/Antigravity/logs/language_server.log`:
  ```text
  encountered invalid tool <tool_name>: tool name mcp_<plugin>_<key>_<tool_name> violates ^[a-zA-Z0-9_-]{1,64}$
  ```
  Y añade automáticamente la herramienta afectada al arreglo `McpServerSpec.disabledTools`.
* **El Síntoma en UI:** En la tarjeta del plugin en la IDE, el contador muestra una reducción parcial (ej. **`76 tools enabled`** en lugar de 79), apareciendo las píldoras de las herramientas afectadas atenuadas en gris e inhabilitadas para ser invocadas por el modelo, mientras las herramientas con nombres más cortos operan normalmente en verde.
* **Caso Real Documentado (`deepsearch-leadscraping`):**
  * `PluginID` = `deepsearch-leadscraping` (23 caracteres)
  * `ServerKey` = `dsls` (4 caracteres)
  * Prefijo fijo = `"mcp_deepsearch-leadscraping_dsls_"` = **33 caracteres fijos**.
  * Cota máxima para nombres de tools: $64 - 33 =$ **31 caracteres**.
  * Resultado: Las únicas 3 herramientas con nombres superiores a 31 caracteres fueron bloqueadas:
    1. `canonicalize_and_fingerprint_url` (32 chars) $\to$ Longitud: **65** (> 64) ❌
    2. `extract_contact_handles_from_html` (33 chars) $\to$ Longitud: **66** (> 64) ❌
    3. `extract_and_transcribe_social_video` (35 chars) $\to$ Longitud: **68** (> 64) ❌
* **La Solución Canónica (Ecuación de Dimensionamiento Seguro):**
  Para garantizar que ninguna herramienta descriptiva sea excluida, el dimensionamiento de las claves del plugin debe satisfacer:
  $\text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) + \max(\text{len}(\text{ToolName})) \le 59$
  *(Dado que $\text{"mcp\_"} + \text{"\_"} + \text{"\_"} = 5$ caracteres fijos: $64 - 5 = 59$)*.
  
  **Recomendación de Diseño:**
  $\text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 24 \text{ caracteres}$
  
  Ejemplo:
  * `PluginID` = `deepsearch` (10 chars)
  * `ServerKey` = `dsls` (4 chars)
  * $\text{Prefijo} = \text{"mcp\_deepsearch\_dsls\_"}$ (**20 caracteres**).
  * Margen libre para `ToolName` = $64 - 20 =$ **44 caracteres** (la tool más larga de 35 chars queda en 55 chars $\le 64$). ✅

---

## 5. Pipeline Procedimental en 7 Fases para Adopción de Plugins

Cuando se decida crear o adoptar un nuevo plugin en un repositorio existente, el agente debe seguir estrictamente este flujo secuencial:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│               PIPELINE CANÓNICO DE ADOPCIÓN E IMPLEMENTACIÓN DE PLUGINS               │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  FASE 1: AUDITORÍA DE SUPERFICIE Y SELECCIÓN DE CLAVES                                 │
│          Identificar nombre del plugin, server key corta y alcance de tools/skills.     │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 2: ANDAMIAJE ESTRUCTURAL EN .agents/plugins/<plugin-id>/                         │
│          Crear directorios rules/, skills/, mcp_config.json y plugin.json.             │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 3: REDACCIÓN DE MANIFIESTO plugin.json                                           │
│          Definir metadatos, autor, versión y exactamente <=3 suggestedPrompts.         │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 4: CONFIGURACIÓN DEL SERVIDOR MCP mcp_config.json                                │
│          Comando stdio, ruta absoluta a tsx/node, serverKey corta sin disabledTools.   │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 5: COPIA FÍSICA DE SKILLS Y REGLAS CONSTITUCIONALES                              │
│          Copiar directorios reales de skills con SKILL.md (CERO NTFS JUNCTIONS).       │
│          Copiar o vincular rules/AGENTS.md.                                            │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 6: REGISTRO GLOBAL EN ~/.gemini/config/plugins.json                              │
│          Asegurar que la ruta .agents/plugins exista en la lista de entries globales.   │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 7: CERTIFICACIÓN FORENSE RPC & RECARGA DE IDE                                    │
│          Consultar GetAllPlugins y GetMcpServerStates; recargar IDE (Ctrl + R).        │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### Fase 1: Auditoría de Superficie y Selección de Claves
1. Definir el identificador único del plugin (kebab-case): e.g. `mi-modulo-agente`.
2. Definir la clave corta del servidor MCP: e.g. `mma` (3-5 letras representativas, nunca igual al plugin ID).
3. Inventariar las tools que deben exponerse y certificar que su entrypoint STDIO funcione sin errores de inicialización.
4. **Cálculo de Cota de Nombres Eager (Ley 6):** Verificar preventivamente:
   $\max(\text{len}(\text{ToolName})) + \text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 59$
   Si la suma excede 59, compactar el identificador del plugin o la clave corta del servidor antes de generar archivos.

### Fase 2: Andamiaje Estructural
Ejecutar la creación de la estructura limpia en `.agents/plugins/<plugin-id>`:
```powershell
New-Item -ItemType Directory -Force -Path ".agents/plugins/<plugin-id>/skills"
New-Item -ItemType Directory -Force -Path ".agents/plugins/<plugin-id>/rules"
```

### Fase 3: Redacción de `plugin.json`
Crear el archivo `.agents/plugins/<plugin-id>/plugin.json` asegurando:
* `name`: `<plugin-id>`
* `displayName`: Título completo y legible para humanos.
* `suggestedPrompts`: Array con un máximo de 3 strings accionables.

### Fase 4: Configuración de `mcp_config.json`
Crear `.agents/plugins/<plugin-id>/mcp_config.json`:
* Usar la clave corta definida en la Fase 1.
* Asegurar que no existan listas `disabledTools` con herramientas activas.
* Validar que la variable de entorno de exposición (e.g. `MCP_EXPOSURE_MODE: full`) esté presente si el servidor implementa filtros adaptativos.

### Fase 5: Copia Física de Skills y Reglas
* Para cada skill que pertenezca al plugin, crear una copia física de la carpeta conteniendo su `SKILL.md`.
* Si existe un script de sincronización, asegurar que use `fs.cpSync` recursivo con limpieza previa (`fs.rmSync(dest, { recursive: true, force: true })`).
* Copiar o escribir las directivas de seguridad en `.agents/plugins/<plugin-id>/rules/AGENTS.md`.

### Fase 6: Registro Global en `plugins.json`
Verificar que la ruta base `.agents/plugins` del repositorio esté dada de alta en `C:\Users\<Usuario>\.gemini\config\plugins.json`:
```json
{
  "entries": [
    {
      "path": "k:/ruta-del-repo/.agents/plugins"
    }
  ]
}
```

### Fase 7: Certificación Forense RPC y Recarga de IDE
1. Purgar cualquier proceso hijo huérfano del servidor MCP anterior.
2. Invocar `RefreshMcpServers` en el Language Server.
3. Consultar `GetAllPlugins` y verificar:
   * `skills.length > 0` con los nombres correctos.
   * `mcpServers.length === 1` con `originalServerName` igual a la clave corta.
4. Consultar `GetMcpServerStates` y verificar:
   * `disabledTools.length === 0` (o sólo las herramientas conscientemente deshabilitadas).
5. Solicitar o realizar la recarga de la ventana de la IDE (`Ctrl + R` o `Developer: Reload Window`).

---

## 6. Protocolo de Inspección y Diagnóstico RPC en Vivo

Antigravity expone su servicio gRPC/Connect `exa.language_server_pb.LanguageServerService` en el puerto especificado por la variable de entorno `ANTIGRAVITY_LS_ADDRESS` (típicamente `127.0.0.1:54525`), protegido por el token `ANTIGRAVITY_CSRF_TOKEN`.

El agente puede ejecutar diagnósticos clínicos inmediatos sin depender de inspección visual en la interfaz:

```javascript
// scripts/inspect-antigravity-plugins.js
const http = require('http');

const addr = process.env.ANTIGRAVITY_LS_ADDRESS || '127.0.0.1:54525';
const [host, port] = addr.split(':');
const token = process.env.ANTIGRAVITY_CSRF_TOKEN || '';

function callRpc(method, body = {}) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify(body);
    const req = http.request({
      hostname: host,
      port: Number(port),
      path: '/exa.language_server_pb.LanguageServerService/' + method,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-codeium-csrf-token': token,
        'Content-Length': Buffer.byteLength(data)
      }
    }, res => {
      let responseBody = '';
      res.on('data', chunk => responseBody += chunk);
      res.on('end', () => {
        try { resolve(JSON.parse(responseBody)); } catch (e) { resolve(responseBody); }
      });
    });
    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

async function diagnose() {
  console.log('=== 1. AUDITORÍA DE PLUGINS (GetAllPlugins) ===');
  const pluginsRes = await callRpc('GetAllPlugins');
  for (const p of (pluginsRes.plugins || [])) {
    console.log(`Plugin: [${p.name}] ${p.displayName || ''}`);
    console.log(`  Skills detectadas (${p.skills?.length || 0}):`, (p.skills || []).map(s => s.name));
    console.log(`  McpServers (${p.mcpServers?.length || 0}):`, (p.mcpServers || []).map(s => s.serverName));
  }

  console.log('\n=== 2. AUDITORÍA DE MCP SERVERS (GetMcpServerStates) ===');
  const mcpRes = await callRpc('GetMcpServerStates');
  for (const s of (mcpRes.states || [])) {
    console.log(`Server: ${s.spec?.serverName} | Estado: ${s.status}`);
    console.log(`  Total tools: ${s.tools?.length || 0} | Disabled tools: ${s.spec?.disabledTools?.length || 0}`);
    if (s.spec?.disabledTools?.length > 0) {
      console.log(`  ⚠️ Tools deshabilitadas:`, s.spec.disabledTools.join(', '));
    }
  }
}

diagnose().catch(console.error);
```

---

## 7. Matriz de Síntomas, Causas y Remediaciones

| Síntoma en IDE / UI | Causa Raíz Técnica | Ubicación del Fallo | Acción de Remediación Inmediata |
| :--- | :--- | :--- | :--- |
| **`0 tools enabled`** (Todas las tools en gris) | Colisión de nombres: `<plugin-id>` idéntico a la clave en `mcp_config.json`. | `mcp_config.json` | Renombrar la clave del servidor a una sigla corta (`smc`, `dsls`, `uvc`) distinta al nombre del plugin. |
| **Herramientas largas en gris** (`N-k tools enabled`) | Desbordamiento de 64 caracteres en el identificador eager de Go (`mcp_${plugin}_${key}_${tool}` excede `^[a-zA-Z0-9_-]{1,64}---
name: antigravity-plugin-engineering
version: 1.1.0
description: Protocolo procedimental agnóstico definitivo de arquitectura, adopción, empaquetado, mitigación de fallos y ciclo de vida de Plugins para Google Antigravity. Establece el estándar canónico para transformar repositorios o subsistemas en plugins oficiales autocontenidos, gobernando la estructura de manifiestos (plugin.json con cota <=3 de suggestedPrompts), servidores MCP (mcp_config.json con desacoplamiento estricto de claves anti-colisión y cota dura de 64 caracteres en identificadores eager de Go para prevenir disabledTools), distribución de skills (reemplazo mandatorio de Junctions NTFS por directorios físicos para evitar el fallo de os.ReadDir y la supresión de la pestaña Skills en el frontend React), reglas constitucionales (rules/AGENTS.md), registro global (~/.gemini/config/plugins.json), comandos de diagnóstico RPC en vivo (GetAllPlugins, GetMcpServerStates, RefreshMcpServers) y verificación E2E sin derivas.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# 🧩 Antigravity Plugin Engineering — Manual Maestro de Arquitectura, Adopción y Gobernanza de Plugins

> **Autoridad:** Fuente de verdad única y canónica (SSOT) para la ingeniería, adopción, despliegue, diagnóstico y resolución de problemas de plugins en el entorno de desarrollo **Google Antigravity**.  
> **Estado:** **V1.0.0 ENTERPRISE HARDENED & REVERSE-ENGINEERED CERTIFIED.** Desarrollado a partir de la ingeniería inversa del Language Server en Go (`language_server.exe`), los bundles React del frontend IDE (`jetskiAgent/main.js`) y las lecciones aprendidas durante la adopción de `ultra-video-creator`, `socials-media-control` y `deepsearch-leadscraping`.

---

## 1. Resumen Ejecutivo y Arquitectura Multi-Plano

Un **Plugin de Antigravity** es una unidad modular autocontenida que empaqueta herramientas MCP, habilidades agénticas (*Agent Skills*), reglas de gobernanza (*Agent Rules*) y sugerencias de interacción, permitiendo que cualquier repositorio, herramienta o flujo de trabajo se integre de forma nativa en la barra de herramientas, paleta y contexto conversacional de Antigravity.

El ecosistema de plugins opera sobre la interacción sincrónica de cuatro planos arquitectónicos:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        ARQUITECTURA MULTI-PLANO DE ANTIGRAVITY                         │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  1. PLANO DE CONFIGURACIÓN & DESCUBRIMIENTO (~/.gemini/config/plugins.json)            │
│     └─► Registra las rutas absolutas donde residen los plugins instalados.             │
│                                         │                                              │
│                                         ▼                                              │
│  2. PLANO DE CONTROL: Language Server Go (language_server.exe :54525)                  │
│     ├─► Cortex / Customizations: Lee plugin.json, rules/ y skills/ (os.ReadDir).       │
│     └─► MCP Manager: Lanza procesos STDIO de mcp_config.json y resuelve tools/list.    │
│                                         │                                              │
│                                         ▼                                              │
│  3. PLANO DE DATOS Y CACHÉ LOCAL (~/.gemini/antigravity/mcp/<server_composite_id>/)   │
│     └─► Materializa los esquemas JSON ligeros de cada herramienta para lazy-loading.   │
│                                         │                                              │
│                                         ▼                                              │
│  4. PLANO DE PRESENTACIÓN: Frontend React IDE (jetskiAgent/main.js)                    │
│     ├─► Renderiza la tarjeta del plugin, Overview, Rules, MCP Tools y pestaña Skills.  │
│     └─► Condición crítica: t?.skills?.length > 0 para mostrar la pestaña Skills.       │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Las 6 Leyes Inmutables de la Ingeniería de Plugins

Cualquier violación a estas 5 leyes desencadena bloqueos silenciosos en la IDE, herramientas deshabilitadas (`0 tools enabled`) o pestañas faltantes en la interfaz:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                LAS 5 LEYES INMUTABLES CONTRA FALLOS EN PLUGINS ANTIGRAVITY             │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  LEY 1: DESACOPLAMIENTO ESTRICTO DE CLAVES MCP (ANTI-COLISIÓN GO)                      │
│         Prohibido nombrar la clave del servidor en mcp_config.json idéntica a la       │
│         carpeta del plugin. Usar siglas canónicas cortas (uvc, smc, dsls).             │
│                                                                                        │
│  LEY 2: INVARIANTE FÍSICO DE DIRECTORIOS DE SKILLS (ANTI-REPARSE POINT OS.READDIR)     │
│         Prohibido usar NTFS Directory Junctions (mklink /J) o symlinks en skills/.     │
│         os.ReadDir en Go marca !entry.IsDir() en uniones Windows y omite la carpeta.   │
│                                                                                        │
│  LEY 3: COTA DURA DE SUGGESTED PROMPTS (MÁXIMO 3 PROMPTS)                              │
│         plugin.json debe contener estrictamente entre 1 y 3 prompts representativos.    │
│         Cualquier número superior es truncado o emite advertencia en el Language Srv.  │
│                                                                                        │
│  LEY 4: HIGIENE LIMPIA DE HERRAMIENTAS MCP (CERO FILTROS RESTRICTIVOS POR DEFECTO)     │
│         No definir enabledTools ni disabledTools en mcp_config.json a menos que sea    │
│         deliberado; dejar el objeto libre para activación limpia del 100% de tools.    │
│                                                                                        │
│  LEY 5: PURGA DE PROCESOS STDIO HUÉRFANOS Y RECARGA DETERMINISTA                       │
│         Tras modificar mcp_config.json, eliminar procesos node.exe/tsx residuales      │
│         antes de RefreshMcpServers para garantizar instanciación con el nuevo estado.  │
│                                                                                        │
│  LEY 6: COTA DE 64 CARACTERES EN IDENTIFICADORES EAGER DE MCP (ANTI-DISABLED TOOLS)    │
│         Go registra tools eager como: mcp___ y       │
│         valida contra ^[a-zA-Z0-9_-]{1,64}$. Si len(pluginId)+len(serverKey) es largo, │
│         tools descriptivas exceden 64 chars y Go las marca disabled. Mantener           │
│         len(pluginId) + len(serverKey) <= 24 caracteres (ej: deepsearch + dsls = 14).   │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Anatomía Canónica del Directorio de un Plugin

La raíz de un plugin siempre reside en `.agents/plugins/<plugin-id>/` dentro del repositorio anfitrión, o en un directorio centralizado de plugins. Debe cumplir con la siguiente estructura de archivos:

```
<repo-root>/
├── .agents/
│   └── plugins/
│       └── <plugin-id>/                      # Ej: socials-media-control, deepsearch-leadscraping
│           ├── plugin.json                   # [OBLIGATORIO] Manifiesto formal del plugin
│           ├── mcp_config.json               # [OPCIONAL/CORE] Configuración del servidor MCP
│           ├── README.md                     # [RECOMENDADO] Documentación de bienvenida en UI
│           ├── rules/                        # [RECOMENDADO] Reglas de gobernanza para agentes
│           │   └── AGENTS.md                 # Directivas inmutables y de seguridad
│           └── skills/                       # [RECOMENDADO] Habilidades agénticas empaquetadas
│               ├── <skill-1>/                # [DIRECTORIO FÍSICO - NUNCA JUNCTION NTFS]
│               │   └── SKILL.md              # Definición de la habilidad
│               └── <skill-2>/
│                   └── SKILL.md
```

---

## 4. Especificación Forense de Archivos de Configuración

### 4.1. Manifiesto `plugin.json`

El archivo `plugin.json` gobierna los metadatos visuales y funcionales en el Marketplace y la pantalla de detalles de Antigravity:

```json
{
  "name": "<plugin-id>",
  "displayName": "Nombre Descriptivo de Alto Impacto",
  "version": "1.0.0",
  "description": "Descripción concisa (1-2 frases) del valor agéntico, herramientas y alcance del plugin.",
  "author": {
    "name": "Devia Agency",
    "email": "devia@agency.com"
  },
  "keywords": ["mcp", "automation", "b2b", "lead-scraping"],
  "homepage": "https://github.com/...",
  "repository": "https://github.com/...",
  "license": "MIT",
  "suggestedPrompts": [
    "Prompt de acción primaria rápida y representativa",
    "Prompt de acción secundaria orientada a flujo profundo",
    "Prompt de diagnóstico, auditoría o informe"
  ]
}
```

> [!CAUTION]
> **REGLA DE ORO DE `suggestedPrompts`:**
> El Language Server de Antigravity valida estrictamente la lista de `suggestedPrompts`. Si se definen **más de 3 prompts**, el servidor emitirá advertencias de truncamiento y degradará la experiencia en UI. Limitar siempre a exactamente **1, 2 o 3 prompts**.

---

### 4.2. Manifiesto MCP `mcp_config.json` y Desacoplamiento de Clave

Este archivo define cómo el Language Server de Antigravity lanza e interactúa con el servidor de herramientas MCP asociado.

```json
{
  "mcpServers": {
    "<server-short-key>": {
      "command": "node",
      "args": [
        "k:/ruta-del-proyecto/node_modules/tsx/dist/cli.mjs",
        "k:/ruta-del-proyecto/mcp/index.ts"
      ],
      "env": {
        "MCP_EXPOSURE_MODE": "full"
      }
    }
  }
}
```

#### 🚨 Análisis Forense del Mecanismo de Falla (Deduplication Collision Bug)
* **El Problema:** Si el `<plugin-id>` es `socials-media-control` y en `mcp_config.json` la clave es `"socials-media-control"`, el Language Server de Go calcula el identificador unificado como:
  $$\text{CompositeID} = \text{PluginID} + \text{"\_"} + \text{ServerKey} \implies \text{"socials-media-control\_socials-media-control"}$$
* **El Fallo:** La lógica interna de Go confunde el servidor del plugin con una instancia duplicada colisionante. Para evitar doble registro, activa su mecanismo defensivo y rellena la estructura `disabledTools` con la totalidad o casi la totalidad de herramientas del servidor.
* **El Síntoma en UI:** La IDE muestra la etiqueta **`0 tools enabled`** o **`2 tools enabled`**, apareciendo todas las píldoras de herramientas atenuadas en gris e imposibles de invocar.
* **La Solución Canónica:** Asignar una clave corta y única que **NUNCA sea idéntica** al nombre del directorio del plugin:
  * `ultra-video-creator` $\to$ `"uvc"` $\implies$ Composite ID: `ultra-video-creator_uvc` ✅
  * `socials-media-control` $\to$ `"smc"` $\implies$ Composite ID: `socials-media-control_smc` ✅
  * `deepsearch-leadscraping` $\to$ `"dsls"` $\implies$ Composite ID: `deepsearch-leadscraping_dsls` ✅

---

### 4.3. Regla Crítica de Almacenamiento de `skills/` (Bug de Uniones NTFS en Go)

#### 🚨 Análisis Forense del Fallo de Detección de Skills
* **El Problema:** En entornos Windows, es común utilizar Directory Junctions (`mklink /J`) para espejar skills entre la carpeta raíz `.agents/skills/` y la carpeta `.agents/plugins/<id>/skills/`.
* **El Fallo en Go:** El Language Server (`language_server.exe`) implementa el descubrimiento de plugins mediante la llamada estándar `os.ReadDir(skillsPath)`. En Windows:
  * Las carpetas normales devuelven `entry.IsDir() == true` y `entry.Type() == 0`.
  * Los junctions NTFS (reparse points) devuelven `entry.IsDir() == false` y `entry.Type() == os.ModeIrregular | os.ModeSymlink`.
  * La rutina de Go contiene:
    ```go
    for _, entry := range entries {
        if !entry.IsDir() {
            continue // ❌ OMITIDO SILENCIOSAMENTE!
        }
        // ... lectura de SKILL.md
    }
    ```
* **El Síntoma en UI:** `GetAllPlugins` reporta `skills: []` (`length: 0`). El frontend React (`jetskiAgent/main.js`) evalúa:
  ```javascript
  t?.skills?.length > 0 && d(Tab, { label: "Skills", ... })
  ```
  Al ser la longitud cero, **la pestaña "Skills" desaparece por completo del encabezado del plugin**, mostrando únicamente `Overview | MCP | Rules`.
* **La Solución Canónica:** Las carpetas dentro de `.agents/plugins/<id>/skills/` **DEBEN SER DIRECTORIOS FÍSICOS REALES**.
  * Si se requiere sincronización automatizada con la raíz de skills, debe implementarse un script en Node.js que realice una copia física recursiva (`fs.cpSync(src, dest, { recursive: true })`), nunca un junction NTFS.

---

### 4.4. Regla Constitucional de Dimensión de Nombres Eager (Cota de 64 Caracteres en Go)

#### 🚨 Análisis Forense del Mecanismo de Falla (Eager Tool Identifier Overflow)
* **El Problema:** Cuando el Language Server de Go (`language_server.exe`) procesa las herramientas declaradas por un servidor MCP dentro de un plugin, genera para cada herramienta un identificador eager global para registrarla ante el modelo de IA:
  $\text{Identificador Eager} = \text{"mcp\_"} + \text{PluginID} + \text{"\_"} + \text{ServerKey} + \text{"\_"} + \text{ToolName}$
* **El Fallo en Go (`mcp_client_session_instance.go:195`):** El estándar de Function Calling (OpenAI / Gemini) restringe los nombres de herramientas a un máximo de **64 caracteres**, validado estrictamente en Go mediante la expresión regular:
  $\wedge[a-zA-Z0-9\_-]{1,64}\$
  Si la concatenación supera los 64 caracteres, el Language Server registra en `AppData/Roaming/Antigravity/logs/language_server.log`:
  ```text
  encountered invalid tool <tool_name>: tool name mcp_<plugin>_<key>_<tool_name> violates ^[a-zA-Z0-9_-]{1,64}$
  ```
  Y añade automáticamente la herramienta afectada al arreglo `McpServerSpec.disabledTools`.
* **El Síntoma en UI:** En la tarjeta del plugin en la IDE, el contador muestra una reducción parcial (ej. **`76 tools enabled`** en lugar de 79), apareciendo las píldoras de las herramientas afectadas atenuadas en gris e inhabilitadas para ser invocadas por el modelo, mientras las herramientas con nombres más cortos operan normalmente en verde.
* **Caso Real Documentado (`deepsearch-leadscraping`):**
  * `PluginID` = `deepsearch-leadscraping` (23 caracteres)
  * `ServerKey` = `dsls` (4 caracteres)
  * Prefijo fijo = `"mcp_deepsearch-leadscraping_dsls_"` = **33 caracteres fijos**.
  * Cota máxima para nombres de tools: $64 - 33 =$ **31 caracteres**.
  * Resultado: Las únicas 3 herramientas con nombres superiores a 31 caracteres fueron bloqueadas:
    1. `canonicalize_and_fingerprint_url` (32 chars) $\to$ Longitud: **65** (> 64) ❌
    2. `extract_contact_handles_from_html` (33 chars) $\to$ Longitud: **66** (> 64) ❌
    3. `extract_and_transcribe_social_video` (35 chars) $\to$ Longitud: **68** (> 64) ❌
* **La Solución Canónica (Ecuación de Dimensionamiento Seguro):**
  Para garantizar que ninguna herramienta descriptiva sea excluida, el dimensionamiento de las claves del plugin debe satisfacer:
  $\text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) + \max(\text{len}(\text{ToolName})) \le 59$
  *(Dado que $\text{"mcp\_"} + \text{"\_"} + \text{"\_"} = 5$ caracteres fijos: $64 - 5 = 59$)*.
  
  **Recomendación de Diseño:**
  $\text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 24 \text{ caracteres}$
  
  Ejemplo:
  * `PluginID` = `deepsearch` (10 chars)
  * `ServerKey` = `dsls` (4 chars)
  * $\text{Prefijo} = \text{"mcp\_deepsearch\_dsls\_"}$ (**20 caracteres**).
  * Margen libre para `ToolName` = $64 - 20 =$ **44 caracteres** (la tool más larga de 35 chars queda en 55 chars $\le 64$). ✅

---

## 5. Pipeline Procedimental en 7 Fases para Adopción de Plugins

Cuando se decida crear o adoptar un nuevo plugin en un repositorio existente, el agente debe seguir estrictamente este flujo secuencial:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│               PIPELINE CANÓNICO DE ADOPCIÓN E IMPLEMENTACIÓN DE PLUGINS               │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  FASE 1: AUDITORÍA DE SUPERFICIE Y SELECCIÓN DE CLAVES                                 │
│          Identificar nombre del plugin, server key corta y alcance de tools/skills.     │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 2: ANDAMIAJE ESTRUCTURAL EN .agents/plugins/<plugin-id>/                         │
│          Crear directorios rules/, skills/, mcp_config.json y plugin.json.             │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 3: REDACCIÓN DE MANIFIESTO plugin.json                                           │
│          Definir metadatos, autor, versión y exactamente <=3 suggestedPrompts.         │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 4: CONFIGURACIÓN DEL SERVIDOR MCP mcp_config.json                                │
│          Comando stdio, ruta absoluta a tsx/node, serverKey corta sin disabledTools.   │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 5: COPIA FÍSICA DE SKILLS Y REGLAS CONSTITUCIONALES                              │
│          Copiar directorios reales de skills con SKILL.md (CERO NTFS JUNCTIONS).       │
│          Copiar o vincular rules/AGENTS.md.                                            │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 6: REGISTRO GLOBAL EN ~/.gemini/config/plugins.json                              │
│          Asegurar que la ruta .agents/plugins exista en la lista de entries globales.   │
│                                         │                                              │
│                                         ▼                                              │
│  FASE 7: CERTIFICACIÓN FORENSE RPC & RECARGA DE IDE                                    │
│          Consultar GetAllPlugins y GetMcpServerStates; recargar IDE (Ctrl + R).        │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### Fase 1: Auditoría de Superficie y Selección de Claves
1. Definir el identificador único del plugin (kebab-case): e.g. `mi-modulo-agente`.
2. Definir la clave corta del servidor MCP: e.g. `mma` (3-5 letras representativas, nunca igual al plugin ID).
3. Inventariar las tools que deben exponerse y certificar que su entrypoint STDIO funcione sin errores de inicialización.
4. **Cálculo de Cota de Nombres Eager (Ley 6):** Verificar preventivamente:
   $\max(\text{len}(\text{ToolName})) + \text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 59$
   Si la suma excede 59, compactar el identificador del plugin o la clave corta del servidor antes de generar archivos.

### Fase 2: Andamiaje Estructural
Ejecutar la creación de la estructura limpia en `.agents/plugins/<plugin-id>`:
```powershell
New-Item -ItemType Directory -Force -Path ".agents/plugins/<plugin-id>/skills"
New-Item -ItemType Directory -Force -Path ".agents/plugins/<plugin-id>/rules"
```

### Fase 3: Redacción de `plugin.json`
Crear el archivo `.agents/plugins/<plugin-id>/plugin.json` asegurando:
* `name`: `<plugin-id>`
* `displayName`: Título completo y legible para humanos.
* `suggestedPrompts`: Array con un máximo de 3 strings accionables.

### Fase 4: Configuración de `mcp_config.json`
Crear `.agents/plugins/<plugin-id>/mcp_config.json`:
* Usar la clave corta definida en la Fase 1.
* Asegurar que no existan listas `disabledTools` con herramientas activas.
* Validar que la variable de entorno de exposición (e.g. `MCP_EXPOSURE_MODE: full`) esté presente si el servidor implementa filtros adaptativos.

### Fase 5: Copia Física de Skills y Reglas
* Para cada skill que pertenezca al plugin, crear una copia física de la carpeta conteniendo su `SKILL.md`.
* Si existe un script de sincronización, asegurar que use `fs.cpSync` recursivo con limpieza previa (`fs.rmSync(dest, { recursive: true, force: true })`).
* Copiar o escribir las directivas de seguridad en `.agents/plugins/<plugin-id>/rules/AGENTS.md`.

### Fase 6: Registro Global en `plugins.json`
Verificar que la ruta base `.agents/plugins` del repositorio esté dada de alta en `C:\Users\<Usuario>\.gemini\config\plugins.json`:
```json
{
  "entries": [
    {
      "path": "k:/ruta-del-repo/.agents/plugins"
    }
  ]
}
```

### Fase 7: Certificación Forense RPC y Recarga de IDE
1. Purgar cualquier proceso hijo huérfano del servidor MCP anterior.
2. Invocar `RefreshMcpServers` en el Language Server.
3. Consultar `GetAllPlugins` y verificar:
   * `skills.length > 0` con los nombres correctos.
   * `mcpServers.length === 1` con `originalServerName` igual a la clave corta.
4. Consultar `GetMcpServerStates` y verificar:
   * `disabledTools.length === 0` (o sólo las herramientas conscientemente deshabilitadas).
5. Solicitar o realizar la recarga de la ventana de la IDE (`Ctrl + R` o `Developer: Reload Window`).

---

## 6. Protocolo de Inspección y Diagnóstico RPC en Vivo

Antigravity expone su servicio gRPC/Connect `exa.language_server_pb.LanguageServerService` en el puerto especificado por la variable de entorno `ANTIGRAVITY_LS_ADDRESS` (típicamente `127.0.0.1:54525`), protegido por el token `ANTIGRAVITY_CSRF_TOKEN`.

El agente puede ejecutar diagnósticos clínicos inmediatos sin depender de inspección visual en la interfaz:

```javascript
// scripts/inspect-antigravity-plugins.js
const http = require('http');

const addr = process.env.ANTIGRAVITY_LS_ADDRESS || '127.0.0.1:54525';
const [host, port] = addr.split(':');
const token = process.env.ANTIGRAVITY_CSRF_TOKEN || '';

function callRpc(method, body = {}) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify(body);
    const req = http.request({
      hostname: host,
      port: Number(port),
      path: '/exa.language_server_pb.LanguageServerService/' + method,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-codeium-csrf-token': token,
        'Content-Length': Buffer.byteLength(data)
      }
    }, res => {
      let responseBody = '';
      res.on('data', chunk => responseBody += chunk);
      res.on('end', () => {
        try { resolve(JSON.parse(responseBody)); } catch (e) { resolve(responseBody); }
      });
    });
    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

async function diagnose() {
  console.log('=== 1. AUDITORÍA DE PLUGINS (GetAllPlugins) ===');
  const pluginsRes = await callRpc('GetAllPlugins');
  for (const p of (pluginsRes.plugins || [])) {
    console.log(`Plugin: [${p.name}] ${p.displayName || ''}`);
    console.log(`  Skills detectadas (${p.skills?.length || 0}):`, (p.skills || []).map(s => s.name));
    console.log(`  McpServers (${p.mcpServers?.length || 0}):`, (p.mcpServers || []).map(s => s.serverName));
  }

  console.log('\n=== 2. AUDITORÍA DE MCP SERVERS (GetMcpServerStates) ===');
  const mcpRes = await callRpc('GetMcpServerStates');
  for (const s of (mcpRes.states || [])) {
    console.log(`Server: ${s.spec?.serverName} | Estado: ${s.status}`);
    console.log(`  Total tools: ${s.tools?.length || 0} | Disabled tools: ${s.spec?.disabledTools?.length || 0}`);
    if (s.spec?.disabledTools?.length > 0) {
      console.log(`  ⚠️ Tools deshabilitadas:`, s.spec.disabledTools.join(', '));
    }
  }
}

diagnose().catch(console.error);
```

---

## 7. Matriz de Síntomas, Causas y Remediaciones

| Síntoma en IDE / UI | Causa Raíz Técnica | Ubicación del Fallo | Acción de Remediación Inmediata |
| :--- | :--- | :--- | :--- |
). | `mcp_client_session_instance.go:195` (ver `language_server.log`) | Acortar el `PluginID` (ej: `deepsearch-leadscraping` $\to$ `deepsearch`) o la clave MCP en `mcp_config.json` para que $\text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 24$. Purgar `~/.gemini/antigravity/mcp/` y recargar. |
| **Falta pestaña "Skills"** (Solo Overview, MCP, Rules) | `skills/` contiene Junctions NTFS (`mklink /J`). Go `os.ReadDir` los evalúa como `!entry.IsDir()` y los omite. | `.agents/plugins/<id>/skills/` | Eliminar las uniones y copiar las carpetas físicamente con sus archivos `SKILL.md`. |
| **`2 tools enabled`** (Casi todas bloqueadas) | Existencia de un array `disabledTools` obsoleto en la configuración o servidor MCP configurado en modo `compact`. | `mcp_config.json` o env vars | Eliminar `disabledTools` de `mcp_config.json` y fijar variable de entorno de exposición completa (ej. `MCP_EXPOSURE_MODE: "full"`). |
| **Advertencia de truncamiento en logs** | `suggestedPrompts` en `plugin.json` contiene más de 3 elementos. | `plugin.json` | Reducir el array a exactamente 1, 2 o máximo 3 prompts representativos. |
| **Cambios en tools no se reflejan tras editar código** | Procesos `node.exe` o `tsx` hijos huérfanos siguen vivos respondiendo por STDIO. | Procesos del OS (Windows Task / CIM) | Terminar los procesos `node.exe` asociados al servidor y forzar `RefreshMcpServers`. |
| **Plugin no aparece en el gestor de plugins** | La ruta `.agents/plugins` no está registrada en el archivo global de plugins de Antigravity. | `~/.gemini/config/plugins.json` | Añadir la entrada con la ruta absoluta del repositorio en la lista `entries`. |

---

## 8. Script Canónico de Sincronización Física de Skills (Node.js)

Para evitar regresiones causadas por uniones NTFS al sincronizar skills entre el proyecto y el plugin, se debe utilizar este patrón de sincronización física:

```typescript
// scripts/sync-plugin-skills.ts
import fs from 'node:fs';
import path from 'node:path';

interface SyncConfig {
  sourceSkillsDir: string;
  targetPluginSkillsDir: string;
  allowedSkills?: string[];
}

export function syncPluginSkillsPhysically(config: SyncConfig): void {
  const { sourceSkillsDir, targetPluginSkillsDir, allowedSkills } = config;

  if (!fs.existsSync(sourceSkillsDir)) {
    throw new Error(`Directorio fuente no encontrado: ${sourceSkillsDir}`);
  }

  // Asegurar directorio destino
  fs.mkdirSync(targetPluginSkillsDir, { recursive: true });

  // Limpiar carpetas o junctions obsoletos en destino
  const existingEntries = fs.readdirSync(targetPluginSkillsDir);
  for (const entry of existingEntries) {
    const fullPath = path.join(targetPluginSkillsDir, entry);
    try {
      const stat = fs.lstatSync(fullPath);
      if (stat.isSymbolicLink()) {
        fs.unlinkSync(fullPath);
      } else if (stat.isDirectory()) {
        fs.rmSync(fullPath, { recursive: true, force: true });
      }
    } catch (err) {
      console.warn(`[Sync] Advertencia limpiando ${entry}:`, err);
    }
  }

  // Leer skills fuente
  const sourceEntries = fs.readdirSync(sourceSkillsDir);
  let syncedCount = 0;

  for (const entry of sourceEntries) {
    const srcPath = path.join(sourceSkillsDir, entry);
    const destPath = path.join(targetPluginSkillsDir, entry);

    if (allowedSkills && !allowedSkills.includes(entry)) {
      continue;
    }

    const stat = fs.statSync(srcPath);
    if (stat.isDirectory()) {
      const skillMd = path.join(srcPath, 'SKILL.md');
      if (fs.existsSync(skillMd)) {
        // COPIA FÍSICA RECURSIVA: Cero Junctions para satisfacción estricta de Go os.ReadDir
        fs.cpSync(srcPath, destPath, { recursive: true });
        syncedCount++;
        console.log(`[Sync] ✅ Skill copiada físicamente: ${entry}`);
      }
    }
  }

  console.log(`[Sync] 🚀 Sincronización completada exitosamente. Total skills físicas: ${syncedCount}`);
}
```

---

## 9. Lista de Verificación Pre-Lanzamiento (Quality Gate de Plugins)

Antes de considerar concluida la adopción o actualización de cualquier plugin, verificar uno a uno los siguientes puntos:

- [ ] **QG-1 (Clave MCP):** La clave en `mcpServers` de `mcp_config.json` es distinta al nombre de la carpeta del plugin.
- [ ] **QG-2 (Skills Físicas):** Todos los elementos en `.agents/plugins/<id>/skills/` son carpetas físicas con `SKILL.md`, comprobado con `fs.lstatSync(path).isSymbolicLink() === false`.
- [ ] **QG-3 (Cota de Prompts):** `plugin.json` contiene $\le 3$ strings en `suggestedPrompts`.
- [ ] **QG-4 (Registro Global):** La ruta del plugin está presente en `~/.gemini/config/plugins.json`.
- [ ] **QG-5 (RPC GetAllPlugins):** `GetAllPlugins` reporta `skills.length > 0` con los nombres esperados.
- [ ] **QG-6 (RPC GetMcpServerStates):** `GetMcpServerStates` reporta `disabledTools.length === 0` y estado `MCP_SERVER_STATUS_READY`.
- [ ] **QG-7 (Frontend UI):** Tras recarga con `Ctrl + R`, la pestaña **Skills** y todas las **MCP Tools** aparecen visibles y operativas en verde.
- [ ] **QG-8 (Cota Eager 64 Chars):** Ninguna herramienta supera los 64 caracteres en su identificador eager: $\max(\text{len}(\text{ToolName})) + \text{len}(\text{PluginID}) + \text{len}(\text{ServerKey}) \le 59$.
