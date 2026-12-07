---
name: frontend-ui-ux-anti-slop
description: >-
  Orquestador definitivo y agnóstico de ingeniería Frontend, UI/UX Craft y diseño Anti-Slop.
  Consolida metodologías de descubrimiento, arquitectura de interfaz, tipografía, color perceptual (OKLCH/WCAG 2.2/APCA),
  superficies, layout adaptable, microinteracciones, iconografía, data viz, microcopy, accesibilidad, i18n, rendimiento,
  hardening y auditoría independiente, desacoplando estrictamente las prácticas agnósticas de los estilos visuales.
  Activar al diseñar, construir, refinar, pulir, auditar o criticar interfaces web o móviles (iOS/Android).
metadata:
  version: "2.1.0"
  sources:
    - gemini-frontend-design
    - impeccable-main (v4.13.1)
    - make-interfaces-feel-better-main
    - Guia Tecnica Frontend UI-UX Anti-Slop.md
    - taste-skill-main (v2.5.1)
    - anti-slop-practices (UI/Visual, unslop CC BY 4.0, unslop-anything MIT)
---

# Frontend UI/UX Anti-Slop — Orquestador Definitivo (SSOT)

Esta skill es la **Fuente Única de Verdad (SSOT)** para diseñar, construir, refinar y auditar interfaces digitales con artesanía real, erradicando el *AI Slop* ("diseño sin autor": estadísticamente promedio, carente de jerarquía, especificidad de dominio, contención y rigor en estados adversos).

> **Principio Rector de Desacoplamiento:** Las **prácticas, metodologías y pisos técnicos** (`references/01` a `09`) son estrictamente **agnósticos al estilo**. Las **decisiones estéticas, estrategias cromáticas, coreografías visuales, arquitecturas de página y paradigmas de plataforma** viven desacoplados en documentos individuales bajo `references/styles/`. Toda divergencia detectada entre las 6 fuentes originales está aislada y resuelta en [`references/00-contradictions-resolution.md`](references/00-contradictions-resolution.md).

---

## 1. Ley de Precedencia de 5 Niveles (Inmutable)

Ningún nivel inferior puede comprometer a un nivel superior:

1. **Nivel 1 — Accesibilidad y Seguridad:** Contraste WCAG 2.2 AA sin redondeo, teclado completo, foco visible (`>= 3:1`), `prefers-reduced-motion` respetuoso, cero fugas de datos o vectores inseguros.
2. **Nivel 2 — Completitud Funcional y de Estados:** Cumplimiento sin fricción del objetivo del usuario y cobertura íntegra de los 9 estados del ciclo de vida (inicial, carga, vacío, parcial, ideal, desborde, error, éxito, concurrencia).
3. **Nivel 3 — Rendimiento y Adaptabilidad:** Fluidez en dispositivos limitados (`LCP < 2.5s`, `INP < 200ms`, `CLS < 0.1`), reflow continuo hasta `320px` / `400%` zoom, i18n (`+30–40%` expansión) y RTL.
4. **Nivel 4 — Verdad del Producto y Coherencia Sistémica:** Respetar el sistema de diseño existente (`PRODUCT.md`, `DESIGN.md`, tokens, framework y convenciones CSS actuales; nunca introducir un segundo sistema de estilos solo para pulir).
5. **Nivel 5 — Dirección Visual y Diferenciación:** Identidad inconfundible, artesanía óptica y personalidad aplicada **después** de garantizar los Niveles 1–4.

---

## 2. Arquitectura de Bucle Cerrado en 4 Compuertas

1. **Compuerta 1 — Descubrimiento y Contrato de Dirección:** Definir modo de superficie (*Persuadir*, *Operar*, *Leer*, *Experimentar*), tareas críticas, objetos de dominio (OOUX/ORCA), compromisos *Even-Over* y Contrato de Dirección (~150 palabras) antes de escribir código.
2. **Compuerta 2 — Piso Técnico No Negociable:** Aplicar las leyes agnósticas de tipografía, color perceptual, geometría óptica, layout, estados, movimiento funcional, microcopy, a11y e i18n calibradas al modo de superficie.
3. **Compuerta 3 — Edición Sustractiva y Hardening:** Podar ruido visual y estructural (`distill`), endurecer entradas extremas, red, concurrencia y gestos (`harden`), y pulir micro-detalles (`polish`).
4. **Compuerta 4 — Verificación Renderizada Independiente:** Inspeccionar la interfaz **renderizada en vivo** (móvil `390×844`, banda intermedia `600–1024`, escritorio `1440`, ultra-ancho `1920+`, temas claro/oscuro, movimiento al 10% de velocidad), ejecutar scripts deterministas y emitir un veredicto vinculante (`recapture | rebuild | fix | ship`).

---

