# 04 — Layout, Ritmo Espacial y Adaptabilidad Real

---

## 1. Proximidad Antes que Contenedores (Anti-Carditis)

- **Ley de proximidad (Gestalt):** El espaciado interno de un grupo debe ser siempre menor o igual que el espaciado externo entre grupos.
- **Agrupar con espacio, divisores de `1px` o tinte de superficie** antes de encerrar todo en cajas con borde.
- **Prohibiciones estructurales:**
  - **Cero tarjetas anidadas** (card dentro de card).
  - **Cero encajonamiento por defecto de métricas** en pantallas densas.
  - **Cero dobles divisores duros** (borde rígido + cambio abrupto de fondo + línea separadora simultáneos).
  - **Cero franjas verticales de acento** pegadas al costado de cajas redondeadas.
  - **Cero muros de botones:** Máximo **1 CTA primario** por sección de contenido/marketing. Para modos, filtros, tamaños o vistas, usar controles de selección no-botón (segmented toggle, tabs, radios, switches, `<select>`).

---

## 2. Ritmo Espacial y Densidad de Valor

- **Escala base `4`:** Preferir múltiplos de `4px` (en lugar de `8px` exclusivo) para controles compactos. Usar `gap` en Flexbox/Grid en lugar de márgenes en hijos.
- **Contraste espacial:** Diferenciar claramente el micro-espacio (dentro de componentes) del macro-espacio (entre secciones). Medir distancias entre bordes visuales de alto contraste.
- **Botones convencionales:** Padding horizontal `≈ 2×` padding vertical.
- **Las 5 Densidades de Matthew Strom:** Visual, Informacional (*data-ink ratio*), de Diseño, Temporal y **Densidad de Valor**:
  $$\text{Densidad de Valor} = \frac{\text{Valor Entregado al Usuario}}{\text{Tiempo} + \text{Espacio Ocupado}}$$

---

## 3. Ajuste de la Primera Pantalla al Formato

*(Ver [C-11](00-contradictions-resolution.md) y [`styles/03-hero-spatial-choreographies.md`](styles/03-hero-spatial-choreographies.md))*

- **Omitir hero banner cuando prima la inmediatez:** Noticias, blogs, dashboards, consolas analíticas, documentación, directorios, herramientas y CVs abren **directamente** en el contenido vivo, grilla editorial o espacio de trabajo (nunca empujar el contenido real debajo de un banner `100vh`).
- **Cuando la página sí amerita hero (*Persuadir / Experimentar*):**
  - Abandonar la plantilla genérica dividida `50/50` (H1 + párrafo largo + 2 botones + línea + 3–4 KPIs a la izquierda, caja de imagen a la derecha).
  - Dejar que el hero sangre hasta el borde superior (`y = 0`) detrás de un header sin bordes; si el header es fijo al hacer scroll, darle separación de superficie limpia al desplazarse.
  - Navegación de escritorio en **una sola línea compacta**, con el wordmark/marca claramente más prominente que los enlaces.
  - Copy del hero afilado: `H1` + máximo `1–2` líneas cortas (`<= 25` palabras) + `1` acción primaria. **Nunca** añadir una tira de `3–4` KPIs/specs al pie del hero.
- **Sostener la ambición debajo del pliegue:** Mantener la misma convicción cromática, artesanía de superficie y variación rítmica hasta el footer (evitar caer en filas genéricas de 3 tarjetas idénticas tras la primera pantalla).

---

## 4. Adaptabilidad Real y Reflow Continuo

- **Móvil diseñado, no escritorio encogido:** Usar *mobile-first* (`min-width`) y *container queries* (`@container`) para componentes reutilizables.
- **Breakpoints guiados por contenido:** Probar continuamente la banda intermedia (`600–1024px`), además de móvil (`320–767px`, captura `390×844`), escritorio (`1440px`) y ultra-ancho (`1920px+`, con contenedor acotado y centrado). Email: máx `600px` con layout tabular y CSS inline.
- **Cero desborde horizontal** (`overflow-x`) y cero recorte silencioso en el elemento raíz.
- **Unidades de viewport, teclado virtual y zonas seguras *(ver [C-16](00-contradictions-resolution.md))*:** Prohibido usar `100vh` estático o `height: 100svh` fija (recorta contenido al hacer zoom `200%` / `SC 1.4.4` y falla reflow `320px` / `SC 1.4.10`). Aplicar por modo de superficie:
  - **Persuadir (Hero):** `min-block-size: min(100svh, 52rem)` con relajación `@media (max-height: 520px) { min-block-size: auto; }` y `resizes-visual` por defecto (cero saltos de barra en scroll móvil).
  - **Leer y secciones estándar:** `block-size: auto` (altura por contenido).
  - **Operar (App Shell fija):** `block-size: 100dvh; max-block-size: var(--visual-viewport-height, 100dvh); overflow: hidden` (con scroll interno) + `<meta name="viewport" content="..., interactive-widget=resizes-content">` para Chrome Android/Firefox + oyente JS de `VisualViewport API` (`--visual-viewport-height`) para Safari iOS (`WebKit Bug #259770`).
  - **Modales, drawers y bottom sheets:** `max-block-size: min(90dvh, var(--visual-viewport-height, 90dvh))` + `overflow-y: auto`. Respetar siempre `env(safe-area-inset-*)` en pantallas con notch/islas.
