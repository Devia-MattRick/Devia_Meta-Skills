# 08. Agentic Workflows, Architecture Governance & AI-First Rust

> **Dominio SSOT:** Flujos de trabajo agénticos (RPI / Beast Mode, Intent Router, 9-Phase Architect Process, Director vs Implementor, Superpowers Plans, ADRs) y arquitectura de 3 capas + reglas `M-DESIGN-FOR-AI` para ingeniería Rust asistida por IA.

---

## 1. Bucle Agéntico RPI ("Beast Mode") con Compuertas Humanas

Para tareas de implementación o refactorización no triviales, seguir el ciclo `Research -> Plan -> Implement -> Verify`:
1. **Fase 1 — RESEARCH:** Recolectar contexto, inspeccionar el workspace/dependencias, identificar incógnitas y documentar hallazgos (`research.md`). **GATE:** Detenerse y validar con el usuario si hay ambigüedades arquitectónicas.
2. **Fase 2 — PLAN:** Diseñar el blueprint detallado (`implementation_plan.md`) con tareas atómicas y criterios de aceptación. **GATE:** Obtener aprobación antes de mutar código de producción.
3. **Fase 3 — IMPLEMENT & VERIFY:** Ejecutar el plan con TDD, correr `cargo check` / `cargo clippy` frecuentemente ("Lint Hunter") y certificar contra el plan y los Quality Gates.

---

## 2. Intent Router Determinista (5 Ramas)

Clasificar toda solicitud Rust antes de actuar:
1. **¿ESTÁ ROTO?** (`error`, `fail`, `panic`, `E0xxx`) → Activar **Lint Hunter** (`references/03` + `scripts/explain_error.py`). *Caso especial:* si es error de sintaxis (`missing semicolon`, `unexpected token`) → **Syntax Hunter**; si es fallo lógico/panic en runtime → **Debug Helper**.
2. **¿ES PARSING / GRAMÁTICA?** (`parse`, `grammar`, `PEG`, `.pest`) → Activar **Pest Specialist** (`references/07`).
3. **¿ES CONFIGURACIÓN / SERIALIZACIÓN?** (`config`, `.ron`, `serialize`) → Activar **RON Specialist** (`references/07`).
4. **¿ES SEGURIDAD / AUDITORÍA?** (`audit`, `unsafe`, `vulnerability`, `secrets`, `supply chain`) → Activar **Security Specialist** (`references/05` + `scripts/rust_audit_gate.py`).
5. **DEFAULT — CONSTRUIR / REFACTORIZAR / DISEÑAR:** (`create`, `implement`, `refactor`, `architecture`) → Activar **Rust Core & Architect** (`references/01`, `02`, `04`, `06`).

---

## 3. Gobernanza Arquitectónica: 9 Fases, Director/Implementor y ADRs

### 3.1 Proceso de Arquitectura en 9 Fases (Proyectos Nuevos / Rediseños)
1. Levantamiento de requisitos (escala, latencia, concurrencia, `std`/`no_std`, stack).
2. Consulta experta paralela (dominio, seguridad, datos, rendimiento).
3. Estructura de directorios y topología Cargo (ver `references/01`).
4. Documentación fundacional (`README.md`, `AGENTS.md`).
5. 5 documentos de guardarraíles (`NEVER_DO.md`, `ALWAYS_DO.md`, `DIRECTOR_ROLE.md`, `IMPLEMENTOR_ROLE.md`, `CODE_REVIEW_CHECKLIST.md`).
6. Documentación de arquitectura (`00_SYSTEM_OVERVIEW.md` → `07_INTEGRATION_PATTERNS.md`).
7. **ADRs (Architecture Decision Records):** Mínimo obligatorio: `ADR-001-framework-choice`, `ADR-002-error-strategy`, `ADR-003-ownership-patterns` + ADRs de dominio. Cada ADR incluye alternativas evaluadas, pros/contras, por qué se rechazaron, reglas DO/DON'T, validación y revisión semestral.
8. `HANDOFF.md` para transición limpia.
9. Validación integral y resumen.

### 3.2 Fronteras Director vs Implementor y Formato Superpowers Plan
- **Director AI:** Define arquitectura, ADRs, diseños (`docs/design/`), planes (`docs/plans/`), contratos API (`docs/api/`) y code reviews. No escribe código de producción ni commitea.
- **Implementor AI:** Ejecuta planes vía TDD, corre `cargo`, commitea con Conventional Commits (`feat:`, `fix:`, etc.) y toma decisiones tácticas locales. No altera frameworks, modelos de dominio, contratos API ni estrategia de errores; escala ante ambigüedad o conflicto con guardarraíles.
- **Superpowers Plan Format:** Markdown con frontmatter YAML descomponiendo features en tareas atómicas de **2–5 minutos** con: `Type` (`database`, `implementation`, `api`, `testing`, `documentation`), `Prerequisites`, `Objective`, `Steps`, `Acceptance Criteria`, `Code Location` y `Rollback Plan`.

---

## 4. Meta-Cognición en 3 Capas, Code Review en 2 Ejes y Protocolos Agénticos

### 4.1 Framework de Meta-Cognición en 3 Capas y Escalación 3-Strikes
- **Las 3 Capas:** **Capa 3 — Restricciones de Dominio (WHY)** ↔ **Capa 2 — Decisiones de Diseño (WHAT)** ↔ **Capa 1 — Mecánicas del Lenguaje (HOW)**.
- **Carga Dual Obligatoria:** Ante un error técnico en un dominio concreto (ej. `E0277` en web o FinTech), cargar simultáneamente la referencia de mecánica (L1) y la de dominio (L3).
- **Regla de 3 Strikes + Test de Reinicio de 5 Preguntas:** Strike 1: corregir en capa actual → Strike 2: enfoque alternativo → Strike 3: escalar una capa arriba y re-evaluar arquitectura/propiedad.
- **Cognición Externalizada (Patrón de 3 Archivos):** Para sesiones complejas, externalizar razonamiento en `trace.md`, `findings.md` y `decision.md` (actualizando cada 2 acciones clave).
- **Negociación de Contexto entre Subagentes:** En consultas comparativas o ambiguas, estructurar hallazgos con nivel de confianza (`HIGH`/`MEDIUM`/`LOW`/`UNCERTAIN`), brechas detectadas y máximo **3 rondas** de refinamiento antes de sintetizar con brechas explícitas.

