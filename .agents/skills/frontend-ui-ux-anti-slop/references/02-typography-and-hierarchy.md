# 02 — Tipografía y Jerarquía Visual

La tipografía carga la mayor parte de la jerarquía y del carácter de una interfaz. Esta referencia consolida las reglas agnósticas de escala, ritmo, legibilidad y renderizado.

---

## 1. Jerarquía Visual y Des-énfasis

- **Enfatizar des-enfatizando:** En lugar de hacer el elemento importante cada vez más grande o ruidoso, reducir el contraste y el peso de los elementos secundarios que compiten con él.
- **Disciplina de niveles:** Restringir la tipografía a **2–3 niveles de luminosidad** (primario, secundario, terciario) y **2–3 pesos**.
- **Desacoplar semántica de tamaño:** Mantener un orden estricto de encabezados HTML (`<h1>` único, luego `<h2>`, `<h3>` sin saltar niveles) independientemente de su tamaño visual.

---

## 2. Escalas Modulares y Disciplina de Tamaños

- **Inventario primero:** Definir todos los roles de texto antes de asignar tamaños.
- **Límite por vista vs. producto** *(ver [C-01](00-contradictions-resolution.md))* :
  - **Por vista:** Bloquear **3–4 pasos de tamaño en el cuerpo** (diferenciando `<h3>`, botones y etiquetas por peso, familia y color). El `<h1>` display y el wordmark del navbar están exentos.
  - **Producto completo:** Máximo **8–9 tamaños distintos** en todo el sistema de diseño.
- **Ratios modulares recomendados:**
  - `1.067` (Segunda menor): tablas de datos densas, consolas admin.
  - `1.125` (Segunda mayor): UIs operativas tranquilas.
  - `1.200` (Tercera menor): apps de producto y documentación técnica.
  - `1.250` (Tercera mayor): producto + páginas informativas.
  - `1.333` (Cuarta justa): superficies persuasivas y editoriales.
  - `1.618` (Razón áurea): solo piezas display aisladas.
- **Tipografía fluida (`clamp()`):** Usar solo en los 2–3 niveles display superiores de superficies *Persuadir/Experimentar* (techo `6rem`). **Prohibido** en cuerpo, etiquetas y formularios (rompe el zoom al `200%`). En modo *Operar*, usar escalas fijas en `rem`.

---

## 3. Reglas Duras de Legibilidad y Ritmo

1. **Piso de tamaño:** Cuerpo `>= 16px` (`1rem`). Nunca `< 16px` en inputs móviles (evita auto-zoom en iOS Safari). Cero texto `< 13px` (`0.8125rem`) por encima del pliegue.
2. **Consistencia en cuerpo y listas:** Todos los párrafos de cuerpo y listas con viñetas/numeradas comparten la misma escala (no inventar un `.lead` gigante sobre párrafos pequeños ni encoger listas a tamaño caption).
3. **Medida de línea (`ch`)** *(ver [C-03](00-contradictions-resolution.md))* :
   - Escritorio (prosa): **`60–75ch`** (óptimo `65ch`, máximo duro `80ch`).
   - Móvil / UI corta: **`40–60ch`**.
   - Tablas de datos: exentas (`>120` chars).
4. **Relación inversa tamaño-aire (interlineado sin unidades):**
   - Display / `<h1>`: `1.05–1.20`, tracking `-0.02em` a `-0.04em` *(ver [C-02](00-contradictions-resolution.md))*.
   - `<h2>` / `<h3>`: `1.20–1.35`.
   - Cuerpo: `1.50–1.70`.
   - Metadatos / captions: `1.40–1.50`.
   - **Proximidad de encabezados:** Siempre más espacio *encima* de un encabezado que debajo de él.
