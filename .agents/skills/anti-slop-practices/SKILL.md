---
name: anti-slop
description: Sistema Definitivo de Ingeniería Anti-Slop para Desarrolladores FullStack y Agentes de Código de IA. Fusiona, unifica y reemplaza todos los repositorios anti-slop previos. Elimina patrones genéricos de IA en diseño de UI/Visual (40 reglas, Estándar de Artesanía C-1..C-5, Selectores de Vitalidad, Puerta de Entrega), código y arquitectura TypeScript/JavaScript (18 reglas AST de Oxlint, no-widening, no-module-mocking, no reductores cuadráticos, reglas Effect, comentarios de seguridad), redacción y copywriting (Prueba del Horóscopo, más de 50 patrones léxicos y estructurales, puntuación cuantificable de slop, actualización con Wikipedia), higiene de comentarios de código, accesibilidad WCAG 2.2, diseño adaptable y rendimiento Web Vitals.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# Sistema Definitivo de Ingeniería Anti-Slop

> **Un Filtro, No una Guía de Estilo. Artesanía Sobre Valores por Defecto. Evidencia Sobre Suposiciones.**
> El sistema único, autoritativo y unificado que gobierna UI, código TypeScript/JavaScript, textos y redacción, comentarios de código, accesibilidad, maquetación móvil y rendimiento en todos los proyectos de software.

---

## 1. Resumen Ejecutivo y Filosofía Fundamental

Los asistentes de programación basados en IA recurren habitualmente a patrones predecibles de sus datos de entrenamiento: degradados genéricos azul-púrpura, tarjetas flotantes idénticas, palabras de moda vacías, números inventados, cadenas ansiosas de filter-map, reductores cuadráticos y blanqueo de tipos.

`anti-slop` establece un estándar riguroso de ingeniería:
1. **"No ser slop" es el suelo, no la meta:** Eliminar el contenido genérico deja un vacío; el diseño intencional, la evidencia específica y la voz humana deben añadirse deliberadamente.
2. **Técnica con Propósito (R-31 Regla Clave):** Las técnicas (gradientes, glassmorphism, sombras, bento grids) son herramientas. Están prohibidas como valores predeterminados irreflexivos, pero se permiten siempre que su propósito específico de arquitectura, jerarquía o identidad se exponga en una sola línea escrita.
3. **La Prueba del Horóscopo para Textos:** *"¿Podría cualquiera haber escrito esto, para cualquiera?"* Si la respuesta es sí, es slop.
4. **Evidencia Estricta en AST para el Código:** Los tipos deben reflejar la realidad; nada de aserciones de tipos dobles (`as object as T`), nada de mockeo de módulos en lugar de costuras reales, y comentarios `// SAFETY:` obligatorios para las aserciones.
5. **Cero Contratos Rotos:** Los botones muertos, los enlaces fantasma en barras de navegación, los estados de interfaz no manejados y las métricas de rendimiento no medidas son defectos, no entregables.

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
   > 1. **DURING (Constructor Activo):** Aplica todas las reglas en tiempo real durante el diseño y la implementación; concluye con el reporte obligatorio de la Puerta de Entrega en 4 Bloques.
   > 2. **AFTER / EDITOR (Remediación Directa):** Escanea los archivos existentes, aplica reescrituras automáticas anti-slop (UI, código, textos, comentarios) y presenta diffs antes/después con reducción del puntaje de Slop.
   > 3. **AUDIT ONLY (Reporte de Diagnóstico):** Genera un registro numerado de hallazgos (`anti-slop/audit-XXX.md`) con niveles de severidad sin modificar archivos.

---

## 3. Directorio de Referencias Autoritativas

Esta skill principal se apoya en 9 módulos de referencia completos en [references/](references/). Consúltalos y aplícalos según el dominio activo:

