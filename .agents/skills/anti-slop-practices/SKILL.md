---
name: anti-slop
description: Sistema Definitivo de Ingeniería Anti-Slop para Desarrolladores FullStack y Agentes de Código de IA. Fusiona, unifica y reemplaza todos los repositorios anti-slop previos y absorbe el modo Ponytail (Ingeniería Lean / senior dev perezoso). Elimina patrones genéricos de IA en diseño de UI/Visual Web y Móvil Nativo/Cross-Platform (40 reglas, detector estático ui-detect.js de 33 reglas, Estándar de Artesanía C-1..C-5, Fórmula de Dirección en 5 Líneas, Pipeline de Rediseño en 9 Pasos, Quiet Chrome, Ley del Radio Anidado, Selectores de Vitalidad, Puerta de Entrega, memoria .anti-slop/chart.md y scoring 0-24), código y arquitectura TypeScript/JavaScript (18 reglas AST de Oxlint, no-widening, no-module-mocking, no reductores cuadráticos, reglas Effect, comentarios de seguridad), ingeniería Lean y anti-sobreingeniería (Escalera de Decisión de 6 peldaños, primitivas nativas vs dependencias, niveles lite/full/ultra, revisión de código /ponytail review, auditoría de repositorio /ponytail audit, libro mayor de deuda técnica /ponytail debt con ponytail_debt.py y tablero empírico /ponytail gain), microcopy de interfaz (R-15 CTAs orientados a la acción, R-02 sin guiones largos en UI, sentence case y sin emojis en navbar; delegando la redacción extensa en humanizer-unslop), higiene de comentarios de código en codebase, accesibilidad WCAG 2.2, diseño adaptable, rendimiento Web Vitals y herramientas Playwright (snapshot y story video).
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# Sistema Definitivo de Ingeniería Anti-Slop

> **Un Filtro, No una Guía de Estilo. Artesanía Sobre Valores por Defecto. Evidencia Sobre Suposiciones.**
> El sistema único, autoritativo y unificado que gobierna UI, código TypeScript/JavaScript, microcopy de componentes, comentarios de código, accesibilidad, maquetación móvil y rendimiento en todos los proyectos de software.

---

## 1. Resumen Ejecutivo y Filosofía Fundamental

Los asistentes de programación basados en IA recurren habitualmente a patrones predecibles de sus datos de entrenamiento: degradados genéricos azul-púrpura, tarjetas flotantes idénticas, palabras de moda vacías, números inventados, cadenas ansiosas de filter-map, reductores cuadráticos y blanqueo de tipos.

`anti-slop` establece un estándar riguroso de ingeniería:
1. **"No ser slop" es el suelo, no la meta:** Eliminar el contenido genérico deja un vacío; el diseño intencional, la evidencia específica y la voz humana deben añadirse deliberadamente.
2. **Técnica con Propósito (R-31 Regla Clave):** Las técnicas (gradientes, glassmorphism, sombras, bento grids) son herramientas. Están prohibidas como valores predeterminados irreflexivos, pero se permiten siempre que su propósito específico de arquitectura, jerarquía o identidad se exponga en una sola línea escrita.
3. **Quiet Chrome y Dónde Reside la Riqueza:** El slop dispersa saturación y efectos sobre el cromo de la interfaz. La artesanía mantiene el cromo en silencio (*Quiet Chrome*) y concentra la riqueza visual en uno o dos momentos de contenido (*Moments*).
4. **La Prueba del Horóscopo para Textos:** *"¿Podría cualquiera haber escrito esto, para cualquiera?"* Si la respuesta es sí, es slop.
5. **Evidencia Estricta en AST para el Código:** Los tipos deben reflejar la realidad; nada de aserciones de tipos dobles (`as object as T`), nada de mockeo de módulos en lugar de costuras reales, y comentarios `// SAFETY:` obligatorios para las aserciones.
6. **Cero Contratos Rotos:** Los botones muertos, los enlaces fantasma en barras de navegación, los estados de interfaz no manejados y las métricas de rendimiento no medidas son defectos, no entregables.
7. **El Cambio Más Pequeño y Completo (Disciplina Lean / Ponytail):** El mejor código es el código que nunca se escribe. Resuelve el problema al 100% deteniéndote en el primer peldaño viable de la Escalera de Decisión (reutilización local y primitivas nativas sobre paquetes inflados), prueba toda lógica no trivial con riesgo y registra simplificaciones deliberadas con `// shortcut:` o `// atajo:`.

---

## 2. Modos Operativos y Protocolo de Resolución

En la primera activación de anti-slop en cualquier sesión, resuelve el modo de ejecución en estricto orden de prioridad:

1. **Instrucción Explícita en la Sesión (Máxima Prioridad):**
   Si el usuario indica "usa during", "ejecuta auditoría", "modo editor" o responde a la pregunta inicial, respeta esa elección inmediatamente. Anuncia:
   `anti-slop activo: <modo> (anulación de sesión).`
