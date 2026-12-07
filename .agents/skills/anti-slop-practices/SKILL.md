---
name: anti-slop
description: Sistema Definitivo de Ingeniería Anti-Slop para Código, Arquitectura y Disciplina Lean (Modo Ponytail). Elimina patrones genéricos de IA en código TypeScript/JavaScript (18 reglas AST de Oxlint + 5 reglas Effect, no-widening, no-module-mocking, no reductores cuadráticos, comentarios // SAFETY:), higiene de comentarios de código e ingeniería Lean anti-sobreingeniería (Escalera de Decisión de 6 peldaños, primitivas nativas vs dependencias, niveles lite/full/ultra, /ponytail review, /ponytail audit, /ponytail debt con ponytail_debt.py y /ponytail gain). Todo el dominio de diseño UI/UX, accesibilidad WCAG, responsive, Web Vitals, móvil nativo y microcopy de interfaz ha sido migrado a la skill SSOT frontend-ui-ux-anti-slop (y la prosa editorial extensa a humanizer-unslop).
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# Sistema Definitivo de Ingeniería Anti-Slop (Código, AST e Ingeniería Lean)

> **Artesanía Sobre Valores por Defecto. Evidencia Sobre Suposiciones. El Cambio Más Pequeño y Completo.**
> Skill autoritativa para código TypeScript/JavaScript, reglas AST de Oxlint, higiene de comentarios de código e ingeniería Lean (Modo Ponytail).

> [!IMPORTANT]
> **Contrato de Delegación SSOT:**
> - **Diseño UI/UX, Visual, Accesibilidad WCAG 2.2, Responsive, Web Vitals, Seguridad Frontend, Móvil Nativo, Microcopy de Interfaz y Scripts Playwright/Contraste:** Migrados íntegramente a [`frontend-ui-ux-anti-slop`](../frontend-ui-ux-anti-slop/SKILL.md).
> - **Prosa Editorial Extensa, Landing Copy y Slop Score:** Delegados en [`humanizer-unslop`](../humanizer-unslop/SKILL.md).

---

## 1. Filosofía Fundamental

1. **Evidencia Estricta en AST para el Código:** Los tipos deben reflejar la realidad; nada de aserciones dobles (`as object as T`), nada de mockeo de módulos en lugar de costuras reales, y comentarios `// SAFETY:` obligatorios para aserciones no constantes.
2. **Higiene de Comentarios de Código:** Eliminar narraciones de IA, ecos obvios y banners ASCII preservando estrictamente invariantes arquitectónicas, de seguridad, concurrencia y licencias.
3. **El Cambio Más Pequeño y Completo (Disciplina Lean / Ponytail):** El mejor código es el código que nunca se escribe. Resuelve el problema al 100% deteniéndote en el primer peldaño viable de la Escalera de Decisión (reutilización local y primitivas nativas sobre paquetes inflados), prueba toda lógica no trivial con riesgo y registra simplificaciones deliberadas con `// shortcut:` o `// atajo:`.

---

## 2. Modos Operativos

1. **CODE REVIEW (`/ponytail review`):** Inspección de diffs/PRs en **6 dimensiones de código** (`Bug`, `Riesgo`, `Escala/Concurrencia`, `Tests Faltantes`, `Velocidad`, `Lean`) bajo la Regla del Caso Concreto, esquema de 4 partes y cierre `Veredicto / Lean / No comprobado`.
2. **CODE AUDIT (`/ponytail audit`):** Auditoría de solo lectura del repositorio completo (máximo 20 hallazgos priorizados en *Hay que arreglarlo*, *Conviene arreglarlo*, *Estaría bien*).
3. **LEAN / PONYTAIL (`lite` | `full` | `ultra` | `debt` | `gain` | `help`):** Ingeniería pragmática anti-sobreingeniería, escaneo de deuda técnica (`scripts/ponytail_debt.py`) y tablero empírico bajo la Frontera de Honestidad.
4. **AST / COMMENT HYGIENE:** Instalación/actualización del plugin Oxlint (`scripts/oxlint-installer.mjs`) y limpieza quirúrgica de comentarios bajo Barrera de Alcance.

---

## 3. Directorio de Referencias Autoritativas

| Dominio | Referencia Autoritativa | Cuándo Consultar |
| :--- | :--- | :--- |
| **Código y Reglas Oxlint AST** | [02-code-architecture-oxlint.md](references/02-code-architecture-oxlint.md) | Al escribir TypeScript/JavaScript, tipar límites de datos, escribir reductores, diseñar costuras de prueba y arquitectura Effect. |
| **Comentarios de Código** | [04-code-comment-hygiene.md](references/04-code-comment-hygiene.md) | Al limpiar comentarios en el código, retirar narraciones/banners de IA y preservar invariantes arquitectónicas, de seguridad y marcadores `shortcut:`/`atajo:`. |
| **Vendoring de Oxlint** | [09-oxlint-vendoring-migration.md](references/09-oxlint-vendoring-migration.md) | Al integrar el plugin AST anti-slop en proyectos, fijar dependencias y ejecutar actualizaciones con fusión de 3 vías. |
| **Ingeniería Lean & Ponytail** | [12-lean-engineering-ponytail.md](references/12-lean-engineering-ponytail.md) | Al aplicar la Escalera de Decisión (6 peldaños), primitivas nativas vs dependencias, niveles `lite/full/ultra`, ejemplos antes/después y Frontera de Honestidad. |
| **Revisión, Auditoría y Deuda** | [13-code-review-audit-debt.md](references/13-code-review-audit-debt.md) | Al ejecutar `/ponytail review`, `/ponytail audit` (6 dimensiones de ingeniería) o `/ponytail debt` (`ponytail_debt.py`). |
| **Contradicciones Pendientes** | [14-contradictions-pending-resolution.md](references/14-contradictions-pending-resolution.md) | Búfer de arbitraje (0 activas tras consolidar `CONTRA-AS-01`..`CONTRA-AS-06`). |

---

## 4. Herramientas y Scripts Ejecutables

- **`scripts/oxlint-installer.mjs`:** Copia las reglas AST de Oxlint integradas desde `assets/anti-slop/` hacia el proyecto destino y genera snippets de configuración:
  ```bash
  node .agents/skills/anti-slop-practices/scripts/oxlint-installer.mjs tools/oxlint/anti-slop
  ```
- **`scripts/ponytail_debt.py`:** Escáner CLI autónomo en Python 3 estándar (0 dependencias) que rastrea marcadores `shortcut:`, `atajo:`, `ponytail:` (o `--marker`), analiza techos operativos y disparadores de actualización, alerta `sin-disparador` y exporta en texto, JSON o Markdown:
  ```bash
  python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py
  python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --out PONYTAIL-DEBT.md
  ```

---

## 5. Dominio 1: Arquitectura de Código y Reglas AST de Oxlint

Gobernado por [references/02-code-architecture-oxlint.md](references/02-code-architecture-oxlint.md).

El plugin AST integrado (`assets/anti-slop/`) aplica 18 reglas genéricas y 5 reglas Effect:
1. `no-array-filter-map`: Rechaza cadenas adyacentes ansiosas de `.filter().map()`; usa iteradores perezosos, `flatMap()` o un reductor acumulador local.
2. `no-reduce-accumulator-copy`: Rechaza copias cuadráticas del acumulador (`Object.assign({}, acc)`, `acc.concat()`, `acc.slice()`); muta un acumulador local fresco.
3. `no-chained-type-assertions`: Rechaza `input as object as User`; valida en los límites mediante esquemas.
4. `no-conditional-empty-object-spread`: Rechaza `{ ...(cond ? { foo } : {}) }`.
5. `no-known-value-widening`: Rechaza descartar claves conocidas en `Record<string, Handler>`; usa `satisfies`.
6. `no-module-mocking`: Rechaza `vi.mock()` / `jest.mock()`; diseña costuras reales mediante inyección de dependencias.
7. `no-object-parameters`: Rechaza `param: object` en firmas de funciones.
8. `no-reflect-apply` y `no-reflect-get`: Rechaza llamadas reflectivas en favor de invocaciones y accesos tipados.
9. `no-runtime-typeof`: Rechaza comprobaciones ad-hoc de `typeof x === "string"` en lógica de dominio.
10. `no-shape-in-symbol-names`: Rechaza nombres con `*Shape` (`UserShape`).
11. `no-unknown-parameters`, `no-unknown-returns`, `no-unknown-type-aliases`: Rechaza diluir tipos mediante `unknown`.
12. `no-unsafe-dictionary-type`: Rechaza `Record<string, unknown>` y `Record<string, any>`.
13. `no-widen-then-assert`: Rechaza ampliar tipos a `unknown`/`any` para luego forzarlos con aserciones.
14. `require-readable-spacing`: Formato limpio de espaciado antes de estructuras de control y declaraciones multilínea.
15. `require-safety-comment-for-type-assertion`: Toda aserción de tipos no constante (`as Type`) requiere `// SAFETY: <justificación>`.
16. *Reglas Effect:* `no-manual-effect-error-tag`, `no-manual-tag-comparison`, `no-manual-tagged-construction`, `no-service-constructor-imports`, `prefer-effect-match`.

---

## 6. Dominio 2: Higiene de Comentarios de Código

Gobernado por [references/04-code-comment-hygiene.md](references/04-code-comment-hygiene.md).

- **Barrera de Alcance:** Modifica **ÚNICAMENTE** comentarios. Jamás alteres código ejecutable, sintaxis, formato o importaciones durante limpiezas de comentarios.
- **Eliminar Ruido:** Retira cabeceras ASCII (`// ======`), ecos obvios (`let count = 0 // inicializa count`), narraciones de flujo (`// Paso 1...`), etiquetas vacías (`// Lógica principal`), emojis decorativos y marcas de fin de bloque.
- **Preservación Inviolable:** NUNCA elimines comentarios que documenten lógica de negocio, compensaciones arquitectónicas, invariantes de seguridad, concurrencia/mutexes, protocolos, justificaciones `// SAFETY:`, marcadores `// shortcut:`/`// atajo:` o licencias legales.

---

## 7. Dominio 3: Ingeniería Lean, Revisión de Código y Deuda Técnica (Modo Ponytail)

Gobernado por [references/12-lean-engineering-ponytail.md](references/12-lean-engineering-ponytail.md) y [references/13-code-review-audit-debt.md](references/13-code-review-audit-debt.md).

- **La Escalera de Decisión (6 Peldaños):** Detente en el primero que resuelva el 100%: (1) ¿Hace falta que exista? (2) ¿Ya existe en este código base? (3) ¿Lo hace la librería estándar o plataforma (`<dialog>`, `structuredClone`, `Intl`, `URLSearchParams`, `IntersectionObserver`, `Object.groupBy`)? (4) ¿Existe una dependencia ya instalada? (5) ¿Puede ser una sola línea clara? (6) Mínimo absoluto de código que funcione.
- **Reglas de Ejecución:** Perezoso con la solución, nunca con el cambio (actualiza callers, tests y fixtures); eliminar supera a añadir; corrige bugs de raíz; prueba toda lógica no trivial con riesgo; marca simplificaciones deliberadas con `// shortcut: <techo>, <disparador>` o `// atajo: <techo>, <disparador>`.
- **Niveles Operativos (`PONYTAIL_DEFAULT_MODE`):** `lite`, `full` (por defecto), `ultra`, `off`.
- **Cierre de Entrega:** Emite el cierre compacto de 1–2 líneas (`Qué se omitió o no se comprobó` + `Riesgos que el usuario debe conocer`) o el cierre `Veredicto / Lean / No comprobado` en revisiones/auditorías de código.
