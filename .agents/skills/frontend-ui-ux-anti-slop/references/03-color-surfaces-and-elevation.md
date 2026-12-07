# 03 — Color Perceptual, Superficies, Elevación y Geometría Óptica

---

## 1. Color Perceptual y Tokens Semánticos

- **Espacio perceptual obligatorio:** Construir rampas tonales (8 pasos, luminosidad `~15%` a `~95%`) en **OKLCH / Oklab**, nunca en HSL (donde el brillo percibido varía drásticamente entre tonos). Reducir croma cerca del blanco y del negro.
- **Tokens semánticos:** Definir todos los colores mediante variables CSS (`:root` o `@theme`) nombradas por **función** (`--bg-page`, `--bg-surface`, `--text-primary`, `--text-muted`, `--accent`, `--state-danger`), nunca colores literales dispersos en componentes.
- **Neutros tintados (Regla Hobday):** Reemplazar negro puro (`#000`) y blanco puro (`#fff`) en superficies grandes por casi-extremos tintados con **`< 5%` de saturación (HSB)** en una sola temperatura (cálida o fría, nunca mezcladas) *(ver [C-04](00-contradictions-resolution.md))*.
- **Texto secundario sobre fondos de color:** Derivar el texto secundario desde el **mismo matiz del fondo** (ajustando luminosidad/croma), nunca usando grises neutros ni opacidades lavadas que se ven sucias.
- **Proporción orientativa:** `60-30-10` (base / superficie secundaria / acento) como guía, reservando colores de estado adicionales exclusivamente para estados semánticos reales. Simular deficiencias visuales de color (protanopia, deuteranopia, tritanopia).

---

## 2. Contraste Exacto (WCAG 2.2 + APCA)

- **Fórmula WCAG 2.2 (sin redondeo indulgente):**
  $$C = \frac{L_1 + 0.05}{L_2 + 0.05}$$
  Un valor de `4.4983:1` (ej. `#777` sobre `#070707`) **FALLA** el criterio `4.5:1`. Usar [`scripts/contrast-check.mjs`](../scripts/contrast-check.mjs) para verificación aritmética exacta.
  - **Texto normal y placeholders (piso legal WCAG 2.2 AA):** `>= 4.5:1` (obligatorio para EAA / EN 301 549 v4.1.1 / ADA Title II).
  - **Texto grande (`>= 18pt` o `14pt` bold), controles UI, bordes de input, iconos funcionales e indicadores de foco (`SC 1.4.11`):** `>= 3.0:1`.
  - **Sobre fotografías o gradientes:** Medir en el **peor punto** debajo de las letras; aplicar scrim localizado o bloque sólido si es necesario (evitar velos oscuros sucios sobre toda la pantalla).
- **Compuerta Dual WCAG 2.2 AA + Banda Perceptual APCA (`Lc`) *(ver [C-21](00-contradictions-resolution.md))*:** Se descarta exigir `>= 7:1` universal (contradice `C-04` en oscuro y degrada botones de acento). Evaluar ambos modelos en paralelo:
  - **Modo Claro:** cuerpo `>= +75 Lc`; `--muted` `+60` a `+75 Lc`; encabezados grandes `+45` a `+90 Lc`.
  - **Modo Oscuro:** cuerpo **`-75` a `-95 Lc`** con **techo ergonómico preventivo anti-halación `<= 16:1` / `|Lc| <= 95`** (rechaza `#FFF` sobre `#000` `21:1` / `-107.88 Lc`); `--muted` `-60` a `-75 Lc`; encabezados grandes `-45` a `-90 Lc` (techo `<= 16:1` / `|Lc| <= 95`). Prohibir pesos `< 400` en cuerpos `< 16px` sobre fondo oscuro salvo que alcancen `|Lc| >= 90`.
  - **Botones de acento (`>= 14px`, peso `500–700`):** `>= 4.5:1` WCAG AA y `|Lc| >= 60` (ideal `>= 75`), evaluando siempre la polaridad propia del botón (ej. texto blanco sobre `#2563EB` evalúa en negativo `-80.25 Lc` incluso en modo claro).
  - **Bordes UI e iconos sin texto (`SC 1.4.11`):** `>= 3.0:1` y `|Lc| >= 30` (`30–45` en claro, `30–60` en oscuro).

---

## 3. Modo Oscuro Diseñado (Nunca Inversión Mecánica)

- Elegir la polaridad según la escena física de uso.
- **Elevación tonal:** En modo oscuro las sombras son casi invisibles; comunicar profundidad haciendo las superficies más cercanas **progresivamente más claras**.
- **Pasos de brillo suaves (Hobday):** Salto de brillo entre contenedor y fondo `<= 12%` en modo oscuro y `<= 7%` en modo claro (HSB).
- Desaturar ligeramente los acentos en modo oscuro para evitar vibración óptica y verificar **todos** los pares de contraste de forma independiente en ambos temas.

---

## 4. Radio Concéntrico y Alineación Óptica