2. **Archivo de Preferencia Global (Segunda Prioridad):**
   Si no hay anulación en la sesión, lee `%APPDATA%\antislop\settings.json` (Windows) o `~/.config/antislop/settings.json` (Linux/macOS). Si hay un `mode` configurado (`during` o `after`), anuncia:
   `anti-slop activo: <modo> (preferencia global).`
3. **Resolución Interactiva de Modo (Por defecto si no está configurado):**
   Si no existe configuración previa, formula la pregunta:
   > **¿Cómo deseas ejecutar anti-slop para esta tarea?**
   > 1. **DURING (Constructor Activo):** Aplica todas las reglas en tiempo real durante el diseño y la implementación bajo el **Pipeline de 9 Pasos Secuenciales**; concluye con el reporte obligatorio de la Puerta de Entrega en 4 Bloques.
   > 2. **AFTER / EDITOR (Remediación Directa):** Escanea los archivos existentes, realiza el triaje (`Heavy` / `Light` / `Healthy`), formula la **Dirección en 5 Líneas**, aplica reescrituras automáticas anti-slop en 9 pasos (UI, código, textos, comentarios), ejecuta verificación con **ojos frescos (subagente)** y presenta diffs antes/después con reducción del puntaje de Slop.
   > 3. **AUDIT ONLY (Reporte de Diagnóstico y Follow-up):** Enrutamiento dual por dominio:
   >    - **AUDIT UI:** Genera un registro numerado de hallazgos (`anti-slop/visits/<YYYY-MM-DD-HHmm>-<scope>.md`) con **scoring 0–24 en 6 dimensiones UX** y severidades (`Critical`, `Noticeable`, `Minor` máx. 8, `Ask first`) sin modificar archivos; permite `follow-up` para comparar visitas previas.
   >    - **CODE REVIEW / CODE AUDIT (`/ponytail review` | `/ponytail audit`):** Inspección de ingeniería en **6 dimensiones de código** (`Bug`, `Riesgo`, `Escala/Concurrencia`, `Tests Faltantes`, `Velocidad`, `Lean`) con esquema de 4 partes y máximo 20 hallazgos. En auditorías FullStack se ejecutan ambos en secciones separadas.
   > 4. **SCAN (Detección Estática Rápida):** Ejecuta únicamente `node scripts/ui-detect.js <src> --json` (y/o `oxlint`) y tria los hallazgos reales en contexto sin capturas ni edición.
   > 5. **CHART (Memoria del Proyecto):** Crea o actualiza `.anti-slop/chart.md` (<1 página) con stack, plataformas, tareas principales, reglas de marca, excepciones aceptadas (`Accepted`) y zonas intocables (`Off limits`).
   > 6. **LEAN / PONYTAIL (`lite` | `full` | `ultra` | `review` | `audit` | `debt` | `gain` | `help`):** Activa la ingeniería pragmática anti-sobreingeniería, revisión de PRs/diffs en 6 dimensiones de código, auditoría de repositorio completo (máx. 20 hallazgos) o escaneo de deuda técnica (`scripts/ponytail_debt.py`).

---

## 3. Directorio de Referencias Autoritativas

Esta skill principal se apoya en 14 módulos de referencia completos en [references/](references/). Consúltalos y aplícalos según el dominio activo:

