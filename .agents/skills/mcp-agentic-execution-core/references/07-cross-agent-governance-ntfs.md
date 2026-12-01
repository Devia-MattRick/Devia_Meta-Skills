# Dimensión 07: Gobernanza Cross-Agent, Regla de Ubicación Única, Matriz de 12+ Agentes y Junctions NTFS

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Formalizar la propagación unificada de servidores MCP y catálogos de skills a través de múltiples agentes de IA (Cursor, Windsurf, Claude Code, Cline, Roo, Zed, Antigravity) sin duplicación de almacenamiento, garantizando operación sin elevación de privilegios en Windows mediante NTFS Directory Junctions, cumplimiento determinista de la **Regla de Ubicación Única** de Code Mode y la directiva *Archive, Never Delete*.

---

## 1. Rutas Canónicas de Configuración por Agente

El Plano de Control lee una única fuente de verdad (`~/.mcptoon/config.json`) y propaga los servidores hacia los archivos canónicos de cada agente detectado en el sistema:

| Agente / Entorno | Ruta Canónica del Archivo de Configuración | Clave Raíz JSON |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude.json` | `mcpServers` |
| **Claude Desktop (Windows)** | `%APPDATA%\Claude\claude_desktop_config.json` | `mcpServers` |
| **Cursor IDE (Global)** | `~/.cursor/mcp.json` | `mcpServers` |
| **Windsurf (Codeium)** | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| **Cline (VS Code)** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` | `mcpServers` |
| **Roo-Code (VS Code)** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\cline_mcp_settings.json` | `mcpServers` |
| **Zed Editor** | `~/.config/zed/settings.json` | `context_servers` |
| **Antigravity / Gemini CLI** | `~/.gemini/antigravity/` / `.agents/skills/` | `mcpServers` |

### 1.1 Regla de Ubicación Única en Sincronización Cross-Agent (Speakeasy)
Al propagar configuraciones MCP hacia múltiples harnesses (en especial **Claude Code** con `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` o harnesses con `REPL`/PTC nativo), `sync_orchestrator.py` aplica determinísticamente la **Regla de Ubicación Única**:
- **Prohibido habilitar Code Mode simultáneamente en el harness del cliente y en el MCP Gateway/Servidor** (ver [`01-unified-architecture-planes.md`](01-unified-architecture-planes.md)).
- `detect_native_code_mode_harnesses()` inspecciona variables de entorno y configuraciones de destino (`codeMode` / `experimentalCodeMode`), y `filter_servers_for_agent()` omite automáticamente servidores marcados con `codeModeGateway: true` o `_execution_role: "code-mode-gateway"` (o los reemplaza por su perfil `directFallback` si existe) cuando el cliente destino ya opera Code Mode nativo, evitando doble indirección (`execute` dentro de `execute`) y pérdida de trazabilidad por subllamada.

---

## 2. Estrategia de Enlaces: NTFS Junctions vs. Symlinks

### 2.1 La Barrera de los Symlinks en Windows
En sistemas Windows, crear un enlace simbólico de directorio estándar (`os.symlink`) exige permisos de Administrador o el Modo Desarrollador habilitado en el registro. Si un script intenta crearlo en modo usuario estándar, el sistema operativo arroja `WinError 1314: A required privilege is not held by the client`.

### 2.2 La Solución: NTFS Directory Junctions
En Windows, todos los enlaces se crean como **NTFS Junctions**:
- Implementados a nivel de kernel mediante `mklink /J <dst> <src>` o `_winapi.CreateJunction`.
- **Cero Privilegios:** Operan inmediatamente en modo usuario estándar en cualquier volumen NTFS local.
- **Transparencia Total:** Los agentes leen y escriben en la ruta de destino como si fuera local, mientras los cambios se sincronizan en la fuente única de verdad en tiempo real.

En Linux y macOS, se utilizan enlaces simbólicos estándar atómicos (`os.symlink`).

---

## 3. Leyes Inmutables de Gobernanza de Sincronización

### 3.1 Ley de "Archive, Never Delete"
Queda terminantemente prohibido ejecutar `rm -rf` o `shutil.rmtree()` sobre colisiones en rutas de destino.
- Si en la ruta planificada ya existe un directorio físico con contenido, el motor lo traslada atómicamente a:  
  `~/.mcptoon/_archive/removed/<timestamp>_<skill_name>/`
- Cualquier colisión es reversible al 100% mediante un comando de restauración en el sistema de archivos.

### 3.2 Inmunidad de Enlaces Ajenos (*Foreign Link Immunity*)
Si una ruta de destino ya es un enlace gestionado por otra herramienta externa (ej. `tongbu-skills`), el sincronizador lo detecta, emite un aviso en la auditoría y **no lo sobrescribe ni lo secuestra**.

### 3.3 Compuerta de Detección de Deriva (*Drift Gate*)
- Se genera un hash SHA-256 corto sobre la firma de herramientas disponibles: `sha256("tool1:pA,pB|tool2:pC")`.
- Si la huella digital cambia respecto al último estado conocido, la caché se invalida automáticamente.
- En flujos de integración continua (CI) o diagnóstico, la detección de desincronización no resuelta finaliza con **código de salida 2**, forzando la intervención autónoma del agente antes de ejecutar tareas productivas.
