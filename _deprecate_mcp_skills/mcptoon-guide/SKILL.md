---
name: mcptoon
version: 2.0.0-deprecated
description: '[DEPRECADA / SUPERADA] Esta skill ha sido consolidada y deprecada en favor de agentic-execution-core (v3.0.0). No utilizar de forma aislada para evitar inconsistencias con sandboxing y flujos multi-paso. Consultar agentic-execution-core para la ejecución unificada de esquemas TOON v1.1, almacenamiento CCR, sincronización cross-agent con Junctions NTFS y cómputo procedural en sandbox.'
---

# ⚠️ [SKILL DEPRECADA] — Consolidada en `agentic-execution-core`

> [!WARNING]
> **ESTA SKILL HA SIDO DEPRECADA Y REEMPLAZADA FORMALMENTE.**  
> La totalidad de motores y especificaciones (compresión de esquemas hasta -99.2%, codificación TOON v1.1, almacenamiento direccionado CCR, sincronización cross-agent vía Junctions NTFS y enrutamiento BM25 offline) han sido absorbidas, integradas y potenciadas en la nueva skill canónica y definitiva:  
> 🔗 **[`agentic-execution-core`](file:///k:/mcp-tools-fix/.agents/skills/agentic-execution-core/SKILL.md)**.
>
> **Motivo de la Deprecación:** Unificar la suite de herramientas locales sin dependencias de Python con el modelo de ejecución procedural en sandbox ($O(1)$ de Code Mode) y la doble barrera de seguridad HITL/AST, garantizando cero contradicciones y máxima sinergia.

---

## 1. Principio Operativo y Autonomía de Ejecución

Esta Skill es **100% autosuficiente**. Opera directamente sobre la biblioteca estándar de Python sin requerir `pip install mcptoon` ni conectividad externa.

Todos los motores de cálculo residen en `scripts/` y las especificaciones autoritativas en `references/`.

### Matriz Táctica de Decisión

| Necesidad / Situación del Turno | Herramienta Ejecutable / Script | Referencia Autoritativa |
| :--- | :--- | :--- |
| **Catálogo MCP saturando el contexto** | `python scripts/mcp_bridge.py --exposure compact` | [`token_economics_benchmarks.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/token_economics_benchmarks.md) |
| **Medir tokens / Convertir JSON a TOON** | `python scripts/toon_codec.py compare '<json>'` | [`toon_specification.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/toon_specification.md) |
| **Payload de herramienta gigante (>1200 tok)** | `python scripts/ccr_store.py store '<json>'` | [`ccr_architecture.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/ccr_architecture.md) |
| **Recuperar payload por handle CCR** | `python scripts/ccr_store.py retrieve <handle>` | [`ccr_architecture.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/ccr_architecture.md) |
| **Sincronizar servidores MCP entre agentes** | `python scripts/sync_orchestrator.py sync-servers` | [`cross_agent_matrix.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/cross_agent_matrix.md) |
| **Desplegar catálogo de skills sin duplicar** | `python scripts/sync_orchestrator.py sync-skills <src> <dst>` | [`cross_agent_matrix.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/cross_agent_matrix.md) |
| **Evitar leer carpetas enteras de docs** | `python scripts/doc_router.py resolve "<pregunta>"` | [`engineering_governance.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/engineering_governance.md) |
| **Servidor MCP stdio de prueba / demo** | `python scripts/demo_server.py` | [`engineering_governance.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/engineering_governance.md) |
| **Diagnóstico de configuración y salud** | `python scripts/health_doctor.py` | [`engineering_governance.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/engineering_governance.md) |

---

## 2. Flujos de Trabajo Primarios

### 2.1. Mitigación del "Context Tax" (Compresión de Herramientas)
Cuando un entorno cuenta con múltiples servidores MCP (por ejemplo, Playwright, Git, SQLite, Docker), inyectar los esquemas JSON completos puede costar más de **70,000 tokens**.
1. **Modo COMPACT (-99.2% tokens):** Expone solo el calificador `servidor:nombre_herramienta`.
   ```bash
   python scripts/mcp_bridge.py --exposure compact
   ```
2. **Modo SLIM (-88.5% tokens):** Expone nombres y tipos primitivos de argumentos sin descripciones redundantes.
   ```bash
   python scripts/mcp_bridge.py --exposure slim
   ```

### 2.2. Protocolo CCR: Carga Perezosa de Resultados
Cuando una llamada a herramienta devuelva tablas de base de datos masivas o logs:
1. Almacenar el payload en el store direccionado por contenido:
   ```bash
   python scripts/ccr_store.py store '{"records": [...]}' --server db --tool query
   ```
   *Salida:* `{"handle": "b4660fc34a54", "bytes": 84210}`
2. Responder al modelo con el resumen y el handle emitido.
3. Si el modelo solicita inspeccionar los datos completos, desreferenciar atómicamente:
   ```bash
   python scripts/ccr_store.py retrieve b4660fc34a54
   ```

### 2.3. Sincronización Cross-Agent (Una Fuente, Múltiples Vistas)
Para mantener a Cursor, Claude Code, Windsurf y Cline alineados sin divergencia:
1. **Verificar agentes detectados:**
   ```bash
   python scripts/sync_orchestrator.py status
   ```
2. **Propagar servidores sin sobrescribir configuraciones locales:**
   ```bash
   python scripts/sync_orchestrator.py sync-servers --dry    # Vista previa
   python scripts/sync_orchestrator.py sync-servers          # Aplicar
   ```
3. **Vincular skills mediante Junctions NTFS (Windows) o Symlinks (Unix):**
   ```bash
   python scripts/sync_orchestrator.py sync-skills <origen> <destino_agente>
   ```
   > [!IMPORTANT]
   > En Windows, los enlaces se crean como **NTFS Junctions** (`mklink /J`), permitiendo operación instantánea sin permisos de administrador. Todo directorio preexistente se preserva mediante la directiva `Archive, Never Delete` en `~/.mcptoon/_archive/removed/`.

### 2.4. Enrutamiento Documental BM25 (Stop Reading the Whole Doc Tree)
En lugar de abrir archivos gigantes como `CONTEXT.md` o recorrer carpetas `docs/` completas:
1. **Indexar el árbol de documentación una sola vez:**
   ```bash
   python scripts/doc_router.py index ./docs
   ```
2. **Resolver la pregunta al archivo y capítulo exacto:**
   ```bash
   python scripts/doc_router.py resolve "¿Cómo codifica TOON las listas homogéneas?" --dir ./docs
   ```
   *El router devuelve los 1 a 3 archivos más relevantes en <50ms mediante BM25 offline sin gastar tokens de LLM.*

---

## 3. Especificaciones y Referencias Técnicas (Progressive Disclosure)

Consulta las referencias autoritativas solo cuando requieras profundizar en los fundamentos matemáticos o arquitectónicos:

- **[`toon_specification.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/toon_specification.md):** Gramática formal de TOON v1.1, serialización de arrays tabulares CSV, reglas de escape y paridad round-trip.
- **[`cross_agent_matrix.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/cross_agent_matrix.md):** Matriz exhaustiva de 12+ agentes, rutas canónicas de configuración y estrategia de junctions NTFS.
- **[`token_economics_benchmarks.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/token_economics_benchmarks.md):** Mediciones empíricas con tokenizadores BPE (`cl100k_base`, `o200k_base`), retorno de inversión y latencia.
- **[`ccr_architecture.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/ccr_architecture.md):** Especificación del almacén direccionado por contenido, cuotas de bytes (200MB LRU) y estados deterministas.
- **[`engineering_governance.md`](file:///k:/mcp-tools-fix/skills/mcptoon/references/engineering_governance.md):** Las 5 leyes inmutables: Cero dependencias externas, Windows first-class, parsing defensivo, compuerta de deriva (código 2) y sintaxis estricta YAML.

---

## 4. Validación de Integridad

Para verificar que el entorno local y todos los scripts de la Skill están en estado operativo óptimo, ejecutar el arnés de autocomprobación:
```bash
python scripts/verify_engine.py
```
*Garantiza: Cero dependencias externas, fidelidad de codificación TOON, almacén CCR sin pérdida, enrutamiento BM25 y herramientas de cálculo activas.*