| Dominio | Referencia Autoritativa | Cuándo Consultar |
| :--- | :--- | :--- |
| **Diseño de UI y Visual** | [01-ui-design-rules.md](references/01-ui-design-rules.md) | Al diseñar interfaces, paletas de colores, layouts, sombras, iconos, botones, tarjetas, temas y ejecutar la Puerta de Entrega. |
| **Artesanía Visual & Rediseño** | [10-visual-craft-unslopping.md](references/10-visual-craft-unslopping.md) | Al formular la Dirección en 5 Líneas, aplicar el Pipeline de 9 Pasos, rampas Quiet Chrome, radios anidados, prompts visuales y morphing story. |
| **Código y Reglas Oxlint AST** | [02-code-architecture-oxlint.md](references/02-code-architecture-oxlint.md) | Al escribir TypeScript/JavaScript, tipar límites de datos, escribir reductores, diseñar costuras de prueba y arquitectura Effect. |
| **Microcopy de UI & Delimitación SSOT** | [03-copywriting-prose-patterns.md](references/03-copywriting-prose-patterns.md) | Al redactar microcopy de botones, CTAs de acción (R-15), títulos de componentes y delegar prosa en humanizer-unslop. |
| **Comentarios de Código** | [04-code-comment-hygiene.md](references/04-code-comment-hygiene.md) | Al limpiar comentarios en el código, retirar narraciones/banners de IA y preservar invariantes arquitectónicas, de seguridad y marcadores `shortcut:`/`atajo:`. |
| **Accesibilidad (A11y)** | [05-accessibility-a11y-wcag.md](references/05-accessibility-a11y-wcag.md) | Al calcular ratios de contraste, navegación por teclado, trampas de foco, enlaces de salto, semántica ARIA y affordances. |
| **Diseño Móvil y Reflujo** | [06-mobile-responsive-reflow.md](references/06-mobile-responsive-reflow.md) | Al estructurar adaptación responsive, tipografía fluida `clamp()`, viewport dinámico `dvh`, áreas táctiles de 44px y menús móviles. |
| **Rendimiento y Web Vitals** | [07-web-performance-vitals.md](references/07-web-performance-vitals.md) | Al optimizar Core Web Vitals (LCP, INP, CLS), Speculation Rules API y eliminar desplazamientos de diseño. |
| **Línea Base Web y Seguridad** | [08-web-baseline-security.md](references/08-web-baseline-security.md) | Al estructurar documentos HTML, HTTPS, CSP, integridad de subrecursos, sanitización DOM y protección de secretos. |
| **Vendoring de Oxlint** | [09-oxlint-vendoring-migration.md](references/09-oxlint-vendoring-migration.md) | Al integrar el plugin AST anti-slop en proyectos, fijar dependencias y ejecutar actualizaciones con fusión de 3 vías. |
| **Móvil Nativo & Cross-Platform** | [11-mobile-native-stacks.md](references/11-mobile-native-stacks.md) | Al auditar o construir apps SwiftUI, UIKit, Compose, React Native/Expo, Flutter, Ionic/Capacitor o NativeScript. |
| **Ingeniería Lean & Ponytail** | [12-lean-engineering-ponytail.md](references/12-lean-engineering-ponytail.md) | Al aplicar la Escalera de Decisión (6 peldaños), primitivas nativas vs dependencias, niveles `lite/full/ultra`, ejemplos antes/después y Frontera de Honestidad. |
| **Revisión, Auditoría y Deuda** | [13-code-review-audit-debt.md](references/13-code-review-audit-debt.md) | Al ejecutar `/ponytail review`, `/ponytail audit` (6 dimensiones de ingeniería) o `/ponytail debt` (`ponytail_debt.py`). |
| **Contradicciones Pendientes** | [14-contradictions-pending-resolution.md](references/14-contradictions-pending-resolution.md) | Búfer de arbitraje (0 activas tras consolidar `CONTRA-AS-01`..`CONTRA-AS-06`); usar al detectar nuevas divergencias futuras. |

---

## 4. Herramientas y Scripts Ejecutables

Las herramientas automatizadas se encuentran en [scripts/](scripts/) listas para su ejecución:

- **`scripts/contrast-check.py`:** Calcula ratios de contraste exactos WCAG 2.x y emite veredicto PASS/FAIL para texto normal (4.5:1) y grande (3.0:1). Incluye suite `--selftest`.
  ```bash
  python skills/anti-slop/scripts/contrast-check.py "#111827" "#F9FAFB"
  python skills/anti-slop/scripts/contrast-check.py --selftest
  ```
- **`scripts/contrast-mcp.py`:** Servidor MCP stdio JSON-RPC que expone `check_contrast` para integración en tiempo real con agentes compatibles con MCP.
- **`scripts/oxlint-installer.mjs`:** Copia las reglas AST de Oxlint integradas desde `assets/anti-slop/` hacia el proyecto destino y genera snippets de configuración:
  ```bash
  node skills/anti-slop/scripts/oxlint-installer.mjs tools/oxlint/anti-slop
  ```
- **`scripts/ui-detect.js`:** Detector estático multi-stack (0 dependencias, 33 reglas) para React, Vue, Svelte, Astro, Angular, HTML/CSS/Tailwind, SwiftUI, UIKit, Compose, Android XML, React Native, Flutter e Ionic. Soporta `--json`, `--platform web|mobile|universal`, `--fail-on critical|noticeable|minor`, `--list-rules` e ignores en `.anti-slop/config.json` o inline (`anti-slop-ignore <rule-id>`).
  ```bash
  node scripts/ui-detect.js src/ --json
  node scripts/ui-detect.js --list-rules
  ```
- **`scripts/snapshot.mjs`:** Descarga cualquier página web en vivo y la convierte en un archivo HTML completamente autocontenido con Data URIs y captura testigo `.live.png` para rediseños offline:
  ```bash
  node skills/anti-slop/scripts/snapshot.mjs https://ejemplo.com original.html --dark
  ```
- **`scripts/story.mjs`:** Renderiza un video de morphing (10s, Playwright + ffmpeg) con reglas dinámicas de medición roja (`data-gap`, `data-radius`, `data-slop`):
  ```bash
  node skills/anti-slop/scripts/story.mjs story.html story.mp4
  node skills/anti-slop/scripts/story.mjs story.html --play
  ```
- **`scripts/ponytail_debt.py`:** Escáner CLI autónomo en Python 3 estándar (0 dependencias) que rastrea marcadores `shortcut:`, `atajo:`, `ponytail:` (o `--marker` personalizado), analiza techos operativos y disparadores de actualización, alerta `sin-disparador` y exporta en texto, JSON o Markdown:
  ```bash
  python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py
  python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --out PONYTAIL-DEBT.md
  python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --marker TODO --json
  ```

---

## 5. Dominio 1: Diseño de UI, Visual y Componentes

Gobernado por [references/01-ui-design-rules.md](references/01-ui-design-rules.md) y [references/10-visual-craft-unslopping.md](references/10-visual-craft-unslopping.md).