| Dominio | Referencia Autoritativa | Cuándo Consultar |
| :--- | :--- | :--- |
| **Diseño de UI y Visual** | [01-ui-design-rules.md](references/01-ui-design-rules.md) | Al diseñar interfaces, paletas de colores, layouts, sombras, iconos, botones, tarjetas, temas y ejecutar la Puerta de Entrega. |
| **Código y Reglas Oxlint AST** | [02-code-architecture-oxlint.md](references/02-code-architecture-oxlint.md) | Al escribir TypeScript/JavaScript, tipar límites de datos, escribir reductores, diseñar costuras de prueba y arquitectura Effect. |
| **Redacción y Textos** | [03-copywriting-prose-patterns.md](references/03-copywriting-prose-patterns.md) | Al redactar landing pages, titulares, llamadas a la acción (CTAs), documentación, eliminar dejos de IA y calcular puntuación de slop. |
| **Comentarios de Código** | [04-code-comment-hygiene.md](references/04-code-comment-hygiene.md) | Al limpiar comentarios en el código, retirar narraciones/banners de IA y preservar invariantes arquitectónicas y de seguridad. |
| **Accesibilidad (A11y)** | [05-accessibility-a11y-wcag.md](references/05-accessibility-a11y-wcag.md) | Al calcular ratios de contraste, navegación por teclado, trampas de foco, enlaces de salto, semántica ARIA y affordances. |
| **Diseño Móvil y Reflujo** | [06-mobile-responsive-reflow.md](references/06-mobile-responsive-reflow.md) | Al estructurar adaptación responsive, tipografía fluida `clamp()`, viewport dinámico `dvh`, áreas táctiles de 44px y menús móviles. |
| **Rendimiento y Web Vitals** | [07-web-performance-vitals.md](references/07-web-performance-vitals.md) | Al optimizar Core Web Vitals (LCP, INP, CLS), Speculation Rules API y eliminar desplazamientos de diseño. |
| **Línea Base Web y Seguridad** | [08-web-baseline-security.md](references/08-web-baseline-security.md) | Al estructurar documentos HTML, HTTPS, CSP, integridad de subrecursos, sanitización DOM y protección de secretos. |
| **Vendoring de Oxlint** | [09-oxlint-vendoring-migration.md](references/09-oxlint-vendoring-migration.md) | Al integrar el plugin AST anti-slop en proyectos, fijar dependencias y ejecutar actualizaciones con fusión de 3 vías. |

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
- **`scripts/pattern-refresh.py`:** Se conecta a la API de Wikipedia (`Wikipedia:Signs_of_AI_writing` y `Wikipedia:WikiProject_AI_Cleanup`) para recolectar patrones lingüísticos emergentes de IA.

---

## 5. Dominio 1: Diseño de UI, Visual y Componentes

Gobernado por [references/01-ui-design-rules.md](references/01-ui-design-rules.md).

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
  - **R-34:** Cada tema distribuido (claro/oscuro) debe estar 100% completo y contrastado.
  - **R-35:** Verificar antes de entregar: compilar/ejecutar app, revisar consola, registrar log de auditoría de clics.
  - **R-36:** Cero afirmaciones inventadas de seguridad, cumplimiento normativo o rendimiento.
  - **R-37:** Dirección de estilo requerida (`DESIGN.md` o brief); si no existe, etiquetar como "borrador sin dirección" y diales 1/1/1.
  - **R-38:** Contenido real o marcadores de posición honestos (`[REAL DATA]`, `Próximamente`).
  - **R-39:** `cursor: pointer` en la capa CSS base para todos los controles interactivos; nombres accesibles en botones de iconos; respetar `prefers-reduced-motion`.
  - **R-40:** Dimensiones explícitas en medios; imagen principal con `fetchpriority="high"`; cero scripts bloqueantes en `<head>`.
- **Grupo 2: Purpose-Gate (Permitido Únicamente con Razón Escrita de Una Línea):**
  - **R-01:** Colores y Degradados (nada de degradados azul-púrpura por defecto).
  - **R-04:** Iconos (nada de destellos, rayos o robots genéricos ni clones uniformes de Lucide).
  - **R-06:** Tipografía (carácter de marca sobre fuentes mono o mayúsculas con espaciado exagerado por defecto).
  - **R-07:** Fondos (nada de cuadrículas, planos técnicos o puntos sin propósito).
  - **R-08:** Flechas en Botones (no colocarlas en todas las llamadas a la acción).
  - **R-09:** Insignias y Píldoras (evitar la combinación de píldora + brillo + punto + mayúsculas).
  - **R-10:** Glassmorphism (límite de dosis: máximo 1 a 2 elementos).
  - **R-12:** Sombras (marcador de elevación jerárquica, no una página flotante).
  - **R-13:** Brillo / Glow (límite de dosis: máximo 1 a 2 elementos focales).
  - **R-14:** Tarjetas de Características (variación visual que refleje la jerarquía, no cuadrículas clonadas).
  - **R-19:** Animaciones (propósito claro de UX; coincidir con el selector de MOTION).
  - **R-22:** Ilustraciones (relevancia directa con el dominio o capturas de pantalla reales).
- **Grupo 3: Quality Locks (Consistencia y Originalidad):**
  - **R-05:** Estructura guiada por el contenido (nada de "Cómo funciona" en 3 pasos fijos, bento grids por defecto, terminales falsas o tablas de precios de 3 columnas fijas).
  - **R-11:** Disciplina en radios de borde (no hacer todo con forma de píldora).
  - **R-15:** CTAs específicos de la acción (evitar "Empezar", "Saber más").
  - **R-16:** Erradicación de palabras de moda ("Impulsado por IA", "Revolucionario", "Sin fisuras").
  - **R-20:** Verificación de identidad visual (carácter único incluso si se cambia el logotipo).
  - **R-21:** Justificación del tema (modo oscuro por ergonomía del usuario, no por moda).
  - **R-29:** Moderación en la paleta (máximo 2-3 colores base + 1 color de acento).
  - **R-30:** Prohibición de clonar productos populares (sin clones no solicitados de Linear, Vercel, Stripe o Notion).
  - **R-31:** Regla Clave (escribir una justificación de una sola línea para cada decisión visual importante).