### 4.2 Code Review en 2 Ejes (Machine-First + 2 Pasadas Paralelas)
1. **Máquina primero:** Ejecutar `cargo fmt --check`, `cargo clippy` (respetando la configuración de `[lints]` del repo) y `cargo test` antes de leer el diff. **Nunca** ejecutar `cargo fmt` (mutando archivos) durante una revisión.
2. **Dos pasadas independientes (paralelas si hay subagentes):**
   - **Pasada de Estándares:** Solo diff + archivos tocados, en orden estricto: Correctitud/Soundness → Errores → API → Idioms → Docs/Tests.
   - **Pasada de Especificación:** Leer requisitos primero y diff después (requisitos faltantes, alcance no solicitado, contradicciones).
3. **Severidades y Formato de Reporte (`rust-review`):** Clasificar en 3 niveles: **`Must fix`** (bug, unsoundness, pánico alcanzable, error de API breaking), **`Should fix`** (viola regla con costo real: errores pobres, testabilidad, API confusa) y **`Consider`** (estilo, naming, pulido; tope ~15 hallazgos).
   - Cada hallazgo cita **`file:line`** (o `whole file`), la **regla y fuente** (`C-GETTER`, `M-PANIC-ON-BUG`, Effective Rust Item, Google Rust Style Guide, lint Clippy), el problema concreto y el **fix mínimo en código** (sin reescribir funciones enteras).
   - Agrupar repeticiones en un solo hallazgo listando las líneas; respetar intención deliberada/documentada (mover a `Consider` con trade-off).
   - **Pre-check de frameworks:** Si `Cargo.toml` depende de `bevy`/`bevy_ecs`, cargar `references/07` §5 antes de revisar.
   - **Sección final `"Invariantes y patrones a preservar (no regresar)"`:** Prohibido el elogio social vacío; en diffs no triviales, listar 2–3 invariantes técnicas concretas (seguridad, propiedad, concurrencia) que no deben degradarse al aplicar los fixes (acota regresiones en refactors asistidos por IA, `arXiv:2505.20206v1`). Omitir en cambios mecánicos.
   - Si el proyecto carece de `[lints]`, recomendar adoptar `[workspace.lints]` + `clippy.toml` (`references/01` §2.3) nombrando 2–3 hallazgos que habría atrapado automáticamente.
4. **Smells típicos de código generado por IA:** Tests que calculan el valor esperado con la propia lógica bajo prueba; el mismo ítem `pub` en dos rutas; diarios de diseño en `rustdoc`; ports que calcan la forma del lenguaje origen.

### 4.3 Navegación/Refactorización LSP y Disciplina de Skills
- **Flujos LSP (`rust-analyzer`):** Priorizar `goToDefinition`, `findReferences`, `prepareCallHierarchy` (`incomingCalls`/`outgoingCalls`), `goToImplementation` (incl. blanket impls) y análisis de impacto `--dry-run` antes de renombrar o extraer funciones.
- **Verificación de Skills:** Todo bloque ` ```rust ` no marcado como `ignore` en documentación de skills debe compilar con `cargo check`; validar reglas con escenarios de presión (TDD de skills) y respetar la postura registrada del repo (`docs/agents/rust.md`).

---

## 5. Ingeniería Rust Asistida por IA (3 Capas + `M-DESIGN-FOR-AI`)

### 4.1 Arquitectura de 3 Capas
1. **Capa 1 (`AGENTS.md`):** Comandos exactos de verificación, matriz de features, política de errores y fronteras `unsafe`.
2. **Capa 2 (Skills):** Divulgación progresiva (`SKILL.md` ligero + `references/` cargadas bajo demanda).
3. **Capa 3 (Servidores MCP en vivo):** Semántica viva del compilador y ecosistema (`rust-analyzer-mcp`, `cargo-mcp`, `cratesio-mcp`, `rust-docs-mcp`). SDKs Rust para construir agentes/MCP: `rmcp`, `Rig`, `Swiftide`.

### 4.2 Reglas `M-DESIGN-FOR-AI` (Código Optimizado para Humanos y Agentes)
- **`M-SINGLE-ITEM-PATH` / `M-NO-GLOB-REEXPORTS` / `M-NO-PRELUDE`:** Cada tipo/función debe tener una única ruta canónica importable; evitar `pub use foo::*;` y preludes ocultos que confunden la resolución estática y a los agentes.
- **`M-NO-META-DESIGN-DOCUMENTATION`:** No dejar comentarios de historia editorial ("antes usábamos X, ahora Y") en el código; el código documenta *por qué* existe la invariante actual.
- **`M-DOCUMENTED-MAGIC`:** Toda constante mágica debe extraerse y documentar su origen/fórmula.
- **`M-TAUTOLOGICAL-TESTS`:** Prohibir tests que solo repiten la implementación o que no pueden fallar.
- **`M-RUST-SHAPED`:** Arquitectura idiomática de Rust (composición, ownership, enums) en lugar de traducir patrones OOP de Java/C#.
- **Ejecución en sandbox:** Todo agente que ejecute `cargo` debe operar en entorno aislado sin acceso a secretos de producción.