### El Pipeline de Rediseño en 9 Pasos Secuenciales
Toda construcción o refactorización de UI se ejecuta en este orden estricto de capas:
1. **Spacing:** Grilla canónica de 4px, paddings consistentes entre hermanos, alineación estricta de iconos, etiquetas y cifras.
2. **Color (Quiet Chrome):** Una sola rampa neutra (*Graphite*, *Warm*, *Ink*), 3 roles de texto, un acento moderado con contraste $\ge 4.5:1$, bordes capilares al 6–10%.
3. **Icons:** Erradicación total de emojis decorativos; un set de línea único a 16 o 18px con trazo uniforme 1.5px en color secundario o atenuado.
4. **Copy:** Titulares orientados a hechos y contexto; eliminación de saludos genéricos ("Welcome back 👋"), exclamaciones, hype words y puntos finales en etiquetas.
5. **Type:** Escala restringida y dos pesos (400 y 500); cifras con `tabular-nums`; sentence case generalizado; cero tracking negativo en texto menor a 16px.
6. **Layout:** Proporciones reales de app de escritorio (sidebar 240–280px, max-width 1440–1600px); hero de landing con escena asimétrica o producto en código emergiendo del borde inferior.
7. **Details:** Ley del Radio Anidado ($\text{inner} = \text{outer} - \text{padding} \ge 4\text{px}$); atajos como keycaps; stat cards solo con números y deltas; un solo gráfico dominante ($\ge 2/3$).
8. **Visuals:** Reemplazo de orbes/blobs por vistas previas del producto en código o escenas generadas con la receta de prompts de 7 partes y blending por máscara radial CSS.
9. **Motion:** Curva cúbica única `cubic-bezier(0.22, 1, 0.36, 1)`; eliminación de `animate-pulse` y `transition-all`; transición exclusiva de propiedades GPU.

### La Fórmula de Dirección en 5 Líneas
Antes de editar código, redacta:
- **Product:** Qué hace y para quién en una oración sobria.
- **Character:** 2 o 3 palabras concretas (prohibido: *clean, modern, sleek, minimal, premium*).
- **World:** El entorno físico material (papel/tinta, instrumentos/noche, mapas, finanzas).
- **Moments:** 1 o 2 puntos específicos donde la pantalla concentra color rico y detalle.
- **Signature:** Exactamente un micro-detalle característico y único del producto.

### Resumen de las 40 Reglas (R-01 a R-40)
- **Grupo 1: Hard Gate (Fallo Absoluto si se Incumple):**
  - **R-02:** Guion largo (`—`) prohibido en textos creados por el agente; usa comas, dos puntos o puntos.
  - **R-03:** Adaptabilidad móvil perfecta; cero desbordamiento horizontal; objetivos táctiles mínimos de 44×44px.
  - **R-17:** Cifras y métricas con fuentes verificadas; prohibidas las estadísticas inventadas.
  - **R-18:** Cero testimonios ficticios o avatares generados.
  - **R-23:** Confirmar recursos visuales o utilizar marcadores de posición explícitos (`[LOGO]`, `[REAL DATA]`).
  - **R-24:** Los enlaces de la barra de navegación deben apuntar a secciones reales y existentes.
  - **R-25:** Contraste WCAG AA (4.5:1 normal, 3:1 grande) verificado en toda el área de fondo del texto.
  - **R-26:** Los elementos interactivos deben tener comportamiento real; nada de botones muertos.
  - **R-27:** Toda vista de datos debe renderizar estados Vacío, Carga y Error.
  - **R-28:** Cero plantillas genéricas de preguntas frecuentes (FAQ).
  - **R-32:** Operatividad total por teclado (Tab, Enter, Espacio, Escape); anillos de foco visibles y de alto contraste; nada de `outline: none`.
  - **R-33:** Prohibidos los scripts de reemplazo de cadenas (`str.replace`) que modifiquen CSS o código fuente.
  - **R-34:** Cada tema distribuido (claro/oscuro) debe estar 100% completo y contrastado sobre rampa neutra.
  - **R-35:** Verificar antes de entregar: compilar/ejecutar app, revisar consola, registrar log de auditoría de clics.
  - **R-36:** Cero afirmaciones inventadas de seguridad, cumplimiento normativo o rendimiento.
  - **R-37:** Dirección en 5 Líneas obligatoria (Product, Character, World, Moments, Signature).
  - **R-38:** Contenido real o marcadores de posición honestos (`[REAL DATA]`, `Próximamente`).
  - **R-39:** `cursor: pointer` en la capa CSS base para todos los controles interactivos; nombres accesibles en botones de iconos; respetar `prefers-reduced-motion`.
  - **R-40:** Dimensiones explícitas en medios; imagen principal con `fetchpriority="high"`; cero scripts bloqueantes en `<head>`.
