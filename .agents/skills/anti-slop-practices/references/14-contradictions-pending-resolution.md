# Registro de Contradicciones Técnicas Pendientes de Resolución (Búfer de Ingesta)

> **Estado del Backlog:** **0 CONTRADICCIONES ACTIVAS REGISTRADAS (COLA LIMPIA).**  
> **Área:** Búfer de Detección, Aislamiento y Arbitraje de Divergencias de `anti-slop-practices` (UI/Visual, Oxlint AST, Microcopy, Comentarios, Accesibilidad, Rendimiento e Ingeniería Lean/Ponytail).  
> **Skill Portadora:** `anti-slop-practices`  
> **Gobernanza:** Las **6 contradicciones históricas (`CONTRA-AS-01` a `CONTRA-AS-06`)** detectadas durante la absorción de `ponytail-practices` (2026-12-06) fueron arbitradas con el usuario, consolidadas íntegramente en `SKILL.md`, `AGENTS.md` y las referencias `02`, `05`, `12` y `13`, y purgadas de la cola activa.

---

## 1. Estado Actual de la Cola de Contradicciones

*Sin contradicciones activas pendientes de arbitraje.*

### Historial de Resoluciones Consolidadas (2026-12-06)

| ID | Tema Arbitrado | Resolución Consolidada en SSOT | Archivos Actualizados |
| :--- | :--- | :--- | :--- |
| **`CONTRA-AS-01`** | Cierre de entrega (4 Bloques vs. 1–2 líneas) | Enrutamiento por alcance: Puerta de Entrega en 4 Bloques para UI/Frontend/FullStack completos; cierre compacto de 1–2 líneas (*Qué se omitió* + *Riesgos*) para código puro, bugfixes quirúrgicos o modo Ponytail explícito. | `SKILL.md` §11, `AGENTS.md` Dir. 9, `12` §1 |
| **`CONTRA-AS-02`** | Alcance de R-02 (guion largo) en documentación interna | Aplicación estricta y uniforme de R-02 en toda la documentación de la skill (incluyendo encabezados de `AGENTS.md`, `SKILL.md` y referencias `12`–`14`), reemplazando guiones largos por dos puntos o paréntesis. | `AGENTS.md` L1, `12`, `13`, `14` |
| **`CONTRA-AS-03`** | Austereza nativa vs. Artesanía visual (R-20, R-25, R-34) | Precedencia contextual bajo R-31 (Purpose-Gate): primitivas nativas por defecto en herramientas internas/prototipos/Ponytail; componente custom permitido en productos con marca/tema exigente con justificación R-31 de 1 línea y cumplimiento WCAG/teclado. | `12` §2 y §6.1 |
| **`CONTRA-AS-04`** | Doble taxonomía de auditoría (`AUDIT ONLY` vs. `/ponytail audit`) | Enrutamiento dual por dominio: `AUDIT UI` (0–24, 6 dimensiones UX, `anti-slop/visits/`) para interfaces; `CODE REVIEW` / `CODE AUDIT` (6 dimensiones ingeniería, máx. 20 hallazgos) para diffs, PRs y repos; ambos en secciones separadas para FullStack. | `SKILL.md` §2, `13` §4 |
| **`CONTRA-AS-05`** | Trampa de foco en modales (`<dialog>` vs. `trapFocus()`) | Jerarquía explícita: `<dialog>.showModal()` nativo como primera opción para modales estándar; `trapFocus()` como fallback exclusivo para contenedores no-`<dialog>` (drawers, menús móviles, popovers custom). | `05` §2.2, `12` §5.1 |
| **`CONTRA-AS-06`** | Evicción LRU/TTL y validación de fronteras en ejemplos | Regla de doble capa: snippets históricos del benchmark intactos en `12` §6; en `12` §5 se exige `// shortcut:` en el rate limiter en memoria y se usa el esquema Zod/ArkType existente (peldaño 4) en proyectos TS en lugar de regex manuales. | `02` §1, `12` §5.8 y §5.11 |

---

## 2. Protocolo de Ingesta y Arbitraje para Futuras Contradicciones

Toda nueva discrepancia detectada entre reglas visuales, AST de Oxlint, accesibilidad, rendimiento o ingeniería Lean debe seguir este flujo:
1. **Detección y Registro:** Asignar ID secuencial (`CONTRA-AS-07`, etc.) con citas literales y rutas exactas (`archivo:línea`).
2. **Aislamiento Preventivo:** No aplicar parches silenciosos ni ocultar la divergencia.
3. **Análisis Forense:** Contrastar evidencia empírica, estándares W3C/WCAG, reglas AST y benchmarks reproducibles.
4. **Resolución y Consolidación en SSOT:** Actualizar las referencias `01`–`13` y los scripts afectados tras validación del usuario.
5. **Sanitización del Búfer:** Purgar la entrada resuelta de este documento manteniendo la cola limpia.