## 3. Índice Maestro de Referencias (SSOT)

### 3.1 Seguimiento y Resolución de Contradicciones
| # | Referencia | Alcance SSOT |
|---|---|---|
| **00** | [`references/00-contradictions-resolution.md`](references/00-contradictions-resolution.md) | Registro consolidado de las **30 contradicciones (C-01 a C-30)** detectadas entre las 6 fuentes — **100% resueltas** (`CLOSED_SSOT`, `MOVED_TO_STYLES`, `MERGED_INTO_C13`). |

### 3.2 Prácticas y Metodologías Agnósticas (Por Dimensión)
| # | Referencia | Alcance SSOT |
|---|---|---|
| **01** | [`references/01-discovery-and-direction.md`](references/01-discovery-and-direction.md) | Precedencia, 4 Modos de Superficie, `PRODUCT.md`/`DESIGN.md`, Content-First, Top Tasks, OOUX/ORCA, Even-Over, Entrevista acotada, Anti-Convergencia, Mirror Test y Contrato de Dirección. |
| **02** | [`references/02-typography-and-hierarchy.md`](references/02-typography-and-hierarchy.md) | Escalas modulares, disciplina de tamaños, line-height, tracking, medida (`ch`), `text-wrap: balance/pretty`, font smoothing, `tabular-nums`, `text-box`, compensación en modo oscuro y jerarquía semántica. |
| **03** | [`references/03-color-surfaces-and-elevation.md`](references/03-color-surfaces-and-elevation.md) | Espacios perceptuales (OKLCH/Oklab), tokens semánticos, neutros tintados, WCAG 2.2 exacto y APCA, modo oscuro tonal, radio concéntrico, sombras vs. bordes, contornos de imagen y alineación óptica. |
| **04** | [`references/04-layout-spatial-and-responsive.md`](references/04-layout-spatial-and-responsive.md) | Proximidad antes que contenedores (anti-carditis), ritmo base 4, Densidad de Valor (Strom), ajuste de primera pantalla al formato, reflow continuo, breakpoints por contenido y zonas seguras. |
| **05** | [`references/05-interaction-states-and-motion.md`](references/05-interaction-states-and-motion.md) | Ergonomía cognitiva, Revelación Progresiva (NN/g), Matriz de 9 Estados, 7 estados atómicos, animaciones interrumpibles, stagger/exit, cross-fade de iconos, `scale(0.96)`, latencia percibida y `prefers-reduced-motion`. |
| **06** | [`references/06-icons-imagery-and-dataviz.md`](references/06-icons-imagery-and-dataviz.md) | Grosor de trazo de iconos, `currentColor`, outline vs. fill, volteo RTL, dirección de arte para imágenes generadas/SVG y visualización de datos honesta (Tufte, data-ink ratio). |
| **07** | [`references/07-microcopy-i18n-and-a11y.md`](references/07-microcopy-i18n-and-a11y.md) | Microcopy anti-slop, anatomía de errores (NN/g H9), WCAG 2.2 AA/AAA (targets, foco no oscurecido, modales, live regions, elasticidad de texto) e i18n/RTL (+30–40% alemán, ZWNJ, Intl). |
| **08** | [`references/08-performance-hardening-and-foundations.md`](references/08-performance-hardening-and-foundations.md) | Core Web Vitals, especificidad de `transition-property`, uso quirúrgico de `will-change`, hardening de entradas extremas/red/gestos y checklist de 23 puntos de preparación a producción. |
| **09** | [`references/09-workflows-commands-and-auditing.md`](references/09-workflows-commands-and-auditing.md) | Catálogo de 24 comandos operativos, edición sustractiva (`distill`), 6 pruebas perceptuales rápidas, evaluación dual aislada (`critique /40`, `audit /20`, `quick/full polish`) y Compuerta Maestra de Entrega. |

### 3.3 Estilos, Paradigmas Visuales e Idiomas de Plataforma (Desacoplados)
| # | Referencia | Alcance SSOT |
|---|---|---|
| **S-01** | [`references/styles/01-anti-slop-cliches-and-traps.md`](references/styles/01-anti-slop-cliches-and-traps.md) | Clichés de AI Slop de 1er orden, trampas de homogeneización de 2do orden (regla autorreflexiva) y rechazos explícitos de superficie. |
| **S-02** | [`references/styles/02-color-surface-strategies.md`](references/styles/02-color-surface-strategies.md) | Las 4 estrategias de cobertura cromática (*Restrained*, *Committed*, *Full Palette*, *Drenched*) y exploración cromática más allá del beige/neón. |
| **S-03** | [`references/styles/03-hero-spatial-choreographies.md`](references/styles/03-hero-spatial-choreographies.md) | 4 direcciones espaciales de hero no-dividido (escenario monumental, lienzo vivo, oclusión por profundidad, póster de borde a borde) y tipografía cinética. |
| **S-04** | [`references/styles/04-platform-native-idioms.md`](references/styles/04-platform-native-idioms.md) | Idiomas nativos de plataforma: iOS (HIG, Dynamic Type, SF Symbols, materiales) vs. Android (Material Design 3, Dynamic Color, elevación tonal, navegación adaptativa). |
| **S-05** | [`references/styles/05-page-architectures-and-section-recipes.md`](references/styles/05-page-architectures-and-section-recipes.md) | Arquitecturas de página por tipo de negocio (`software`, `gaming`, `product/hardware`, `service`, `place`), `app-frame`, las 5 composiciones fotográficas, *client slots* y variantes de cierre/footer. |