- **Grupo 2: Purpose-Gate (Permitido Únicamente con Razón Escrita de Una Línea):**
  - **R-01:** Colores y Degradados (Quiet Chrome obligatorio; saturación solo en Moments).
  - **R-04:** Iconos (nada de destellos, rayos o robots genéricos ni clones uniformes de Lucide).
  - **R-06:** Tipografía (carácter de marca sobre fuentes mono o mayúsculas con espaciado exagerado por defecto).
  - **R-07:** Fondos (nada de cuadrículas, planos técnicos o puntos sin propósito).
  - **R-08:** Flechas en Botones (no colocarlas en todas las llamadas a la acción).
  - **R-09:** Insignias y Píldoras (evitar la combinación de píldora + brillo + punto + mayúsculas).
  - **R-10:** Glassmorphism (límite de dosis: máximo 1 a 2 elementos).
  - **R-12:** Sombras (marcador de elevación jerárquica, no una página flotante).
  - **R-13:** Brillo / Glow (límite de dosis: máximo 1 a 2 elementos focales).
  - **R-14:** Tarjetas de Características & Analítica (Stat cards limpias sin sparklines decorativas; 1 gráfico dominante).
  - **R-19:** Animaciones (curva cúbica unificada; coincidir con el selector de MOTION).
  - **R-22:** Ilustraciones y Visuales (receta de prompts de 7 partes, máscaras de blending o capturas de producto en código).
- **Grupo 3: Quality Locks (Consistencia y Originalidad):**
  - **R-05:** Estructura guiada por el contenido (nada de plantillas fijas de 3 pasos o bento grids por defecto).
  - **R-11:** Disciplina en radios de borde (fórmula matemática de radio anidado obligatoria).
  - **R-15:** CTAs específicos de la acción (evitar "Empezar", "Saber más").
  - **R-16:** Erradicación de palabras de moda ("Impulsado por IA", "Revolucionario", "Sin fisuras").
  - **R-20:** Verificación de identidad visual (carácter único incluso si se cambia el logotipo).
  - **R-21:** Justificación del tema (modo oscuro por ergonomía del usuario, no por moda).
  - **R-29:** Moderación en la paleta (rampa neutra + 1 color de acento).
  - **R-30:** Prohibición de clonar productos populares (sin clones no solicitados de Linear, Vercel, Stripe o Notion).
  - **R-31:** Regla Clave (escribir una justificación de una sola línea para cada decisión visual importante).

### El Kit de Vitalidad (Liveliness Toolkit)
- **Los 3 Selectores (Dials):** Declara `ENERGY (1-3)`, `RHYTHM (1-3)` y `MOTION (1-3)`.
- **La Lectura de Diseño:** Declarar antes de escribir código combinada con la Dirección:
  `Lectura de diseño: <tipo de página> para <audiencia>, en estilo <lenguaje visual>, selectores ENERGY <1-3> / RHYTHM <1-3> / MOTION <1-3>.`

### Protocolos de Diagnóstico, Memoria y Verificación (Adaptado de `unslop-anything`)
1. **Memoria de Proyecto (`.anti-slop/chart.md`):** Si existe, léelo antes de auditar o editar. Almacena Stack, Plataformas, Top 1–3 Tareas, Contexto de uso, Reglas de marca, Excepciones aceptadas (`Accepted`: regla, motivo, autor, fecha) y Zonas intocables (`Off limits`). No vuelvas a reportar excepciones registradas.
2. **Walk-through de 3 Personas (Antes del detector):** Recorre la tarea principal como: (a) usuario nuevo, (b) usuario recurrente con prisa (1 pulgar en móvil / solo teclado en web), y (c) usuario con texto al máximo (200% / accessibility-XXXL) y lector de pantalla.
3. **Detección Estática y Triaje (`Heavy` / `Light` / `Healthy`):** Ejecuta `node scripts/ui-detect.js <src> --json`. Confirma cada hit en contexto antes de reportarlo. Clasifica la pantalla antes de editar; nunca modifiques una pantalla `Healthy` sin autorización. Respeta la severidad `Ask first` antes de mover o redefinir controles frecuentes, URLs o navegación.
4. **Verificación con Ojos Frescos (Fresh-Context Reviewer):** Al finalizar un rediseño (`AFTER`/`DURING`), si dispones de subagentes, pasa a un subagente **únicamente** las capturas finales y una descripción de 1 línea del producto para validar la prueba de identidad (*Cover the logo / Neighbor test*).
5. **Scoring Diagnóstico 0–24 (Modo `AUDIT ONLY` y `follow-up`):** Puntúa 6 dimensiones de 0 a 4 (`Task path`, `Truth`, `Native fit`, `States and input`, `Access`, `Specificity`), marcando con `~` las estimadas sin ejecución en vivo. Bandas: `21–24 Discharged`, `16–20 Outpatient`, `11–15 Admitted`, `0–10 Intensive care`. Limita `Minor` a un máximo de 8 ítems y guarda la visita en `anti-slop/visits/<YYYY-MM-DD-HHmm>-<scope>.md`.

---

## 6. Dominio 2: Arquitectura de Código y Reglas AST de Oxlint

Gobernado por [references/02-code-architecture-oxlint.md](references/02-code-architecture-oxlint.md).

