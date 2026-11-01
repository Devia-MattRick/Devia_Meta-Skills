---
name: forensic-audit
description: >-
  Conduct a rigorous recursive forensic audit of external repositories, CLI tools, MCP clients,
  servers, or agent frameworks shared by the user. Use this skill whenever the user requests a forensic
  audit, code security review, concurrency and deadlock inspection, silent failure analysis, token
  optimization assessment, or asks for adoption recommendations based on mcptoon's battle-tested
  practices and methodologies.
---

# Forensic Repository Audit Skill (mcptoon Standards)

This skill equips the agent to perform an exhaustive, multi-layered forensic audit on any local or remote repository shared by the user. It evaluates external codebases against the **12 Defensive Axioms of mcptoon**, uncovering subtle concurrency deadlocks, OS buffer starvation, silent degradation, security loopholes, prompt poisoning vectors, and massive context-token waste.

---

## Forensic Audit Protocol: Step-by-Step

```mermaid
flowchart TD
    A["Fase 0: Ingesta e Inventario (Total Files, Size, Languages)"] --> B["Fase 1: Escaneo Automatizado (forensic_scan.py)"]
    B --> C["Fase 2: Concurrencia y Procesos (Pipes, Timeouts, Orphans)"]
    C --> D["Fase 3: Transparencia de Errores (Bare except, Silent pass)"]
    D --> E["Fase 4: Optimización de Tokens (Schema Injection vs Compact)"]
    E --> F["Fase 5: Seguridad y Red (Prompt Poisoning, Binds, Secrets)"]
    F --> G["Fase 6: Compatibilidad Multiplataforma (Windows First-Class)"]
    G --> H["Fase 7: Emisión de Reporte Forense Detallado"]
```

---

## Paso 0: Ingesta del Repositorio y Diagnóstico de Entorno

Antes de auditar, identifica la ruta base del repositorio a inspeccionar. Puede ser una subcarpeta, un proyecto clonado localmente o una ruta absoluta proporcionada por el usuario.

1. **Determinar el directorio objetivo**:
   Si el usuario indica una ruta como `C:\Proyectos\mi-repo` o un repo local:
   ```powershell
   $TargetDir = "<ruta_del_repositorio>"
   Test-Path $TargetDir
   ```

2. **Verificar el tamaño y árbol de archivos**:
   ```powershell
   Get-ChildItem -Path $TargetDir -Recurse -File | Measure-Object -Property Length -Sum
   ```

---

## Paso 1: Escaneo Automatizado Forense (Zero-Dependencies)

