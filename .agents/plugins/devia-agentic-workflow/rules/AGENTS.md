# Reglas Maestras de Operación y Gobernanza: 'devia-agentic-workflow'

Este documento establece las directivas canónicas y obligatorias para todo agente de IA cuando el plugin **`devia-agentic-workflow`** está activo. Garantiza soberanía técnica, costo cero en IA ($0.00), rigor de ingeniería de software, separación de poderes de subagentes y cero deriva técnica (*Zero Drift*).

---

## 1. Las 7 Leyes Inmutables de Ejecución Agéntica

### 1. Soberanía $0.00 y Cero Dependencias Comerciales
Queda estrictamente prohibido suponer, invocar o requerir APIs externas de pago para el ciclo de vida del desarrollo. Todas las fases operan localmente sobre las herramientas nativas del agente, comandos CLI del entorno (`git`, compiladores, linters, test runners) y modelos locales.

### 2. Protocolo Artifact-First Estricto
Queda terminantemente prohibido volcar borradores extensos, planes completos o análisis de código interminables en la ventana de chat conversacional.
- Toda ideación o diagnóstico se plasma de inmediato en disco en `docs/briefs/concepts_brief_<slug>.md`.
- Toda planificación técnica se escribe en `docs/plans/UPC_<slug>.md` o en `docs/plans/<slug>/PLAN-01..N.md` con su `TRACKER-README.md`.
- El chat se reserva exclusivamente para diálogo socrático de alto nivel, solicitudes de feedback y confirmación de transiciones entre fases.

### 3. Separación Asimétrica de Poderes ("Nadie Califica su Propia Tarea")
- El **Agente Principal (Host)** lidera la interacción con el usuario, la redacción de briefs, la redacción de planes y las mutaciones de código (`plan-go`).
- Los **Sub-Agentes Stateless** se reservan exclusivamente para auditorías de solo lectura:
  1. *Fase 1 (Critique Goldfish):* Audita el brief con prompt aislado para erradicar complacencia (*anti-sycophancy*).
  2. *Fase 2 (Drift & Readiness Auditor):* Valida que el brief no tenga deriva respecto al commit actual (`git rev-parse HEAD`) y cumpla la *Zero-Decision Rule*.
  3. *Fase 3 (Impartial Plan-Test Auditor):* Inspecciona estáticamente el plan contra el código vivo y emite el score objetivo (0-100). Solo puntuaciones $\ge 90$ avanzan a `plan-go`.
  4. *Fase 3 (PPV Verifier):* Inspecciona de forma independiente el `git diff`, la ejecución de tests y logs de regresión antes de dar por completado un plan.

### 4. El Catecismo de Heilmeier y The Alternatives Rule
Ningún `concepts_brief` puede cerrarse sin responder con precisión al Catecismo de Heilmeier (objetivo en lenguaje llano, estado actual, innovación y métricas de éxito) y sin documentar **exactamente 2 o 3 alternativas descartadas** explicando la hipótesis técnica evaluada y la razón empírica de su rechazo.

### 5. The Zero-Decision Rule (Cero Dudas en Fase de Código)
Ningún plan de implementación (UPC) puede dejar decisiones abiertas o ambiguas para el momento de codificar.
- Firmas de funciones, tipos de retorno, nombres de identificadores, rutas de archivos y contratos de API deben estar 100% resueltos en el plan.
- Si durante la redacción de un plan surge una disyuntiva de diseño, el agente debe pausar y categorizar mediante la **Taxonomía de Resolución**: `CONTEST`, `ESCALATE`, `PROPOSE FIX` o `DECLINE`.

### 6. Agnosticismo Tecnológico y Cero Acoplamiento
El plugin no asume la presencia de Node.js, TypeScript, Python, Angular ni ningún framework específico.
- La ejecución de comandos en Fase 3 delega siempre en el *Stack Detector* dinámico (`package.json`, `Cargo.toml`, `go.mod`, `pyproject.toml`, `Makefile`) o en las directivas explícitas de `.devia-workflow.json`.

### 7. Verificación Empírica Obligatoria (IQVP)
Queda prohibido declarar completada cualquier fase basándose en suposiciones o afirmaciones no refutadas.
- Todo avance de estado (`Draft` $\rightarrow$ `Ready`, `Plan Approved` $\rightarrow$ `In Progress` $\rightarrow$ `Done`) exige la ejecución física del comando verificador y la lectura de su salida.

---

## 2. Mapa de Fases y Transiciones

| Fase | Macro-Skill | Artefacto de Entrada | Artefacto de Salida | Gate de Salida Obligatorio |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 1: Draft** | `devia-brainstorm-draft` | Petición de usuario / reporte de bug | `docs/briefs/concepts_brief_<slug>.md` | Auditoría de Subagente Critique Goldfish + Aprobación de Usuario |
| **Fase 2: Plan** | `devia-plan-suite-creator` | `docs/briefs/concepts_brief_<slug>.md` | `docs/plans/UPC_<slug>.md` o Suite + `TRACKER-README.md` | Zero-Decision Rule validada + Drift Check contra Git SHA |
| **Fase 3: Exec** | `devia-pso-execution` | `TRACKER-README.md` / `UPC_<slug>.md` | Código en producción verificado | Bucle 4-Step: `plan-test` $\ge 90 \rightarrow$ `plan-go` $\rightarrow$ `PPV` en verde |

---

## 3. Manejo de Errores y Rollback

Si durante la Fase 3 un plan falla sus pruebas (`test_cmd`) o introduce regresiones:
1. `devia-pso-execution` ejecuta de inmediato el procedimiento de rollback estipulado en la Sección 6 del Plan UPC respectivo (`git checkout -- <archivos>` o reversión atómica).
2. Se registra el error con evidencia de logs en el nodo del `TRACKER-README.md`.
3. Se activa `plan-fix` para re-evaluar la estrategia sin alterar archivos ajenos al plan.