### 4.1 Radio de Borde Concéntrico
Cuando se anidan elementos redondeados con `padding <= 24px` *(ver [C-13](00-contradictions-resolution.md), absorbe `C-25`)*:
```
innerRadius = max(4px, outerRadius - padding)   // equivalente: outerRadius = innerRadius + padding
```
Si `padding > 24px`, tratar ambas capas como superficies independientes.

### 4.2 Alineación Óptica sobre Geométrica
La percepción humana manda sobre la caja delimitadora (*bounding box*):
- **Botones con texto + icono:** Reducir el padding del lado del icono: `icon-side padding = text-side padding - 2px` (ej. `padding-left: 16px; padding-right: 14px;`).
- **Triángulos de Play y formas puntiagudas/circulares:** Desplazar `~2px` a la derecha los triángulos de Play; aplicar *optical overshoot* de `~1` unidad lógica en círculos/puntas frente a cuadrados.
- **Iconos asimétricos (estrellas, flechas, carets):** Corregir el `viewBox` o `path` directamente en el SVG como solución ideal.

---

## 5. Sombras para Elevación, Bordes para Estructura

- **No mezclar sistemas de profundidad incompatibles** (sombras suaves + bloques planos + sombras duras) en una misma superficie.
- **Regla Hobday para bordes:** Un borde debe contrastar simultáneamente con el interior y el exterior (más oscuro que ambos en modo claro; más claro que ambos en modo oscuro).
- **Sombras en lugar de bordes para elevación:** En tarjetas, botones y contenedores flotantes, usar sombras en capas con transparencia (se adaptan a cualquier fondo). Mantener bordes reales solo para estructura y estado (divisores de lista, celdas de tabla, inputs de formulario, separadores). En modo claro, difusión de sombra `blur ≈ 2× offset vertical`.

```css
/* Modo claro: anillo 1px + elevación sutil + profundidad ambiental */
:root {
  --shadow-border:
    0px 0px 0px 1px oklch(0 0 0 / 0.06),
    0px 1px 2px -1px oklch(0 0 0 / 0.06),
    0px 2px 4px 0px oklch(0 0 0 / 0.04);
  --shadow-border-hover:
    0px 0px 0px 1px oklch(0 0 0 / 0.08),
    0px 1px 2px -1px oklch(0 0 0 / 0.08),
    0px 2px 4px 0px oklch(0 0 0 / 0.06);
}

/* Modo oscuro: anillo blanco simple */
[data-theme="dark"] {
  --shadow-border: 0 0 0 1px oklch(1 0 0 / 0.08);
  --shadow-border-hover: 0 0 0 1px oklch(1 0 0 / 0.13);
}
```

---

## 6. Contornos de Imagen (`1px` Neutro Puro)

Añadir un `outline` interior de `1px` a imágenes para definir bordes con precisión sin afectar el layout *(ver [C-04](00-contradictions-resolution.md))*:
- **Modo claro:** negro puro `oklch(0 0 0 / 0.1)`.
- **Modo oscuro:** blanco puro `oklch(1 0 0 / 0.1)`.
- **Prohibido** usar neutros tintados (`slate-900`, `zinc-900`) o colores de acento (se leen como suciedad en el borde de la foto).

```css
img {
  outline: 1px solid oklch(0 0 0 / 0.1);
  outline-offset: -1px;
}
[data-theme="dark"] img {
  outline-color: oklch(1 0 0 / 0.1);
}
```

---

## 7. Sistema de 3 Fondos + Banda de Marca y Paneles Iluminados

1. **Sistema de 3 tokens de fondo (`--g-main`, `--g-alt`, `--g-dark`):**
   - **`--g-main`:** Blanco o tinte claro de luminosidad `0.80–0.97` (baja saturación), cubriendo **`>= 55–60%`** de la altura de la página. Nunca colocar paneles blanco puro sobre una página crema.
   - **`--g-alt`:** Mismo matiz (`±20°`), `0.06–0.15` más oscuro (nunca `< 0.70`), para paneles, tarjetas y como máximo 1 banda completa.
   - **`--g-dark`:** Luminosidad `<= 0.05` (casi negro o sombra profunda de marca, nunca carbón lavado). Máximo `1` sección oscura en el cuerpo (mitad o segunda mitad, nunca justo debajo del hero) + footer opcional.
   - **Banda de Marca (`.ground-brand`):** En producto o lugar físico, `1` sección en color de marca puede reemplazar la banda oscura en la segunda mitad, ajustando el fondo para cumplir la compuerta dual (`>= 4.5:1` WCAG AA + `|Lc| >= 75`, respetando techo `<= 16:1` en polaridad oscura, *ver [C-21](00-contradictions-resolution.md)*) e invirtiendo el botón primario.
   - **Cambio de fondo solo en borde de sección:** Nunca cambiar fondo sobre `.wrap` ni crear cajas coloreadas de `>= 80%` del ancho que simulen una banda dentro de otra sección.