El plugin AST integrado (`assets/anti-slop/`) aplica 18 reglas genéricas y 5 reglas Effect:
1. `no-array-filter-map`: Rechaza cadenas adyacentes ansiosas de `.filter().map()`; utiliza iteradores perezosos (`.values().filter().map().toArray()`), un único `flatMap()`, o un reductor acumulador local.
2. `no-reduce-accumulator-copy`: Rechaza copias cuadráticas del acumulador (`Object.assign({}, acc)`, `acc.concat()`, `acc.slice()`) dentro de reductores; muta un acumulador local fresco.
3. `no-chained-type-assertions`: Rechaza `input as object as User`; valida en los límites mediante esquemas de validación.
4. `no-conditional-empty-object-spread`: Rechaza `{ ...(cond ? { foo } : {}) }`.
5. `no-known-value-widening`: Rechaza descartar claves conocidas en `Record<string, Handler>`; usa `satisfies`.
6. `no-module-mocking`: Rechaza `vi.mock()` / `jest.mock()`; diseña costuras reales mediante inyección de dependencias.
7. `no-object-parameters`: Rechaza `param: object` en firmas de funciones.
8. `no-reflect-apply` y `no-reflect-get`: Rechaza llamadas reflectivas en favor de invocaciones y accesos a propiedades tipados.
9. `no-runtime-typeof`: Rechaza comprobaciones ad-hoc de `typeof x === "string"` en lógica de dominio; valida en los límites de la app.
10. `no-shape-in-symbol-names`: Rechaza nombres con `*Shape` (`UserShape`).
11. `no-unknown-parameters`, `no-unknown-returns`, `no-unknown-type-aliases`: Rechaza diluir tipos mediante `unknown`.
12. `no-unsafe-dictionary-type`: Rechaza `Record<string, unknown>` y `Record<string, any>`.
13. `no-widen-then-assert`: Rechaza ampliar tipos a `unknown`/`any` para luego volver a forzarlos con aserciones.
14. `require-readable-spacing`: Formato limpio de espaciado; líneas en blanco antes de estructuras de control y alrededor de declaraciones multilínea.
15. `require-safety-comment-for-type-assertion`: Toda aserción de tipos no constante (`as Type`) requiere un comentario inmediato `// SAFETY: <justificación>`.
16. *Reglas Effect:* `no-manual-effect-error-tag`, `no-manual-tag-comparison`, `no-manual-tagged-construction`, `no-service-constructor-imports`, `prefer-effect-match`.

---

## 7. Dominio 3: Microcopy de UI y Delimitación SSOT

Gobernado por [references/03-copywriting-prose-patterns.md](references/03-copywriting-prose-patterns.md).

- **Contrato de Delegación SSOT:** Toda redacción editorial extensa, landing pages, documentación de fondo, dejos lingüísticos de IA, Prueba del Horóscopo y cálculo cuantitativo de Slop Score son competencia exclusiva de la skill [`humanizer-unslop`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/humanizer-unslop/SKILL.md).
- **Reglas Canónicas de Microcopy de Interfaz:**
  - **R-15 (CTAs Orientados a la Acción):** Verbos y sustantivos que declaren la acción concreta en botones (`[ Descargar v2.4 ]`, `[ Ver diff del esquema ]`); prohibido "Empezar" o "Saber más".
  - **R-02 (Prohibición de Guion Largo en UI):** Cero em-dashes (`—`) en botones, tooltips, modales y etiquetas. Usar comas o dos puntos.
  - **Tipografía y Sentence Case:** Mayúscula inicial solo en la primera palabra de botones y títulos de controles (`Guardar cambios`, nunca `Guardar Cambios`).
  - **Cero Puntos Finales:** Prohibidos en badges, pills, tooltips y etiquetas cortas.
  - **Higiene en Cromo:** Erradicación de emojis en pestañas/navegación y saludos decorativos ("Welcome back 👋").
  - **Marcadores Transparentes:** Cifras y logos pendientes se señalan con `[REAL DATA]` o `[LOGO]`, nunca con estadísticas o testimonios inventados (R-17, R-18, R-38).

---

## 8. Dominio 4: Higiene de Comentarios de Código

Gobernado por [references/04-code-comment-hygiene.md](references/04-code-comment-hygiene.md).

- **Barrera de Alcance:** Modifica **ÚNICAMENTE** comentarios. Jamás alteres código ejecutable, sintaxis, formato o importaciones durante limpiezas de comentarios.
- **Eliminar Ruido:** Retira cabeceras ASCII (`// ======`), ecos obvios (`let count = 0 // inicializa count`), narraciones de flujo (`// Paso 1...`), etiquetas vacías (`// Lógica principal`), emojis decorativos y marcas de fin de bloque.
- **Preservación Inviolable:** NUNCA elimines comentarios que documenten lógica de negocio, compensaciones arquitectónicas, invariantes de seguridad, concurrencia/mutexes, detalles de protocolos, justificaciones `// SAFETY:` o licencias legales.

---

## 9. Dominio 5: Accesibilidad, Diseño Móvil y Rendimiento

