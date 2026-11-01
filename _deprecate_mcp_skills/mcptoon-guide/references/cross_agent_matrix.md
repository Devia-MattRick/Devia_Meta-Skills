# Matriz de Integración Cross-Agent y Gobernanza de Enlaces

Esta referencia establece las rutas canónicas, esquemas de configuración y mecanismos de enlace para sincronizar servidores MCP y catálogos de habilidades (*skills*) a través de los principales agentes de IA sin duplicación ni deriva.

---

## 1. Rutas Canónicas de Configuración MCP por Agente

Cada agente mantiene su propio archivo de configuración para servidores MCP. El sincronizador unificado lee una única fuente de verdad (`~/.mcptoon/config.json`) y propaga los servidores a cada destino:

| Agente / Entorno | Ruta Canónica del Archivo de Configuración | Clave Raíz JSON | Tipo de Transporte Común |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude.json` | `mcpServers` | `stdio` / `http` |
| **Claude Desktop (Windows)** | `%APPDATA%\Claude\claude_desktop_config.json` | `mcpServers` | `stdio` |
| **Claude Desktop (macOS)** | `~/Library/Application Support/Claude/claude_desktop_config.json` | `mcpServers` | `stdio` |
| **Cursor IDE** | `~/.cursor/mcp.json` o `.cursor/mcp.json` (workspace) | `mcpServers` | `stdio` / `command` |
| **Windsurf (Codeium)** | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` | `stdio` |
| **Cline (VS Code)** | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json` | `mcpServers` | `stdio` |
| **Roo-Code (VS Code)** | `%APPDATA%\Code\User\globalStorage\rooveterinaryinc.roo-cline\settings\cline_mcp_settings.json` | `mcpServers` | `stdio` |
| **Zed Editor** | `~/.config/zed/settings.json` | `context_servers` | `command` / `args` |
| **Gemini CLI / Antigravity** | `~/.gemini/antigravity/` / `gemini-extension.json` | `mcpServers` | `stdio` |
| **OpenCode** | `~/.opencode/mcp.json` | `mcpServers` | `stdio` |

---

## 2. Estrategia de Enlaces: NTFS Junctions vs. Symlinks

### 2.1. El Problema de los Symlinks en Windows
En Windows, crear enlaces simbólicos estándar (`os.symlink`) requiere de forma predeterminada privilegios de Administrador o el Modo de Desarrollador habilitado en el registro. Si un agente intenta crear symlinks sin estos privilegios, el sistema operativo arroja `OSError: [WinError 1314] A required privilege is not held by the client`.

### 2.2. La Solución: NTFS Directory Junctions
En Windows, los catálogos de skills y carpetas compartidas se sincronizan mediante **NTFS Junctions**:
- Se crean a nivel de kernel mediante `_winapi.CreateJunction(src, dst)` o vía shell con `mklink /J <dst> <src>`.
- **Cero Privilegios:** Funcionan sin elevación de privilegios de administrador en cualquier volumen NTFS local.
- **Transparencia Total:** Las herramientas de búsqueda, editores y agentes leen la ruta destino como si fuera local, mientras los cambios se escriben instantáneamente en la fuente de verdad.

### 2.3. Enlaces en Linux y macOS
En sistemas POSIX se utilizan enlaces simbólicos estándar atómicos:
```python
os.symlink(source_path, target_path, target_is_directory=True)
```

---

## 3. Leyes Inmutables de Gobernanza de Sincronización

### 3.1. Ley de "Archive, Never Delete" (Archivo Atómico)
Queda terminantemente prohibido ejecutar `rm -rf` o `shutil.rmtree()` sobre directorios que colisionen con un enlace planificado.
- Si en la ruta destino ya existe un directorio físico real (que podría contener código escrito a mano por el usuario), el motor lo mueve atómicamente a:
  `~/.mcptoon/_archive/removed/<timestamp>_<skill_name>/`
- Una eliminación indebida es recuperable mediante un simple comando `mv`, nunca mediante reconstrucción desde copias de seguridad.

### 3.2. Protección de Enlaces Ajenos (Foreign Link Immunity)
Si una ruta destino ya es un enlace gestionado por otra herramienta externa (por ejemplo, `tongbu-skills`), el sincronizador lo detecta, emite un aviso de diagnóstico y **no lo sobrescribe ni lo secuestra**.

### 3.3. Detección de Eliminaciones No Decididas (Tombstoning)
Si un skill desaparece del disco local pero continúa registrado en el historial de Git (`HEAD`), se marca como una eliminación **indecisa**.
- El comando `sync` se detiene con error explicativo para evitar propagar una eliminación accidental.
- Para confirmar la eliminación definitiva se requiere el flag explícito `--tombstone` o `--allow-tracked-deletes`, el cual crea un marcador persistente `.tombstone` impidiendo que una sincronización posterior vuelva a revivirlo accidentalmente.