5. **Familias, archivos y pesos:** Máximo **2 familias tipográficas** por proyecto (`1` preferida en modo *Operar*) y **máximo `4` archivos de fuente** (`<= 160 KiB`). Cargar limpiamente (`<link rel="preconnect">`, `@font-face`, `next/font`, `font-display: swap/optional`) verificando que la fuente real cargue (nunca caer silenciosamente en fallback). En titulares grandes, dejar que **el tamaño y el tracking ajustado** (`-0.5%` a `-4.5%` desde `40px`) carguen el peso: preferir `400` en *product/service/place* y `500` en *tech* en lugar de abusar de `700`/`800` (*bold-and-big*). Evitar peso `< 400` por debajo de `20px`. **Prohibido cambiar `font-weight` en `:hover` o selección** (provoca *layout shift*).
6. **Sentence case y tamaño mínimo global:** Usar *sentence case* en etiquetas de UI y cabeceras de tabla (evitar `ALL CAPS` con tracking exagerado o versalitas). **Cero tracking negativo en texto pequeño (`< 16px`).** **Nada por debajo de `13px`** en toda la página (incluyendo notas al pie, línea legal, encabezados de dropdowns y texto sobre imágenes).
7. **Puntuación, cifras y encabezados en dos tonos:** Comillas tipográficas reales (`“ ”`), carácter único de elipsis (`…`), espacios irrompibles entre números y unidades (`10\u00A0MB`, nunca romper `"250 / W"`). Prohibido dividir títulos artificialmente con `<br><em>` o usar resaltadores/barras de color detrás de palabras. Si un encabezado usa segunda mitad atenuada (`.muted`), debe componerse de **dos oraciones completas con punto** (`<h2>Envía facturas en minutos. <span class="muted">Tus clientes pagan con tarjeta.</span></h2>`), nunca una sola oración partida a la mitad. Una cifra estadística (`--t-stat`) **nunca** debe superar el tamaño del `<h2>` ni del `<h1>` (tampoco en `390px`). Todo texto debe ser texto vivo HTML, nunca horneado dentro de una imagen.

---

## 4. Detalles de Renderizado que Elevan la Artesanía

### 4.1 Ajuste de Líneas (`text-wrap`)
| Contexto | Regla CSS | Nota |
|---|---|---|
| Encabezados y títulos cortos (`<= 6` líneas) | `text-wrap: balance;` | Distribuye el ancho uniformemente; no usar en párrafos largos |
| Párrafos cortos/medios, listas, captions, blockquotes | `text-wrap: pretty;` | Evita palabras huérfanas en la última línea |
| Texto muy largo (`10+` líneas), bloques de código | Por defecto (ninguno) | Evita costo innecesario de layout |

### 4.2 Suavizado en macOS (Root-Only)
Aplicar **una sola vez en el elemento raíz** (`html`), nunca por componente (genera pesos inconsistentes):
```css
html {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
```

### 4.3 Números Tabulares (`tabular-nums`)
No añadir una 3ra fuente monoespaciada para precios, contadores o temporizadores. Usar `font-variant-numeric: tabular-nums` sobre la fuente principal (reservar monoespaciada solo para código, IDs y mediciones técnicas reales).
- **Usar en:** contadores, timers, precios dinámicos, columnas numéricas de tablas, tableros.
- **No usar en:** números decorativos estáticos, teléfonos, códigos postales, versiones (`v2.1.0`).

### 4.4 Alineación Óptica de Caja (`text-box`) y Fallback
- Para centrar texto ópticamente dentro de botones o badges, aplicar `text-box: trim-both cap alphabetic;` sobre un `<span>` interno con `display: block` (no sobre el contenedor flex).
- Usar métricas `size-adjust` en `@font-face` de respaldo para minimizar CLS al cargar fuentes web.

### 4.5 Compensación Perceptual en Modo Oscuro
El texto claro sobre fondo oscuro sufre halación visual y se percibe más grueso o apretado. Compensar en 3 ejes cuando sea necesario:
1. Aumentar ligeramente `line-height`.
2. Abrir ligeramente `letter-spacing` (`+0.01em` a `+0.02em`).
3. Ajustar el peso visual (evitar pesos ultraligeros que desaparecen o excesivamente pesados que sangran).

### 4.6 Referencia de Familias Tipográficas por Carácter (Subordinada a [C-06](00-contradictions-resolution.md))
En modo *Operar/Leer* o cuando el brief no define familia propia, usar esta matriz orientativa (en *Persuadir/Experimentar* greenfield, evitar los clichés listados en [`styles/01-anti-slop-cliches-and-traps.md`](styles/01-anti-slop-cliches-and-traps.md)):

| Carácter del Producto | Familia de Interfaz | Acompañante Opcional |
|---|---|---|
| **Preciso, técnico, calmo** | Geist, Inter, IBM Plex Sans | Geist Mono, JetBrains Mono (cifras/código) |
| **Cálido, amigable, humano** | Instrument Sans, DM Sans, Figtree | Instrument Serif o Newsreader (solo titular hero) |
| **Editorial, artesanal, literario** | Inter o Instrument Sans | Newsreader, Instrument Serif o Fraunces |
| **Lúdico, audaz** | Space Grotesk, Bricolage Grotesque | Mono correspondiente para etiquetas |
