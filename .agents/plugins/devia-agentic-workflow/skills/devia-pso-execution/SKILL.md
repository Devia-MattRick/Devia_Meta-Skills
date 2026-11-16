---
name: devia-pso-execution
version: 1.0.0
description: Macro-Skill de Fase 3 para Devia Agentic Workflow. Orquesta la ejecución de planes UPC mediante un bucle determinista de 4 pasos (plan-test imparcial con score >= 90 -> plan-fix -> plan-go atómico -> PPV post-verificación). Descubre dinámicamente comandos de compilación, linter y tests para cualquier tecnología (Node, Rust, Go, Python, Make) con fallback a '.devia-workflow.json'. Coordina subagentes de solo lectura para garantizar que nadie evalúe ni certifique su propio código.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# ⚡ devia-pso-execution — Fase 3: Orquestación, Ejecución & Verificación

Esta habilidad toma los planes aprobados de la Fase 2 (un Plan Único `docs/plans/UPC_<slug>.md` o una Suite Modular gobernada por `docs/plans/<slug>/TRACKER-README.md`) y conduce la implementación física en código vivo bajo un bucle determinista sin regresiones.

---

## 📋 Flujo de Ejecución Canónico

```
[ TRACKER-README.md / UPC_<slug>.md ]
                   │
                   ▼
  PASO 0: DESCUBRIMIENTO AGNÓSTICO DE ENTORNO
  • Inspección de raíz (package.json, Cargo.toml, go.mod, etc.)
  • Configuración de: build_cmd, test_cmd, lint_cmd, typecheck_cmd
                   │
                   ▼
  BUCLE DETERMINISTA DE 4 PASOS (POR CADA NODO DEL DAG)
  ┌────────────────────────────────────────────────────────┐
  │  1. plan-test (Subagente Imparcial de Solo Lectura)    │
  │     Audita plan contra código vivo. Exige Score >= 90  │
  │     ↳ Si < 90: Activa 2. plan-fix (Autocorrección)     │
  │                                                        │
  │  3. plan-go (Agente Principal)                         │
  │     Edición de código capa por capa (L1 -> L5)         │
  │     Compilación continua en caliente                   │
  │                                                        │
  │  4. PPV - Post-Plan Verification (Subagente Auditor)   │
  │     Git diff audit + Full test suite + No regresiones  │
  │     ↳ Actualiza nodo en TRACKER a [DONE]               │
  └────────────────────────┬───────────────────────────────┘
                           │
                           ▼
  [ Todos los nodos completados -> 100% Verificado en Verde ]
```

---

### Paso 0: Descubrimiento Agnóstico de Entorno (Stack Detector)

Consulta [`references/stack-detector.md`](references/stack-detector.md) y [`references/workflow-manifest-schema.json`](references/workflow-manifest-schema.json).

1. Comprueba si existe `.devia-workflow.json` en la raíz. Si existe, carga sus comandos.
2. Si no existe, analiza los archivos de bloqueo (`pnpm-lock.yaml`, `Cargo.toml`, `go.mod`, `poetry.lock`, `uv.lock`, `Makefile`) e infiere automáticamente los comandos canónicos.
3. Ejecuta una prueba rápida de liveness del entorno (ej. `{test_cmd} --help` o `git status`).

---

### Bucle de Ejecución por Plan (Nodos del DAG)

Para cada plan en estado `[READY]` del `TRACKER-README.md`:

#### 1. Gate de Auditoría Previa: `plan-test`
Consulta [`references/plan-test-rubric.md`](references/plan-test-rubric.md).
Lanza un subagente stateless para calificar el plan:
```markdown
invoke_subagent(
  TypeName: "research",
  Role: "Impartial Plan-Test Auditor",
  Prompt: "Audita con frialdad y rigor el plan en 'docs/plans/<ruta/plan>.md' contra los archivos vivos del repositorio.
           Aplica la rúbrica determinista de 100 puntos:
           - Rutas y existencia física (20 pts)
           - Tipos, firmas y exhaustividad (25 pts)
           - Zero-Decision Rule y ausencia de TODOs (25 pts)
           - Caller Mapping e impacto aguas arriba/abajo (15 pts)
           - Procedimiento de Rollback y test ejecutable (15 pts)
           Devuelve el Score numérico exacto (0-100), las deducciones aplicadas y el Veredicto final."
)
```
- **Si Score $\ge 90$:** Avanza inmediatamente a `plan-go`.
- **Si Score $< 90$:** Activa el bucle `plan-fix`.

#### 2. Autocorrección: `plan-fix`
Consulta [`references/plan-fix-loop.md`](references/plan-fix-loop.md).
- El agente ajusta el plan en disco atacando exclusivamente las deducciones reportadas por el subagente.
- Re-ejecuta `plan-test` hasta alcanzar la certificación $\ge 90$.

#### 3. Implementación de Código: `plan-go`
Consulta [`references/plan-go-discipline.md`](references/plan-go-discipline.md).
- El agente principal edita los archivos en disco siguiendo los diffs proyectados en el plan.
- Ejecuta compilaciones intermedias (`build_cmd` / `typecheck_cmd`) para validar sintaxis y tipos capa por capa.

#### 4. Certificación Post-Plan: `PPV`
Consulta [`references/ppv-audit-protocol.md`](references/ppv-audit-protocol.md).
Lanza un subagente independiente para verificar el cierre:
```markdown
invoke_subagent(
  TypeName: "research",
  Role: "Independent PPV Verifier",
  Prompt: "Certifica el cierre de la implementación del plan 'docs/plans/<ruta/plan>.md'.
           1. Inspecciona 'git status' y verifica que no existan archivos basura ni no rastreados.
           2. Revisa 'git diff' y confirma que los cambios coinciden con el plan sin código espurio.
           3. Ejecuta '{test_cmd}' y valida que el 100% de la suite de pruebas esté pasando en verde.
           4. Ejecuta '{lint_cmd}' y '{typecheck_cmd}' y valida cero advertencias.
           Emite el dictamen de APROBACIÓN o RECHAZO."
)
```
- Con el dictamen en verde, actualiza el estado en `TRACKER-README.md` a `[DONE]` y habilita los nodos subsecuentes en el DAG.

---

### Cierre de Suite
Cuando todos los nodos del `TRACKER-README.md` alcanzan el estado `[DONE]`:
1. Ejecuta la suite de pruebas completa del proyecto una vez más para descartar regresiones globales.
2. Presenta al usuario el informe consolidado de la suite con el resumen de cambios aplicados y el estado limpio del árbol de Git.
