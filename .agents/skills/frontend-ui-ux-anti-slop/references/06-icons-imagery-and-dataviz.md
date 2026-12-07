# 06 — Iconografía, Imágenes con Dirección de Arte y Data Viz Honesta

---

## 1. Iconografía de Precisión

- **Prohibiciones:** Cero emojis o glifos Unicode como iconos funcionales; cero mezcla de librerías de iconos sobre una misma superficie; cero iconos rasterizados (usar SVG).
- **Emparejar grosor de trazo con peso tipográfico (grilla 24px):**
  | Texto adyacente | Grosor de trazo (`stroke-width`) |
  |---|---|
  | Regular (400), `14–16px` | `1.5px` |
  | Medium / Semibold (500–600) | `2px` |
  | Bold (700) o icono independiente enfatizado | `2.5px` |
- **Tamaño y redibujado:** Usar tamaños nativos de la grilla (`16`, `20`, `24`) o `1em–1.25em` relativo a la altura de mayúsculas (*cap height*). Probar todo icono a `16px` y usar glifos simplificados para tamaños pequeños en lugar de encoger arte complejo.
- **Un solo SVG recoloreado por estado (`currentColor`):** Eliminar `fill`/`stroke` hardcodeados al importar; controlar `hover`, `selected` y `disabled` vía CSS `color` y `opacity`.
- **Outline por defecto, Fill en activo:** Usar variante *outline* en reposo (toolbars, listas, inline) y *fill* para el estado activo/seleccionado (tab activo, favorito, bookmark), transicionando con el cross-fade contextual de [`05-interaction-states-and-motion.md`](05-interaction-states-and-motion.md).
- **Nomenclatura y accesibilidad:** Nombrar por objeto literal (*cronómetro*, no *velocidad*). Mostrar etiquetas de texto visibles en navegación primaria e iconos no universales. Dar nombre accesible (`aria-label`) a botones de solo icono y marcar iconos decorativos con `aria-hidden="true"`.
- **Volteo en RTL (`[dir="rtl"]`):**
  - **Voltear (`scale: -1 1`):** Flechas atrás/adelante, chevrons de navegación, alineación de texto, listas, sangría, icono de enviar direccional, ondas de sonido ligadas a lectura.
  - **NO voltear:** Logos/marcas, checkmarks, relojes, tazas, lápices, controles de reproducción multimedia.
- **Iconos oficiales de marcas y tipos de archivo a todo color:** Cuando la interfaz nombra una herramienta real (Slack, Google Docs, GitHub, Steam) o tipo de archivo (`pdf`, `docx`, `xlsx`), usar su **icono oficial a todo color** servido como archivo local (nunca CDN en runtime, nunca imitaciones dibujadas a mano ni letras en círculos). Colocarlos sobre un tile claro en superficies oscuras para que sus colores lean; las marcas negras (GitHub, Apple, X) cambian a blanco en fondo oscuro. Reservar variantes monocromáticas (`--mono`) para filas de logos de clientes o links sociales del footer, y añadir el aviso legal en el footer (*"Los nombres y logotipos de productos son marcas registradas de sus respectivos propietarios"*).

---

## 2. Imágenes con Dirección de Arte y Fotografía Honesta

- **Omitir fotos decorativas** en espacios de trabajo densos donde compiten con los controles.
- **Activos propios y rutas seguras:** Cuando la imagen suma valor y existe herramienta de generación (`generate_image`), generar **un visual único por ítem** guardado dentro del proyecto con rutas relativas. Sin herramienta de generación, crear SVGs inline a medida, Canvas/CSS o usar activos del usuario. **Nunca** inventar URLs externas ni hardcodear rutas absolutas locales de máquina.
- **Coherencia de encuadre y luz:** Emparejar el *aspect ratio* generado (`16:9`, `4:5`, `3:2`, `1:1`) con el contenedor CSS, mantener **una sola luz y gradación cromática** en toda la página (nunca mezclar estudio negro con luz día ni HDR con snapshot), y componer espacio negativo limpio para que el texto superpuesto alcance WCAG AA sin scrims oscuros sucios.
- **Integridad fotográfica y cero filtros destructivos:**
  - **Nunca** aplicar filtros halftone, dither, duotono, grano, glitch o `mix-blend-mode` sobre fotografías reales.
  - **Nunca** repetir la misma fotografía dos veces en una página (ni recortada ni espejada).
  - **Cero clichés de stock de categoría:** Evitar latte art cenital, cama hecha genérica, harina lanzada sobre fondo negro, manos estrechándose o locales/personas identificables de terceros pasados como propios.
  - **Regla "Un objeto nunca carga toda la página":** Mostrar el producto u objeto completo en el hero y en **máximo 2 secciones más**; las demás secciones deben mostrar uso en contexto, detalles/piezas de cerca, personas con el producto, diagramas o tipografía.
  - **Política de *Stand-ins*:** Si faltan fotos del cliente, usar *stand-ins* licenciados del mismo tipo de sujeto (nunca mood stock abstracto ni dibujos), listarlos **en el reporte de entrega** (nunca con notas de "ejemplo" ni captions disculpándose en la página, *ver [C-23](00-contradictions-resolution.md)*).
- **Contornos orgánicos reales:** No aproximar siluetas fotográficas orgánicas con `clip-path` poligonales de muchos vértices; usar mattes alfa / recortes reales.