- **Accesibilidad (A11y):** [references/05-accessibility-a11y-wcag.md](references/05-accessibility-a11y-wcag.md)
  - Verifica WCAG AA 4.5:1 / 3.0:1 con `scripts/contrast-check.py`.
  - Capa base de `cursor: pointer`; trampas de foco en modales (`trapFocus`, Escape); enlaces de salto; pestañas ARIA.
- **Diseño Móvil y Reflujo:** [references/06-mobile-responsive-reflow.md](references/06-mobile-responsive-reflow.md)
  - Puntos de ruptura guiados por contenido; adaptación continua en 3 estados; `clamp()` fluido; `dvh` dinámico; cero scroll horizontal; objetivos táctiles de 44×44px.
- **Rendimiento Web y Línea Base:** [references/07-web-performance-vitals.md](references/07-web-performance-vitals.md) y [references/08-web-baseline-security.md](references/08-web-baseline-security.md)
  - LCP $\le$ 2.5s, INP $\le$ 200ms, CLS $\le$ 0.10. Dimensiones intrínsecas en imágenes y videos; imagen principal con `fetchpriority="high"`; cero scripts bloqueantes; HTTPS estricto; cero secretos en código cliente.

---

## 10. Dominio 6: Ingeniería Lean, Revisión de Código y Deuda Técnica (Modo Ponytail)

Gobernado por [references/12-lean-engineering-ponytail.md](references/12-lean-engineering-ponytail.md) y [references/13-code-review-audit-debt.md](references/13-code-review-audit-debt.md).

- **La Escalera de Decisión (6 Peldaños):** Detente en el primero que resuelva el 100%: (1) ¿Hace falta que exista? (2) ¿Ya existe en este código base? (3) ¿Lo hace la librería estándar o plataforma (`<dialog>`, `structuredClone`, `Intl`, `URLSearchParams`, `IntersectionObserver`, `Object.groupBy`)? (4) ¿Existe una dependencia ya instalada? (5) ¿Puede ser una sola línea clara? (6) Mínimo absoluto de código que funcione.
- **Reglas de Ejecución y Límites Innegociables:** Perezoso con la solución, nunca con el cambio (actualiza cada caller, test y fixture); eliminar supera a añadir; corrige bugs de raíz con `grep` de callers; prueba toda lógica no trivial con riesgo; propaga la directiva a subagentes; marca simplificaciones deliberadas con `// shortcut: <techo>, <disparador>` o `// atajo: <techo>, <disparador>`. Jamás recortes validación en límites de confianza, prevención de pérdida de datos, seguridad, accesibilidad básica ni calibraciones de hardware.
- **Niveles Operativos (`PONYTAIL_DEFAULT_MODE`):** `lite` (construye y nombra alternativa más simple), `full` (por defecto: cambio mínimo completo + tests críticos + cierre de 1–2 líneas con omitido y riesgos), `ultra` (cuestiona el requerimiento antes de codificar), `off` (desactiva).
- **Flujos Especializados:**
  - **`/ponytail review`:** Revisión de diffs/PRs en 6 dimensiones (`Bug`, `Riesgo`, `Escala/Concurrencia`, `Tests Faltantes`, `Velocidad`, `Lean`) bajo la Regla del Caso Concreto, esquema de 4 partes y cierre `Veredicto / Lean / No comprobado`.
  - **`/ponytail audit`:** Auditoría de solo lectura del repositorio completo (máximo 20 hallazgos priorizados en *Hay que arreglarlo*, *Conviene arreglarlo*, *Estaría bien*).
  - **`/ponytail debt`:** Escaneo de atajos deliberados mediante `scripts/ponytail_debt.py`.
  - **`/ponytail gain` y Frontera de Honestidad:** Muestra el benchmark medido (39 tareas × 5 ejecuciones, Opus 5.5: -53% código, -45% tokens, -26% costo, -41% tiempo, 98% tests en lógica crítica); prohíbe inventar ahorros por repositorio.
  - **`/ponytail help`:** Tarjeta de referencia rápida de comandos y niveles.

---

## 11. La Puerta de Entrega Unificada y Enrutamiento de Cierre

El formato de cierre se enruta automáticamente según el alcance de la entrega:
- **Entregas de UI, Frontend o FullStack completos:** Emite obligatoriamente el **Reporte de Puerta de Entrega en 4 Bloques** con evidencia demostrable.
- **Código puro, bugfixes quirúrgicos o modo Ponytail explícito:** Emite el **cierre compacto de 1–2 líneas** (`Qué se omitió o no se comprobó` + `Riesgos que el usuario debe conocer`) o el cierre `Veredicto / Lean / No comprobado` en revisiones/auditorías de código.