### El Kit de Vitalidad (Liveliness Toolkit)
- **Los 3 Selectores (Dials):** Declara `ENERGY (1-3)`, `RHYTHM (1-3)` y `MOTION (1-3)`.
- **La Lectura de Diseño:** Declarar antes de escribir código:
  `Lectura de diseño: <tipo de página> para <audiencia>, en estilo <lenguaje visual>, selectores ENERGY <1-3> / RHYTHM <1-3> / MOTION <1-3>.`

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

## 7. Dominio 3: Textos, Copywriting e Higiene de Prosa

Gobernado por [references/03-copywriting-prose-patterns.md](references/03-copywriting-prose-patterns.md).

- **La Prueba del Horóscopo:** Rechaza textos universales e intercambiables. Fundamenta cada frase en herramientas específicas, métricas, restricciones y perspectiva de primera mano.
- **Dejos Lingüísticos de IA (Más de 50 Patrones):**
  - Elimina cúmulos de vocabulario de Nivel 1 (*delve, leverage, tapestry, vibrant, realm, navigate, underscore, testament, ever-evolving, seamless*).
  - Erradica ráfagas de oraciones staccato ("Corto. Contundente. Agotador.").
  - Varía la longitud de las oraciones (evita la uniformidad de 10 a 15 palabras por frase).
  - Rompe el paralelismo negativo ("No se trata de X, se trata de Y" -> expresa Y directamente).
  - Elimina la personalidad impostada y el encuadre egocéntrico del autor.
  - Erradica afirmaciones finales complacientes ("...y eso es algo bueno").
  - Señala la precisión inventada (estadísticas no citadas como 47% o 3.2x).
  - Elimina el guion largo en textos creados por el agente (R-02).
- **Puntuación Cuantificable de Slop:**
  - 0–5: Riesgo Bajo (Voz Auténtica) | 6–12: Riesgo Medio | 13+: Riesgo Alto (Slop Severo).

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

## 10. La Puerta de Entrega Unificada (Obligatoria)

Antes de entregar cualquier tarea, ejecuta y emite el **Reporte de Puerta de Entrega en 4 Bloques** con evidencia demostrable:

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
- R-34 (Completitud de Temas): PASS - Modos claro y oscuro verificados con cero defectos de contraste.
- R-35 (Evidencia en Tiempo de Ejecución): PASS - Compilación exitosa; consola limpia; auditoría de clics verificada:
  * Acción Principal -> ejecuta flujo previsto
  * Menú Móvil -> abre panel con trampa de foco activa
  * Validación -> formulario vacío muestra alertas por campo
- R-36 (Veracidad de Afirmaciones): PASS - Sin certificaciones falsas ni métricas de rendimiento no medidas.
- R-37 (Dirección Resuelta): PASS - Guiado por DESIGN.md / brief; selectores fijados en ENERGY X / RHYTHM Y / MOTION Z.
- R-38 (Contenido Real): PASS - Todo el texto representa datos reales o marcadores transparentes.
- R-39 (Affordances): PASS - Cursor tipo puntero en capa base, etiquetas ARIA en iconos, soporte a prefers-reduced-motion.
- R-40 (Rendimiento): PASS - Dimensiones intrínsecas en medios, hero con fetchpriority="high", cero scripts bloqueantes.

#### Bloque 2: Purpose-Gate (Auditoría de Justificaciones)
- R-01 (Paleta): PASS - Gradiente aplicado exclusivamente al contenedor principal para jerarquía focal.
- R-04 (Iconos): PASS - Iconos contextuales que reflejan directamente operaciones del dominio.
- R-06 (Tipografía): PASS - Fuente seleccionada para soportar lectura densa de datos de ingeniería.
- R-10 (Glassmorphism): PASS - Aplicado únicamente a la barra superior fija (1 elemento, dentro del límite de dosis).
- R-13 (Glow / Brillo): PASS - Brillo de acento aplicado exclusivamente al indicador de estado activo.
- R-14 (Jerarquía de Tarjetas): PASS - Disposición asimétrica que refleja métricas primarias frente a secundarias.
- R-19 (Movimiento): PASS - Transiciones de 150ms ease-out que respetan prefers-reduced-motion.

#### Bloque 3: Vitalidad y Artesanía
- Tres Selectores Declarados y Cumplidos: SÍ (ENERGY X / RHYTHM Y / MOTION Z)
- Punto Focal Único por Pantalla: SÍ
- Espacio en Blanco Estructural Aplicado: SÍ
- Un Solo Acento Deliberado Ejecutado: SÍ
- Motivo de Identidad Propio Presente: SÍ
- Principios de Artesanía C-1 a C-5 Satisfechos: SÍ

#### Bloque 4: Calidad en Arquitectura de Código y Texto
- Reglas AST Aplicadas vía Oxlint: PASS (no-array-filter-map, no-reduce-accumulator-copy, no-known-value-widening)
- Comentarios de Seguridad en Aserciones: PASS (Aserciones no constantes cuentan con comentarios // SAFETY:)
- Prueba del Horóscopo Aprobada: PASS (Texto específico del dominio, basado en restricciones reales)
- Puntuación de Slop: 0 (Riesgo Bajo, voz auténtica)
- Higiene de Comentarios Verificada: PASS (Cero narraciones de IA; invariantes arquitectónicas preservadas)
```