### 2.1 Receta de Prompts de 7 Partes y Blending por Máscara Radial
Cuando una escena o render 3D se genera con IA, estructurar el prompt en 7 componentes:
1. **Subject:** Sujeto físico concreto en una frase sobria.
2. **Setting:** Entorno inmediato sin clutter ni objetos aleatorios.
3. **Light and Palette:** Coincidente con la rampa de la página (nombrar el hex de fondo y dirección de luz).
4. **Style:** Dirección visual coherente (*cinematic photograph, matte 3D render, editorial print*); evitar pedir "grano de película" ruidoso.
5. **Composition:** Asimetría calculada (sujeto en una mitad, otra mitad vacía y calmada para el titular; 20% inferior neutro para que emerja la vista previa).
6. **Exclusions:** `No text, no letters, no logos, no user interface, no watermarks, no glowing abstract blobs`.
7. **Format:** Relación de aspecto exacta del contenedor a densidad `2x` (WebP/AVIF).

```css
.hero-visual-mask {
  mask-image: radial-gradient(ellipse at center, rgba(0, 0, 0, 1) 60%, rgba(0, 0, 0, 0) 100%);
  -webkit-mask-image: radial-gradient(ellipse at center, rgba(0, 0, 0, 1) 60%, rgba(0, 0, 0, 0) 100%);
}
```

### 2.2 Tratamientos Generativos en Canvas 2D (Solo Visuales Técnicos, Ver [C-28](00-contradictions-resolution.md))
Nunca aplicar sobre fotografías reales. En visuales generativos `tech`:
- **Matriz de Glifos ASCII por dominio:** Finanzas (`. : 1 7 4 0 8 $ %`), DevTools (`. : / { } < > = #`), Música (`c d e g a ♭ ♯`), Telemetría (`. · : | + ▪`).
- **4 Invariantes GPU Obligatorias:** (1) Invocar `getImageData` **una sola vez** al cargar, jamás en `requestAnimationFrame`; (2) pre-renderizar glifos en *offscreen canvas* atlas y copiar con `drawImage`; (3) pausar fuera de vista con `IntersectionObserver`; (4) limitar a `8–12 FPS` mutando solo un subconjunto estocástico de celdas.
- **Halftone / Duotone:** Radio proporcional a luminosidad (`radio = brillo * celda / 2`), o duotono CSS ultraliviano (`mix-blend-mode: color` / SVG `feColorMatrix`).

---

## 3. Diagramas de Sistema vs. Fragmentos de UI Reales

- **Cuándo usar un Diagrama:** Cuando el punto es explicar **cómo se conectan las cosas** (`hub`, `ring`, `tree`, `lanes`, `fanin`, `bowtie`, `sync`, `timeline`, `grid`). Máximo `8` radios o `12` nodos por tarjeta (si está saturado, convertir en lista). Etiquetas llanas de `1–3` palabras (sin nodos de jerga como *"Capa de orquestación"*). Presupuesto: `0–2` con pulsos en `tech`; `0–1` estático en `product/service`; `0` en `place`.
- **Cuándo usar un Fragmento de UI Vivo:** Cuando el punto es mostrar **qué ve o hace el usuario** (un diff rojo/verde con botón *Accept* para code review, una factura real, un pipeline CI). Renderizarlo como **HTML real a tamaño real** (`13px` texto, `12px` meta, nunca `< 11px`), con datos realistas del dominio.
- **Regla de encuadre y desvanecimiento en paneles:** Todo fragmento dentro de un panel debe dejar **`>= 24px` de margen libre** o quedar **cortado por `>= 24px`** con un fade (`.stage--fade-b` / `--fade-br`) que **nunca recorte el punto clave** (la fila activa, el botón o la cifra principal). Evitar astillas de `1–23px` en cualquier borde y evitar centrar un diálogo pequeño en medio de un panel vacío.

---

## 4. Visualización de Datos Honesta (Principios de Tufte)

- **Maximizar el *Data-Ink Ratio*:** Eliminar bordes superior y derecho, efectos 3D, gradientes ornamentales y grillas pesadas (sin grilla por defecto, o solo horizontal con opacidad `<= 0.12`).
- **Etiquetado directo:** Etiquetar series directamente junto a los datos en lugar de obligar al ojo a saltar a leyendas distantes.
- **Color con propósito:** Series de contexto en gris neutro + `1` color focal (máximo `4` categorías simultáneas; rampas secuenciales para magnitud, divergentes solo alrededor de un punto medio real).
- **Integridad de ejes y formas:**
  - Los gráficos de barras **deben empezar el eje Y en cero**.
  - Gráficos de línea/dispersión continuos pueden usar ejes *range-frame*.
  - **Prohibido doble eje Y** (usar *small multiples* apilados compartiendo el eje X).
  - Preferir barras horizontales ordenadas sobre gráficos de pastel (*pie charts*).
  - Incluir línea de referencia o benchmark cuando aporte contexto.
  - Los títulos deben enunciar el **hallazgo**, no repetir los nombres de los ejes.
- **Accesibilidad de datos:** Prohibido depender solo de `:hover` para leer valores; exigir soporte táctil, clic, teclado y alternativa tabular o textual accesible.
- **Stat Cards sin ruido y Jerarquía de Gráficos (`R-14`):**
  - Las *stat cards* muestran cifra grande, etiqueta y delta con referencia (`+12% vs mes anterior`); **prohibido** añadir micro-sparklines o barras decorativas por relleno.
  - **Un solo gráfico dominante por pantalla** (`>= 2/3` de ancho, `280–360px` de alto); presentar datos secundarios en tablas o listas ranqueadas, nunca compitiendo con un segundo gráfico idéntico. Solo la serie activa lleva el color de acento; el resto permanece en tonos neutros.