2. **Panel iluminado detrás de UI en modo oscuro:** Cuando una tarjeta oscura exhibe un fragmento de UI oscuro, el panel detrás del fragmento debe usar un fondo claramente iluminado (`>= 3:1` más claro que la tarjeta, ej. paletas calmas `sand`, `sky`, `sage`) para evitar **4 capas casi negras apiladas** (página → tarjeta → panel → UI).
3. **Fondos dibujados en código (solo `tech`):** Construirlos en OKLCH con croma `< 0.12` (luz primero: radial de 4–6 paradas en un solo matiz + dither estático en oscuros; nunca gradiente lineal de 2 paradas como decoración ni grano animado sobre texto/UI/fotos). Recetas válidas: *Lit studio sweep*, *Corner glow*, *Painterly field*, *Spotlight floor*, *Product-colour wash*, *Woven tile / ordered dither* y *Grid marks* (`12–18%` tinta en cruces, nunca sobre texto).
4. **Guardarraíl anti-reflejo de violeta/lavanda (`OKLCH 270–330°`):** *(Ver [C-17](00-contradictions-resolution.md)).* En *greenfield* sin paleta de marca definida (especialmente tech/AI), evitar por reflejo el rango `270–330°` en acentos, fondos, gradientes y efectos (desviar hacia azul `255°` o rosa `345°`). Permitido cuando es color oficial de marca, en logos reales de terceros, o si el **Contrato de Dirección** justifica por qué es insustituible para el dominio.

---

## 8. Quiet Chrome, Rampas Neutras Canónicas y Límites de Dosis

*(Migrado de `anti-slop-practices` / `unslop` CC BY 4.0 — Damir Sokolovsky)*

- **Regla de Oro de la Riqueza Visual:** El slop dispersa color y efectos sobre el cromo (fondos, bordes, barras, botones). La artesanía mantiene el cromo en silencio (**Quiet Chrome**: 1 rampa neutra tintada, 3 roles de texto, 1 acento moderado `>= 4.5:1`, bordes capilares al `6–10%`) y concentra la riqueza en 1–2 *Moments* de contenido.
- **Límites de Dosis (Purpose-Gate):**
  - **Glassmorphism:** máximo **1–2 elementos** por pantalla (nunca en navbar, tarjetas, modales y sidebar a la vez).
  - **Brillo / Glow:** máximo **1–2 elementos focales** (nunca en todos los bordes o botones).
  - **Estado activo sobrio:** escalón sutil de superficie con resalte superior capilar (`inset 0 1px 0 rgba(255,255,255,0.1)`), nunca un gradiente con brillo.

### 8.1 Rampas Neutras Tintadas de Referencia (Dark / Light)

| Rol | Graphite (Equilibrado) | Warm (Humano / Papel) | Ink (Técnico / Noche) |
|---|---|---|---|
| **Dark — Superficie profunda (Sidebar)** | `#0f0f10` | `#12110f` | `#07080d` |
| **Dark — Fondo de página** | `#141415` | `#161513` | `#0b0d14` |
| **Dark — Tarjeta / Contenedor** | `#19191b` | `#1c1a18` | `#11141c` |
| **Dark — Superficie elevada / Input** | `#232325` | `#262421` | `#1a1e28` |
| **Dark — Texto Primario / Secundario / Muted** | `#ededed` / `#a1a1a6` / `#85858b` | `#efe9de` / `#aaa398` / `#8a847a` | `#eef0f5` / `#a3a9b8` / `#7a8296` |
| **Light — Fondo de página** | `#fafafa` | `#f7f4ee` | `#f5f7fa` |
| **Light — Tarjeta / Contenedor** | `#ffffff` | `#fdfbf7` | `#ffffff` |
| **Light — Superficie elevada / Input** | `#f4f4f5` | `#efe9df` | `#eceff4` |
| **Light — Texto Primario / Secundario / Muted** | `#171717` / `#525252` / `#737373` | `#1f1b16` / `#5e554a` / `#7b7266` | `#111827` / `#4b5565` / `#6b7487` |

*(Línea capilar / borde en todas las rampas: texto primario al `8%` de opacidad.)*

### 8.2 Tabla Canónica de Combinaciones de Contraste WCAG (Selftest)
Verificable con `scripts/contrast-check.mjs` o `python scripts/contrast-check.py --selftest` (y servidor MCP `scripts/contrast-mcp.py`):

| Combinación (texto sobre fondo) | Ratio | Normal (4.5) | Grande (3.0) |
|---|---|---|---|
| Black on white / White on black | 21.00 | Pass | Pass |
| White on `#333333` | 12.63 | Pass | Pass |
| White on `#666666` | 5.74 | Pass | Pass |
| `#777777` on `#070707` *(4.4983 exacto)* | 4.50* | **Fail** | Pass |
| `#777777` on white | 4.48 | **Fail** | Pass |
| White on `#888888` | 3.54 | **Fail** | Pass |
| White on `#999999` / `#555555` on black | 2.85 / 2.82 | **Fail** | **Fail** |