---

## 4. Scripts Deterministas Incluidos

Los scripts son módulos ES de Node.js sin dependencias externas (`node >= 18`):

| Script | Propósito | Uso |
|---|---|---|
| [`scripts/ui-anti-slop-audit.mjs`](scripts/ui-anti-slop-audit.mjs) | Escáner estático determinista de piso técnico y anti-slop sobre archivos CSS, HTML, JSX, TSX, Vue, Svelte y Angular. Detecta `transition: all`, `will-change: all`, `0.01ms` reduced-motion kill, `outline: none` sin reemplazo, tamaños `< 13px` / inputs `< 16px`, clases eyebrow/kicker, emojis en controles y vocabulario slop. Soporta archivo opcional `.anti-slop-ignore.json`. | `node scripts/ui-anti-slop-audit.mjs <ruta-dir-o-archivo> [--json]` |
| [`scripts/contrast-check.mjs`](scripts/contrast-check.mjs) | Calculadora exacta de contraste WCAG 2.2 (sin redondeo indulgente; ej. `4.4983:1` = FAIL) y estimación perceptual APCA (`Lc`). Soporta Hex (`#RGB`, `#RRGGBB`), `rgb()` y `oklch()`. | `node scripts/contrast-check.mjs <fg> <bg>` |
| [`scripts/ui-detect.js`](scripts/ui-detect.js) | Detector estático multi-stack (0 dependencias, 33 reglas) para Web y Móvil Nativo/Cross-Platform. Soporta `--json`, `--platform`, `--fail-on` e ignores inline/`.anti-slop/config.json`. | `node scripts/ui-detect.js <src> --json` |
| [`scripts/snapshot.mjs`](scripts/snapshot.mjs) | Captura hermética de páginas en vivo a HTML autocontenido (Data URIs) + `.live.png` testigo para auditorías/rediseños offline (Playwright). | `node scripts/snapshot.mjs <url> out.html --dark` |
| [`scripts/story.mjs`](scripts/story.mjs) | Renderiza video morphing de rediseño (1:1 o `--wide` 16:9) con reglas dinámicas (`data-gap`, `data-radius`, `data-slop`) vía Playwright + ffmpeg. | `node scripts/story.mjs story.html story.mp4` |
| [`scripts/contrast-check.py`](scripts/contrast-check.py) / [`scripts/contrast-mcp.py`](scripts/contrast-mcp.py) | Verificador CLI Python WCAG 2.x (`--selftest`) y servidor MCP stdio `check_contrast`. | `python scripts/contrast-check.py "#111827" "#F9FAFB"` |

*(Ejemplos de auditoría y rediseño UI de referencia disponibles en [`examples/`](examples/).)*

---

## 5. Enrutamiento Rápido de Tareas

- **Crear pantalla / producto nuevo o rediseño completo:** Leer `01` → elegir estilo en `styles/02` y `styles/03` (si aplica) → aplicar piso técnico `02`–`08` → cerrar con `09` + scripts.
- **Pulir una interfaz existente ("make it feel better"):** Identificar sistema de estilos actual (no añadir otro) → aplicar `02` (wrapping, smoothing, tabular-nums), `03` (radio concéntrico, sombras, contornos de imagen, alineación óptica), `05` (interrumpibilidad, `scale(0.96)`, iconos), `06` (trazo de iconos) y `08` (`transition-property`, `will-change`) → reportar con formato `quick` o `full` de `09`.
- **Auditar / Criticar una UI:** Ejecutar `scripts/ui-anti-slop-audit.mjs` y `scripts/contrast-check.mjs` → seguir protocolo dual aislado de `09` (`critique /40` y `audit /20`).
- **Interfaz nativa móvil (iOS / Android):** Aplicar `01`–`08` + [`references/styles/04-platform-native-idioms.md`](references/styles/04-platform-native-idioms.md).
- **Duda sobre un umbral o regla aparentemente conflictiva:** Consultar [`references/00-contradictions-resolution.md`](references/00-contradictions-resolution.md).