```markdown
### Reporte de Puerta de Entrega Anti-Slop

#### Bloque 1: Hard Gate (Verificación Absoluta)
- R-02 (Prohibición de Guion Largo): PASS - Cero guiones largos en textos del agente.
- R-03 (Reflujo Móvil): PASS - Probado en resoluciones (360px, 768px, 1200px); 0 desbordamiento; objetivos de 44px verificados.
- R-17 (Datos/Números): PASS - Cifras reales citadas con fuentes o marcadas como [REAL DATA].
- R-18 (Testimonios): PASS - Sin avatares ficticios ni reseñas inventadas.
- R-23 (Marcadores de Posición): PASS - Marcadores honestos utilizados ([LOGO], [REAL DATA]).
- R-24 (Integridad de Navegación): PASS - Todos los enlaces resuelven a elementos DOM existentes.
- R-25 (Contraste WCAG AA): PASS - Verificado con contrast-check.py (normal >= 4.5:1, grande >= 3.0:1).
- R-26 (Elementos Interactivos): PASS - Cada control tiene funcionalidad operativa; cero botones muertos.
- R-27 (Estados de UI): PASS - Estados Vacío, Carga y Error totalmente implementados.
- R-28 (Preguntas Frecuentes): PASS - Preguntas específicas que responden a dudas reales del producto.
- R-32 (Accesibilidad por Teclado): PASS - Orden lógico de tabulación, anillos de foco visibles, Escape cierra modales.
- R-33 (Sin Parcheo de Cadenas): PASS - Todos los estilos y componentes creados directamente en código fuente.
- R-34 (Completitud de Temas): PASS - Modos claro y oscuro verificados sobre rampas neutras con cero defectos de contraste.
- R-35 (Evidencia en Tiempo de Ejecución): PASS - Compilación exitosa; consola limpia; auditoría de clics verificada:
  * Acción Principal -> ejecuta flujo previsto
  * Menú Móvil -> abre panel con trampa de foco activa
  * Validación -> formulario vacío muestra alertas por campo
- R-36 (Veracidad de Afirmaciones): PASS - Sin certificaciones falsas ni métricas de rendimiento no medidas.
- R-37 (Dirección Resuelta): PASS - 5 Líneas articuladas (Product, Character, World, Moments, Signature); selectores ENERGY X / RHYTHM Y / MOTION Z.
- R-38 (Contenido Real): PASS - Todo el texto representa datos reales o marcadores transparentes.
- R-39 (Affordances): PASS - Cursor tipo puntero en capa base, etiquetas ARIA en iconos, soporte a prefers-reduced-motion.
- R-40 (Rendimiento): PASS - Dimensiones intrínsecas en medios, hero con fetchpriority="high", cero scripts bloqueantes. Performance: <"Not profiled." + pistas estáticas | métricas reales medidas>.

#### Bloque 2: Purpose-Gate (Auditoría de Justificaciones)
- R-01 (Paleta & Quiet Chrome): PASS - Cromo neutro; saturación concentrada exclusivamente en los Moments.
- R-04 (Iconos): PASS - Iconos contextuales alineados de trazo 1.5px; cero emojis en navegación o etiquetas.
- R-06 (Tipografía): PASS - Dos pesos principales (400/500); cifras con tabular-nums; sentence case estricto.
- R-10 (Glassmorphism): PASS - Aplicado únicamente a la barra superior fija (1 elemento, dentro del límite de dosis).
- R-13 (Glow / Brillo): PASS - Brillo de acento aplicado exclusivamente al indicador de estado activo.
- R-14 (Jerarquía de Tarjetas & Gráficos): PASS - Stat cards sin sparklines decorativas; exactamente 1 gráfico dominante.
- R-19 (Movimiento): PASS - Transiciones con curva cúbica única respetando prefers-reduced-motion.

#### Bloque 3: Vitalidad y Artesanía
- Fórmula de Dirección en 5 Líneas Cumplida: SÍ
- Tres Selectores Declarados y Cumplidos: SÍ (ENERGY X / RHYTHM Y / MOTION Z)
- Punto Focal Único por Pantalla (Moments): SÍ
- Espacio en Blanco Estructural Aplicado (Grilla 4px): SÍ
- Un Solo Acento Deliberado Ejecutado: SÍ
- Motivo de Identidad y Firma (Signature) Presente: SÍ
- Principios de Artesanía C-1 a C-5 Satisfechos: SÍ
- Ley del Radio Anidado Verificada (inner = outer - padding >= 4px): SÍ
- Pipeline de 9 Pasos Ejecutado Secuencialmente: SÍ

#### Bloque 4: Calidad en Arquitectura de Código, Microcopy y Texto
- Reglas AST Aplicadas vía Oxlint: PASS (no-array-filter-map, no-reduce-accumulator-copy, no-known-value-widening)
- Comentarios de Seguridad en Aserciones: PASS (Aserciones no constantes cuentan con comentarios // SAFETY:)
- Microcopy de UI Verificado: PASS (Acciones concretas R-15, sin guiones largos R-02, sentence case, sin emojis en navbar)
- Higiene de Comentarios de Código Verificada: PASS (Cero narraciones de IA; invariantes arquitectónicas, de seguridad y marcadores shortcut:/atajo: preservados)
- Ingeniería Lean y Deuda Técnica (Modo Ponytail): PASS (Escalera de Decisión aplicada; primitivas nativas priorizadas; lógica de riesgo probada; atajos registrados vía shortcut:/atajo:)
- Prosa General y Documentación Extensa: PASS (Conforme a humanizer-unslop; Prueba del Horóscopo superada, Slop Score ≤ 5)
```
