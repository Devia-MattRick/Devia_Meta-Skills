---
name: devia-plan-suite-creator
version: 1.0.0
description: Macro-Skill de Fase 2 para Devia Agentic Workflow. Recibe 'docs/briefs/concepts_brief_<slug>.md' y ejecuta un pipeline integrado en 2 pasos. Paso 1 evalúa pre-vuelo (Git HEAD SHA Drift Check, The Zero-Decision Rule y Taxonomía de Resolución CONTEST/PROPOSE FIX). Paso 2 decide automáticamente el alcance (Plan Único UPC_<slug>.md vs Suite Modular con DAG y TRACKER-README.md) bajo el estándar UPC v7.0 con scoring IQVP >= 90.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# 📐 devia-plan-suite-creator — Fase 2: Evaluación & Planificación

Esta habilidad procesa el brief consolidado de la Fase 1 (`docs/briefs/concepts_brief_<slug>.md`), verifica que la base de código viva no haya sufrido desviaciones desde su redacción, erradica cualquier decisión técnica diferida (*The Zero-Decision Rule*) y redacta la suite de implementación determinista bajo el estándar **UPC v7.0**.

---

## 📋 Flujo de Ejecución en 2 Pasos

```
[ docs/briefs/concepts_brief_<slug>.md ]
                   │
                   ▼
  PASO 1: ADVERSARIAL REVIEW GATE & DRIFT CHECK
  • Captura Git Commit SHA actual
  • Valida existencia y estado real de archivos
  • Aplica The Zero-Decision Rule
  • Resuelve discrepancias vía Taxonomía (CONTEST / PROPOSE FIX)
  • Lanza Subagente Stateless: Drift & Readiness Auditor
                   │
                   ▼
  PASO 2: GENERACIÓN DE PLANES UPC v7.0
  • Evalúa alcance según 'multi-module-scoping.md'
  • Opción A: Plan Único -> 'docs/plans/UPC_<slug>.md'
  • Opción B: Suite Modular -> 'docs/plans/<slug>/PLAN-01..N.md' + 'TRACKER-README.md'
  • Inyecta IQVP F3, Caller Mapping, Diffs Exactos y Rollback
                   │
                   ▼
[ Listo para Fase 3: devia-pso-execution ]
```

---

### Paso 1: Adversarial Review Gate & Drift Check

Consulta las referencias:
- [`references/drift-check-protocol.md`](references/drift-check-protocol.md)
- [`references/zero-decision-standard.md`](references/zero-decision-standard.md)
- [`references/resolution-taxonomy.md`](references/resolution-taxonomy.md)

1. **Captura del Commit SHA:**
   Ejecuta `git rev-parse HEAD` y verifica si coincide con el commit base registrado en el brief.
2. **Inspección de Archivos Afectados:**
   Comprueba que los archivos, funciones o clases referenciadas en el brief existan en el árbol de trabajo actual.
3. **Auditoría de Cero Decisiones:**
   Verifica que no existan nombres genéricos, comentarios `// TODO`, firmas incompletas ni tipos sueltos.
4. **Gate de Subagente (Drift & Readiness Auditor):**
   Lanza un subagente stateless para auditar la preparación del brief:
   ```markdown
   invoke_subagent(
     TypeName: "research",
     Role: "Zero-Decision Drift Auditor",
     Prompt: "Audita el archivo 'docs/briefs/concepts_brief_<slug>.md' contra el commit HEAD actual.
              1. Comprueba si los archivos citados existen y no fueron modificados de forma incompatible.
              2. Aplica la Zero-Decision Rule: ¿deja el brief decisiones de tipos, nombres o rutas al programador?
              3. Si detectas contradicciones, clasifícalas en CONTEST, PROPOSE FIX o DECLINE.
              Devuelve el reporte determinista con el veredicto de preparación."
   )
   ```

---

### Paso 2: Generación Dinámica de Planes UPC v7.0

Consulta las referencias:
- [`references/multi-module-scoping.md`](references/multi-module-scoping.md)
- [`references/upc-v7-standard.md`](references/upc-v7-standard.md)
- [`references/tracker-dag-standard.md`](references/tracker-dag-standard.md)

1. **Decisión de Alcance:**
   - Si $\le 3$ archivos y dentro de 1 o 2 capas de Clean Architecture $\rightarrow$ **Plan Único (`UPC_<slug>.md`)**.
   - Si $> 3$ archivos o cruza múltiples capas $\rightarrow$ **Suite Modular (`docs/plans/<slug>/`)**.
2. **Redacción de Planes:**
   - Escribe el plan (o los planes) en disco siguiendo estrictamente la plantilla de [`references/upc-v7-standard.md`](references/upc-v7-standard.md).
   - Obligatorio: Tabla de suposiciones IQVP F3 validadas con comandos reales.
   - Obligatorio: Mapeo de invocadores aguas arriba y aguas abajo.
   - Obligatorio: Diffs proyectados exactos y procedimiento de rollback atómico.
3. **Construcción del DAG (Si es Suite Modular):**
   - Redacta `docs/plans/<slug>/TRACKER-README.md` con el diagrama Mermaid del flujo de ejecución y la tabla de estados.

---

### Cierre y Traspaso
Informa al usuario de la finalización de la Fase 2, enlaza el o los planes creados, reporta el score predictivo IQVP ($\ge 90$) y queda listo para activar **Fase 3 (`devia-pso-execution`)**.
