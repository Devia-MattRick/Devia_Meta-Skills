# ⚡ Devia Agentic Workflow — Universal Tri-Phasic Engineering Suite

Plugin oficial agnóstico y soberano de ingeniería agéntica para **Google Antigravity**. Orquesta el ciclo de vida completo de desarrollo de software — desde la primera chispa de una idea o el reporte de un fallo hasta la verificación y despliegue en código vivo — sin dependencias externas, sin proveedores de pago ($0.00 Cost) y con total compatibilidad multi-lenguaje (Node.js, Python, Go, Rust, C++, Make).

---

## 🏛️ Arquitectura Tri-Fásica

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        DEVIA-AGENTIC-WORKFLOW (PLUGIN GLOBAL)                          │
└────────────────────────────────────────────────────────────────────────────────────────┘
                                      │
         ┌────────────────────────────┼────────────────────────────┐
         ▼                            ▼                            ▼
  [ FASE 1: DRAFT ]            [ FASE 2: PLAN ]             [ FASE 3: EXEC ]
devia-brainstorm-draft      devia-plan-suite-creator       devia-pso-execution
──────────────────────      ────────────────────────       ───────────────────
• Dual-Mode Intake          • Adversarial Review Gate      • Dynamic Stack Discovery
  (Feature vs Bug/RCA)      • HEAD SHA Drift Check           (Node, Python, Go, Rust)
• Heilmeier Catechism       • Zero-Decision Rule           • Deterministic Loop:
• TRIZ Contradictions       • Taxonomía CONTEST/FIX          plan-test (Impartial >=90)
• The Alternatives Rule     • Auto-Scope (Single / Suite)      ↳ plan-fix (Self-Correction)
• Goldfish Critique Gate    • UPC v7.0 + DAG Tracker           ↳ plan-go (Atomic Code Edit)
         │                            │                        ↳ PPV (Audit & Diff Check)
         ▼                            ▼                            │
concepts_brief_<slug>.md     UPC_<slug>.md / Suite + DAG           ▼
                                                           Production Code Verified
```

---

## 🚀 Las 3 Macro-Skills

### 1. `devia-brainstorm-draft` (Fase 1: Ideación & Diagnóstico)
- **Dual-Mode Intake:** Procesa tanto nuevas ideas/funcionalidades como reportes de fallos o incidentes (RCA 5-Whys).
- **Catecismo de Heilmeier:** Planteamiento del problema en lenguaje claro, sin jerga artificial.
- **Matriz de Contradicciones TRIZ:** Resolución de compromisos técnicos (ej. velocidad vs. consumo de memoria) mediante principios inventivos.
- **The Alternatives Rule:** Documentación obligatoria de 2 o 3 alternativas descartadas y el motivo técnico de su rechazo.
- **Protocolo Artifact-First:** El borrador se escribe directamente en `docs/briefs/concepts_brief_<slug>.md`.
- **Auditoría Stateless (Goldfish):** Un subagente de solo lectura audita el borrador para erradicar sesgo de complacencia (*anti-sycophancy*).

### 2. `devia-plan-suite-creator` (Fase 2: Evaluación & Planificación)
- **Review & Drift Gate:** Comprueba que el brief siga alineado con el commit exacto actual (`git rev-parse HEAD`).
- **Zero-Decision Rule:** Prohíbe dejar decisiones técnicas abiertas para el momento de codificar (firmas, tipos, nombres y rutas deben estar 100% resueltos).
- **Taxonomía de Resolución:** Categoriza discrepancias en `CONTEST`, `ESCALATE`, `PROPOSE FIX` o `DECLINE`.
- **Auto-Scoping UPC v7.0:** Genera automáticamente un Plan Único (`docs/plans/UPC_<slug>.md`) para alcances simples o una Suite Modular (`docs/plans/<slug>/PLAN-01..N.md` + `TRACKER-README.md` con Grafo Acíclico Dirigido DAG) para alcances complejos.

### 3. `devia-pso-execution` (Fase 3: Orquestación & Verificación)
- **Agnostic Stack Discovery:** Detecta en caliente el entorno y comandos (`package.json`, `Cargo.toml`, `go.mod`, `pyproject.toml`, `Makefile`) con soporte para override en `.devia-workflow.json`.
- **Bucle Determinista de 4 Pasos:**
  1. `plan-test`: Subagente auditor imparcial califica el plan contra el código real (exige score $\ge 90$).
  2. `plan-fix`: Autocorrección si el score es menor a 90.
  3. `plan-go`: Implementación atómica de código capa por capa.
  4. `PPV`: Subagente independiente ejecuta la suite de tests, audita `git diff`, verifica ausencia de regresiones y marca el nodo como `[DONE]` en el DAG.

---

## ⚙️ Configuración Opcional: `.devia-workflow.json`

Coloca este archivo en la raíz de tu proyecto para personalizar comandos y rutas:

```json
{
  "project_name": "mi-proyecto",
  "commands": {
    "build": "pnpm run build",
    "test": "pnpm test",
    "lint": "pnpm run lint",
    "typecheck": "pnpm run typecheck"
  },
  "paths": {
    "briefs_dir": "docs/briefs",
    "plans_dir": "docs/plans"
  },
  "quality_gates": {
    "plan_test_min_score": 90,
    "require_clean_git_diff": true
  }
}
```

---

## 🔒 Reglas Constitucionales y Gobernanza

Consulta [`rules/AGENTS.md`](file:///k:/Devia_Meta-Skills/.agents/plugins/devia-agentic-workflow/rules/AGENTS.md) para las directivas inmutables de ejecución, separación de poderes de subagentes y soberanía $0.00.