Ejecuta el script forense integrado de la skill para obtener el desglose cuantitativo inicial de hallazgos por severidad (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`):

```bash
python .agents/skills/forensic-audit/scripts/forensic_scan.py "<ruta_objetivo>" --prod-only
```

*Para obtener la salida estructurada en JSON:*
```bash
python .agents/skills/forensic-audit/scripts/forensic_scan.py "<ruta_objetivo>" --json > audit_results.json
```

---

## Paso 2: Auditoría Profunda de Concurrencia y Seguridad de Procesos

Verifica si el repositorio sufre de los vectores de fallo comunes en arquitecturas cliente/servidor y CLI:

1. **Peligro de Deadlock por Búfer Stderr No Drenado (Issue #19 de mcptoon)**:
   Ejecuta el analizador especializado:
   ```bash
   python .agents/skills/forensic-audit/scripts/check_process_safety.py "<ruta_objetivo>" --prod-only
   ```
   - **Comprobación manual**: Revisa si existen llamadas a `subprocess.Popen(..., stdout=PIPE, stderr=PIPE)`. Si el código lee `stdout.readline()` o espera a que el proceso termine sin drenar activamente `stderr` en un hilo paralelo, el subproceso se congelará irremediablemente al superar 4 KB de logs en Windows (o 64 KB en Linux).
   - **Patrón de Referencia**: Consulta [mcptoon_defensive_axioms.md](./references/mcptoon_defensive_axioms.md#axioma-1-prevención-de-inanición-de-búfer-stderr-unread-pipe-deadlock).

2. **Timeouts en Procesos Hijos y Probes**:
   - Comprueba que todo `subprocess.run`, `Popen.wait()` o conexión por socket especifique un `timeout=` finito.
   - Verifica que los sondeos o negociaciones iniciales (`probe`) tengan un límite estricto ($\le 10\text{s}$) para evitar cuelgues prolongados ante servidores mudos.

3. **Orfandad de Procesos Nietos**:
   - En Windows, matar un proceso padre con `kill()` estándar deja a los hijos (`node.exe`, `python.exe`) huérfanos. Verifica si el proyecto incluye terminación en árbol (`taskkill /PID <PID> /T /F`).

---

## Paso 3: Auditoría de Transparencia de Errores y Degradación Silenciosa

Verifica si el repositorio oculta fallos reales bajo la apariencia de operaciones exitosas:

1. **Escaneo de Ocultamiento de Excepciones**:
   ```bash
   python .agents/skills/forensic-audit/scripts/check_silent_failures.py "<ruta_objetivo>" --prod-only
   ```
   - **Buscar**: `except:`, `except Exception: pass`, `except Exception: return []`, `except Exception: return None`.
   - **Criterio mcptoon**: Un fallo al iniciar un servidor o conectar un recurso jamás debe reportarse como "0 servidores / 0 herramientas" o "All good!". Debe distinguirse taxativamente entre un recurso que respondió legítimamente vacío y uno que sufrió un error.

2. **Preservación del Tail de Diagnóstico**:
   - Verifica cómo se formatean los errores de subprocesos. Si el código lee los primeros 100 caracteres de `stderr`, fallos como `npm error 404` quedarán enmascarados tras advertencias de Node TLS (`NODE_TLS_REJECT_UNAUTHORIZED`).

---

## Paso 4: Auditoría de Eficiencia de Tokens y Gestión de Catálogo

Evalúa cómo el proyecto interactúa con ventanas de contexto LLM:

1. **Inyección de Esquemas vs Índice de Nombres**:
   - ¿El software inyecta todos los esquemas JSON de las herramientas en cada turno de conversación?
   - Si un catálogo supera 30 herramientas, la inyección masiva devora entre 15,000 y 70,000 tokens por turno.
   - **Recomendación mcptoon**: Recomendar la arquitectura de dos pasos: `manifest --compact` (solo nombres e identificadores en contexto, ~2 tokens por herramienta, reducción de hasta el -99.2%) y resolución de esquemas bajo demanda vía `inspect` solo para la herramienta seleccionada.

2. **Compresión Reversible de Resultados (CCR)**:
   - ¿Las salidas repetitivas de herramientas (listados de archivos, búsquedas, logs) se envían crudas en cada turno?
   - Recomendar compresión heurística con retención reversible (`handle` para recuperar el payload original íntegro si el usuario o modelo lo solicitan).

---

## Paso 5: Auditoría de Seguridad, Red y Superficie de Ataque

1. **Política de Enlace de Red (Loopback First)**:
   - Inspecciona archivos de configuración y sockets. Si el servidor escucha en `0.0.0.0` por defecto sin requerir obligatoriamente token de autenticación, márcalo como vulnerabilidad de severidad ALTA.
   - Verifica la presencia de validación de encabezados `Origin` y `Host` para neutralizar ataques de DNS Rebinding y CSRF desde navegadores locales.

2. **Inyección de Prompts y Homoglifos**:
   - Verifica si el software analiza las respuestas de herramientas y skills para detectar instrucciones hostiles ("ignore previous instructions").
   - Comprueba si el analizador filtra caracteres invisibles de ancho cero (`\u200b`, `\u200c`) y normaliza homoglifos Unicode fullwidth.

3. **Salvaguarda de Comandos Destructivos**:
   - Verifica si herramientas con nombres de riesgo (`delete`, `drop`, `purge`, `destroy`, `wipe`) se ejecutan sin pedir confirmación o bandera explícita (e.g. `--destructive`).

---

## Paso 6: Verificación de Compatibilidad Windows First-Class

Siguiendo la regla 3 de `mcptoon`, verifica que el proyecto funcione impecablemente en Windows:

1. **Junctions vs Symlinks**:
   - ¿La creación de enlaces simbólicos requiere permisos de Administrador?
   - En Windows, la sincronización debe utilizar *Directory Junctions* estándar que no requieren elevación de privilegios ni modo desarrollador.
2. **Archivado no destructivo**:
   - Si un enlace debe crearse en una ruta donde ya existe una carpeta física del usuario, ¿el software la borra o la mueve a un `_archive/` fechado? Nunca debe borrarse.
3. **Manejo de Codificación de Consola**:
   - ¿El software asume UTF-8 incondicionalmente o maneja `cp1252`/`GBK` en Windows reconfigurando `sys.stdout` para prevenir `UnicodeEncodeError`?

---

## Paso 7: Generación Obligatoria del Reporte Forense Detallado

**Siempre que se complete una auditoría, se DEBE generar un reporte forense exhaustivo y pormenorizado.**

* **Plantilla Obligatoria**: Sigue la estructura definida en [report_template.md](./references/report_template.md).
* **Calificación Objetiva**: Aplica los criterios y la fórmula de puntuación de [audit_rubric.md](./references/audit_rubric.md).
* **Contenido Mínimo Requerido en el Reporte**:
  1. Resumen ejecutivo con gráfico de distribución de severidades.
  2. Tabla cuantitativa de puntuación en las 6 dimensiones.
  3. Matriz pormenorizada de hallazgos con:
     - ID del hallazgo y severidad (`CRÍTICO`, `ALTO`, `MEDIO`, `BAJO`).
     - Axioma mcptoon vulnerado.
     - Enlace al archivo y línea exacta (`[archivo.py](file:///...)`).
     - Evidencia del código vulnerable actual.
     - Análisis forense de impacto operativo y de sistema operativo.
     - **Diff de código / propuesta concreta de remediación** adoptando las estrategias de mcptoon.
  4. Análisis específico de optimización de tokens y ahorro porcentual proyectado.
  5. Hoja de ruta priorizada de adopción (P0 Inmediato, P1 Endurecimiento, P2 Optimización).
