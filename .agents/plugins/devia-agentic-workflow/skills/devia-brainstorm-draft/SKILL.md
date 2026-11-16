---
name: devia-brainstorm-draft
version: 1.0.0
description: Macro-Skill de Fase 1 para Devia Agentic Workflow. Conduce la ideación estratégica, debate socrático anti-complacencia y diagnóstico de bugs (RCA 5-Whys). Implementa el protocolo Artifact-First escribiendo de inmediato 'docs/briefs/concepts_brief_<slug>.md' con el Catecismo de Heilmeier, Matriz de Contradicciones TRIZ, The Alternatives Rule y fronteras de Clean Architecture. Ejecuta un gate de auditoría con subagente stateless (Goldfish Critique) antes de consolidar el brief.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# 💡 devia-brainstorm-draft — Fase 1: Ideación & Diagnóstico

Esta habilidad gobierna el nacimiento de cualquier iniciativa técnica en el repositorio (nueva funcionalidad, refactorización o corrección de fallo). Erradica la complacencia artificial (*anti-sycophancy*), prohíbe el volcado masivo de texto en el chat (*Artifact-First*) y garantiza que el artefacto resultante sea 100% interoperable con la Fase 2 (`devia-plan-suite-creator`).

---

## 📋 Flujo de Ejecución en 5 Pasos

```
[ Entrada del Usuario ]
          │
          ▼
Paso 1: Clasificación de Modo (Feature vs Bug/RCA)
          │
          ▼
Paso 2: Diálogo Socrático Ágil & Exploración de Casos Borde
          │
          ▼
Paso 3: Creación Inmediata de 'docs/briefs/concepts_brief_<slug>.md'
          │
          ▼
Paso 4: Gate de Auditoría Stateless (Subagente Goldfish Critique)
          │
          ▼
Paso 5: Ajuste del Brief & Confirmación del Usuario para Fase 2
```

---

### Paso 1: Clasificación de Modo de Ingesta (Dual-Mode Intake)
Al recibir la petición del usuario, determina el modo operativo:
- **Modo Feature / Estrategia:** El usuario desea construir algo nuevo, extender una capacidad o refactorizar un módulo existente.
- **Modo Bug / RCA:** El usuario reporta un comportamiento anómalo, un fallo de producción o una regresión.

### Paso 2: Diálogo Socrático Ágil
Consulta las referencias:
- [`references/socratic-brainstorming.md`](references/socratic-brainstorming.md)
- [`references/clean-architecture-invariants.md`](references/clean-architecture-invariants.md)

Formula de 1 a 3 preguntas estratégicas para:
1. Clarificar el objetivo real sin jerga vacía.
2. Identificar casos borde críticos (concurrencia, entradas vacías, desconexiones, volúmenes de datos).
3. Evaluar alternativas arquitectónicas preliminares.

### Paso 3: Redacción del Artefacto (Protocolo Artifact-First)
No viertas el documento completo en el chat.
1. Crea el directorio si no existe: `docs/briefs/`.
2. Escribe directamente el archivo: `docs/briefs/concepts_brief_<slug>.md` siguiendo estrictamente la plantilla de [`references/concepts-brief-template.md`](references/concepts-brief-template.md).
3. Completa con rigor:
   - **Catecismo de Heilmeier:** Consulta [`references/heilmeier-catechism.md`](references/heilmeier-catechism.md).
   - **Matriz de Contradicciones TRIZ:** Consulta [`references/triz-contradictions.md`](references/triz-contradictions.md).
   - **The Alternatives Rule (Obligatoria):** Documenta 2 o 3 enfoques rechazados con su evidencia técnica según [`references/the-alternatives-rule.md`](references/the-alternatives-rule.md).
   - **Si es Modo Bug:** Aplica la metodología de [`references/bug-rca-methodology.md`](references/bug-rca-methodology.md) y completa los 5 Whys.

### Paso 4: Gate de Auditoría Stateless (Subagente Goldfish Critique)
Para evitar que el agente califique con complacencia su propio trabajo (*grading your own homework*), lanza un subagente de auditoría de solo lectura:

```markdown
invoke_subagent(
  TypeName: "research",
  Role: "Goldfish Adversarial Reviewer",
  Prompt: "Realiza una auditoría crítica y fría en modo stateless del brief ubicado en 'docs/briefs/concepts_brief_<slug>.md'.
           1. Evalúa si el Catecismo de Heilmeier tiene ambigüedades o asume magia técnica sin explicar el cómo.
           2. Revisa si la resolución TRIZ realmente supera la contradicción o si cayó en un compromiso mediocre.
           3. Verifica si The Alternatives Rule incluye razones técnicas empíricas o justificaciones superficiales.
           4. Si es un bug, valida si el análisis de 5 Whys llegó a la causa raíz sistémica o se quedó en el síntoma.
           Devuelve una lista concisa de puntos ciegos detectados y recomendaciones concretas."
)
```

### Paso 5: Ajuste y Entrega
1. Incorpora los hallazgos del subagente en la Sección 7 del brief (`concepts_brief_<slug>.md`).
2. Actualiza el estado en el header a `Goldfish-Audited`.
3. Presenta al usuario un resumen ultra-conciso (3 viñetas) con el enlace directo al archivo `docs/briefs/concepts_brief_<slug>.md` y solicita su visto bueno para activar la **Fase 2 (`devia-plan-suite-creator`)**.