- **Navegación móvil real:** Nunca envolver una barra de escritorio en 2 filas ni usar iconos misteriosos sin etiqueta; reservar espacio inferior si hay barra fija.
- **Media queries de puntero:** Acotar `:hover` a `@media (hover: hover) and (pointer: fine)` para evitar estados *hover* pegajosos en pantallas táctiles.
- **Imágenes adaptables:** Usar `srcset`, `sizes` y `<picture>` para servir resoluciones adecuadas a cada viewport.
- **Proporciones reales de app de escritorio (*Operar*):** Sidebar `240–280px` (filas `32–36px`, gap `2–4px`, etiqueta de sección `24px` arriba / `8px` abajo), contenido fluido topado a `1440–1600px`, padding de página `24–32px`.
- **Reducción de padding vertical en móvil:** Reducir el espaciado vertical de escritorio (`128px`) entre un **`50%` y `65%`** en móvil (`32–48px`) para evitar desiertos de scroll vacío.
- **Colapso fluido de cuadrículas (cero desborde):**
  ```css
  .card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
    gap: clamp(1rem, 2vw, 2rem);
  }
  .card-grid > * { min-width: 0; }
  ```
- **Integridad de navegación y URLs con estado real:** Cada enlace debe apuntar a un destino real y accesible (cero enlaces fantasma). El botón atrás del navegador debe volver a la vista previa; filtros, pestañas, búsquedas y paginación compartibles deben vivir en la URL y funcionar al abrir en nueva pestaña.

---

## 5. Bordes Iguales, Dos Líneas de Texto, Tablet Vertical y Barra de Acción Móvil

1. **Bordes izquierdo y derecho idénticos (`.wrap` único):** Header, todas las secciones y footer comparten exactamente el mismo contenedor `.wrap` de arriba a abajo. Nunca permitir bloques desalineados a un solo lado ni sangrados unilaterales (`bleed-one-side`).
2. **Máximo dos líneas de inicio de texto:** Todo texto alineado a la izquierda nace en la línea izquierda del `.wrap` o en la línea única de *split* de la página (ej. columna 6 o 7). En secciones divididas (*splits*), mantener siempre el mismo orden (texto izquierda, visual derecha, alineados arriba; nunca espejar ni alternar lados entre secciones). En móvil y tablet vertical (`640–1023px`), los *splits* siempre apilan **texto primero, visual después**.
3. **Techo de 2 cajas de profundidad:** En tarjetas con visual o UI, máximo 2 niveles (`card > panel > fragment`, donde el panel se lee como una imagen/campo suave sin borde propio, o `.card--open` / `.panel--flush`). Prohibido `card > panel con grilla/borde > tarjeta blanca` (3 cajas anidadas).
4. **Fusión de bloques cortos (cero *strip sections*):** Cualquier cita, fila de logos, fila de métricas o FAQ que por sí sola ocupe menos de `~495px` en escritorio (`464px` en móvil) debe fusionarse al pie de la sección anterior (`64–96px` debajo) sin encabezado ni fondo propio.
5. **Integridad en Tablet Vertical (`768×1024` y `820×1180`):** Verificar explícitamente el borde inferior de la primera pantalla en tablet vertical: debe terminar sobre un elemento completo (`>= 24px` sobre el pliegue) o en un corte deliberado con fade (`>= 96px` cortado); nunca dejar una tarjeta o ventana rebanada por `1–95px` en el pliegue.
6. **Barra de Acción Móvil (`nav.actionbar`, `< 640px`):** En sitios de lugar físico (`place`) o alta conversión, si se usa barra fija inferior:
   - Ocultarla mientras el botón primario del hero sea visible (aparece solo cuando el hero sale por arriba).
   - Ocultarla automáticamente (y marcarla `inert`) cuando otra copia de la misma acción (ej. botón de reserva o direcciones del cierre/footer) esté visible en pantalla (cero acciones repetidas en el mismo viewport).
   - Sumar su altura + `env(safe-area-inset-bottom)` al padding inferior de las secciones para que nunca tape contenido ni foco.
