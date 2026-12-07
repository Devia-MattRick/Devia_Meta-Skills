# Estilo S-01 — Clichés de AI Slop y Trampas de Homogeneización

Este documento cataloga patrones **estéticos** sobreusados para evitarlos como reflejo automático. *Regla de oro:* el brief explícito del usuario siempre manda; si un proyecto pide deliberadamente un estilo, ejecutarlo con rigor en lugar de rechazarlo por dogma.

---

## 1. Clichés de AI Slop de 1er Orden (Reflejos Estadísticos por Defecto)

1. **Cyber-Dark por defecto:** Fondo casi negro o azul-pizarra oscuro + un único acento neón púrpura/azul + halos de brillo (*glow*) sin desplazamiento + glassmorphism meramente ornamental.
2. **Plantilla de Landing Fija:** Hero centrado + píldora de categoría + `3` tarjetas idénticas (icono + título + texto) + fila de métricas/KPIs sin fuente + testimonios genéricos.
3. **Editorial-Warm por defecto:** Fondo crema/pergamino cálido + display serif de alto contraste + acento terracota o rojo señal (activado automáticamente por cualquier mención a *"artesanal"*, *"comida"*, *"cálido"* o *"vintage"*).
4. **Broadsheet-Tech por defecto:** Líneas finas editoriales + serif cursiva display + micro-etiquetas monoespaciadas con tracking exagerado.
5. **Disfraz Neobrutalista:** Tinta plana saturada + cajas negras + sombras duras desplazadas (`4px 4px 0`) + tipografía condensada pesada fuera de un mundo genuinamente neobrutalista.
6. **El "Nuevo Default" (Slop Minimalista Silencioso):** Todo sobre blanco o gris claro, cada grupo encerrado en tarjeta redondeada con borde gris `1px` y sombra suave, **iconos en cuadrado tintado (`icon-tile`)**, **puntos de estado decorativos (`status-dot`)** sin respaldo textual/de forma, **etiquetas en mayúsculas con tracking (`tracked-caps-label`: `OVERVIEW`, `QUICK ACTIONS`)**, subtítulos grises que repiten el título y filas de `3` stat tiles al inicio de cada pantalla.
7. **Clonación no solicitada de productos populares (`R-30`):** Imitar la estética de Linear, Vercel, Stripe o Notion sin solicitud explícita del usuario.

---

## 2. Trampa Anti-Slop (Homogeneización de 2do Orden)

**Regla autorreflexiva obligatoria:** Cualquier protocolo anti-slop que aplique listas negras rígidas sin contexto de producto acaba creando un *nuevo* cliché (por ejemplo, forzar fondos crema + serif editorial o fondos casi negros con un solo trazo luminoso en todas partes). Todo sistema debe auditar y desactivar su propia huella estilística en cuanto detecte repetición mecánica.

---

## 3. Rechazos Explícitos de Superficie y Ornamento

- **Eyebrows / Kickers sobre encabezados:** Prohibición por defecto *(ver [C-12](../00-contradictions-resolution.md))*. Eliminar etiquetas `.eyebrow`, `.kicker` o líneas `"Ubicación · Lote · Estado"` encima de `<h1>`/`<h2>`.
- **Chips, badges y etiquetas decorativas no interactivas:** Prohibidos de cualquier forma (cápsula redondeada o caja rectangular con borde) encima de títulos, sobre imágenes o dentro de tarjetas. Reservar formas de cápsula/borde para controles interactivos o celdas de estado semántico reales en tablas/APIs.
- **Numeración decorativa y telemetría falsa:** No prefijar títulos con `01`, `02`, `[ 01 / 04 ]` o números romanos salvo secuencias reales. Omitir puntos `"LIVE"` sintéticos, avisos `"SCROLL"` o texto rotado en los bordes.
- **Texto con gradiente:** El énfasis proviene del peso, la escala y el contraste, no de rellenos con gradiente.
- **Halos de brillo sin desplazamiento:** Las sombras deben tener offset y difusión suave; evitar `0 0 24px neon`.
- **Imitación física falsa:** Evitar biseles CSS, *embossing*, metal estampado o tiza sintética; no usar rellenos planos bajo trazos finos para fingir grabado.
- **Fuentes cliché en superficies *Persuadir/Experimentar* greenfield** *(ver [C-06](../00-contradictions-resolution.md))*: Evitar por reflejo `Fraunces`, `Playfair Display`, `Cormorant`, `Lora`, `Crimson`, `Newsreader`, `Syne`, `Space Grotesk`, `Space Mono`, `IBM Plex`, `Inter` (como display), `DM Sans`, `DM Serif`, `Outfit`, `Plus Jakarta Sans`, `Instrument Sans`, y fuentes de sistema display (`Impact`, `Arial Black`) en páginas *own-world*.
- **Símbolos cargados fuera de la decoración:** Prohibido usar emblemas asociados a militarismo, supremacismo u odio (rayos del Sol Naciente, bandera confederada, insignias nazis) como motivos gráficos.
