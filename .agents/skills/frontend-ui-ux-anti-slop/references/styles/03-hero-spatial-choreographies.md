# Estilo S-03 — Coreografías Espaciales de Hero (No Dividido)

Aplicable **únicamente** a superficies en modo **Persuadir** o **Experimentar** que genuinamente ameritan una portada. Nunca asignar mecánicamente por tipo de negocio; adaptar, combinar o inventar con libertad.

---

## 1. Las 4 Direcciones Espaciales de Hero

1. **Escenario Monumental Centrado + Workbench Interactivo:**
   - Un `<h1>` display centrado abarcando `70%–92%` del viewport (opcionalmente incrustando un recorte, tile vivo o token animado **inline entre las palabras del propio `<h1>`**).
   - `1–2` líneas concisas (`<= 25` palabras) + `1` botón primario elevándose sobre un escenario interactivo ancho (`80%–100%`) o vista previa táctil visible por encima del pliegue.
2. **Toma Fotográfica o Lienzo Vivo de Borde a Borde (*Full-Bleed Takeover*):**
   - Fotografía, retrato o lienzo interactivo (shader/fluido) de borde a borde (`width: 100%`, `min-block-size: min(100svh, 52rem)` con relajación `@media (max-height: 520px)`, *ver [`C-16`](../00-contradictions-resolution.md)*) desde `top: 0` detrás de un header sin bordes.
   - Tipografía display y CTA anclados limpiamente en un claro de alto contraste (ej. tercio inferior o centro exacto) sin velos oscuros sucios sobre toda la imagen.
3. **Profundidad por Capas y Oclusión en Primer Plano:**
   - Tipografía monumental de borde a borde posicionada *detrás* de un sujeto recortado central, producto escultórico u objeto interactivo (`z-index` real con matte alfa).
   - Título secundario nítido y acción primaria anclados sobre el horizonte inferior.
4. **Póster de Pared a Pared o Coreografía de Esquina a Esquina:**
   - Tipografía de póster apilada con interlineado apretado (`0.9–1.0`, `clamp(3.5rem, 7.5vw, 8rem)`) dominando la pantalla sobre color-blocking audaz, gradientes pictóricos en el borde superior, formas gráficas que sangran fuera del viewport o tensión diagonal de esquina a esquina.

---

## 2. Tipografía Cinética de Hero

Cuando eleva la narrativa:
- Usar entradas escalonadas por línea/palabra, cintas `<svg><textPath>`, respuesta sutil de peso variable o tracking, o tokens animados inline.
- **Invariante obligatorio:** El titular debe renderizar **visible y legible en reposo** (nunca quedar atascado en `opacity: 0`) y respetar `prefers-reduced-motion: reduce`.
