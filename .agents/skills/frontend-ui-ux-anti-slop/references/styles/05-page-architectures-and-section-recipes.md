# Estilo S-05 — Arquitecturas de Página y Recetas de Secciones por Tipo de Negocio

Este documento consolida las arquitecturas de página, composiciones fotográficas y recetas estructurales por tipo de negocio para superficies **Persuadir** (provenientes de `taste-skill-main` v2.5.1), desacopladas del piso técnico agnóstico (`01–09`).

---

## 1. Planes de Página por Tipo de Negocio

1. **Software (App, SaaS, AI, DevTool, Fintech):**
   - **Secuencia base:** Nav → Hero → `[logo-row real]` → **`app-frame`** (la app completa en 2 paneles a ancho de `.wrap` dentro de las primeras 3 secciones: lista izquierda `5fr` + ítem abierto derecha `7fr`; nunca mostrar el producto solo como fragmentos pequeños flotando en paneles) → `2–3` secciones de features en layouts distintos (`features-2x2`, `bento`, `split-text-left`, `tabs-tour` solo por clic, `chapter`, `steps`) → `[integraciones como diagrama hub/fanin o grilla >= 9 iconos reales]` → `[prueba real del brief]` → `[pricing-two / pricing-three / comparison-table]` → FAQ abierto → `footer.closing`.
   - **Prohibido:** Personas de stock frente a pantallas, renders 3D reemplazando el producto, dashboards genéricos en lugar del sujeto real (ej. code review = diff rojo/verde con botón *Accept*).

2. **Gaming (Juego o estudio lanzando un juego):**
   - **Secuencia base:** Nav → Hero (nombre del juego + género + fecha/estado real sobre arte clave o foto de ambientación) → `[trailer frame]` → El mundo (full-bleed) → Qué haces (`3–5` tarjetas abiertas con `1` verbo cada una + captura 16:9) → `[diagrama de sistema del juego]` → Plataformas y ediciones (iconos reales de Steam, PlayStation, Epic Games; Xbox y Nintendo en texto, nunca dibujados) → `[prensa real]` → `[FAQ]` → `footer.closing` (CTA: *Add to Steam wishlist* / *Pre-order*).
   - **Prohibido:** Widgets/fragmentos de UI SaaS, héroes que no nombran el juego, efectos abstractos reemplazando el arte clave.

3. **Producto Físico y Hardware:**
   - **Secuencia base:** Nav → Hero (el producto **grande**, `80–100%` del marco o en escenario ancho sin caja gris) → Línea/modelos (`line-up` con precios "desde" si existen, nunca tabla mensual) → `2–3` secciones de beneficio con composiciones variadas (máx. 3 secciones con el producto completo; el resto: uso en contexto, detalles de piezas, personas) → Especificaciones (`rows--spec`) → Prueba real → `[visit-map]` → `[FAQ <= 5]` → Orden/Compra (con *swatches* de color que cambian realmente la imagen) → `footer.closing`.
   - **Regla de oro:** Toda promesa en un titular debe verse en la foto. Si no hay fotos del cliente, usar *stand-ins* fotográficos licenciados del mismo tipo de objeto (render 3D solo si el brief pide 3D explícitamente).

4. **Servicio (Clínica, firma, agencia, estudio, oficio):**
   - **Secuencia base:** Nav → Hero → `services-list` (o `peek-list` si cada servicio tiene su propia foto) → Trabajos (`3–6` fotos reales o `photo-pair`) → `steps` → `people-row` (solo equipo real) → Prueba real → `[precios fijos]` → `[FAQ]` → `booking-form` con dirección → `footer.closing`.
   - **Prohibido:** UI de software que la firma no opera, apretones de manos de stock, logos de clientes inventados, pestañas (*tabs*).

5. **Lugar Físico (`place`: café, panadería, hotel, tienda, gym, estudio con puerta):**
   - **Escala por cantidad de fotos reales:**
     - **Full (`12–20` fotos, `<= 6` pantallas):** Hero fotográfico (`480px` alto, sin texto encima; palabras debajo sobre fondo plano) → Visita en pantalla 2 (dirección, horarios `<dl class="hours" data-tz>`, acceso) → Oferta (menú/habitaciones/productos en texto abierto, nunca PDF ni tabs) → El lugar → Pedidos/Reserva → `footer.closing`.
     - **Compact (`8–12` fotos, `4–5` pantallas):** Hero → Visita → Oferta → `[El lugar]` → `footer.closing`.
     - **Short (`< 8` fotos, `3` pantallas, máx. `2,700px` en `1440`):** Hero → `1` sección combinada (oferta + visita en 3 columnas) → `footer.closing`.
   - **Variedad diseñada sin efectos:** Nunca 2 secciones seguidas alrededor de una sola foto; variar composiciones entre Oferta y Lugar + `1` momento tipográfico (`address` o `name` en display) + `1–2` momentos foto/tipo.

---

## 2. Las 5 Composiciones Fotográficas (Variedad sin Efectos)

Aplicables a `place` y `product` (bordes cuadrados en `place`; una sola luz/grado; sin texto sobre la foto):

| Composición | En Escritorio (`1440px`) | En Móvil (`390px`) |
|---|---|---|
| **`bleed`** | Encabezado en `.wrap`, luego `1` foto a ancho completo (`1440×560`); máx. `1` vez, nunca justo tras el hero | `390×488` (crop `4:5`) |
| **`pair`** | `2` fotos en `span-6` con igual relación (`4:3` o `4:5`), bordes superiores alineados | Apiladas (`342px`, `24px` gap) |
| **`trio`** | `3` fotos asimétricas: `span-5` (`4:5`), `span-4` (`1:1`) y `span-3` (`4:3`), todas alineadas arriba | Primera `342px`, las otras dos en `2-up` (`165px`) |
| **`strip`** | `4` detalles `1:1` (`span-3`) o `6` (`span-2`) de borde a borde mostrando manos, herramientas y materiales | `2-up` (`165px`, máx. 4) |
| **`tall-small`** | Foto alta `4:5` (`span-6`) a la izquierda; a la derecha encabezado arriba y foto `1:1` (`span-3`) abajo alineada al pie | Texto → foto alta (`342px`) → foto chica (`165px`) |

---

## 3. Ranuras para Activos del Cliente (*Client Slots*)

Cuando el brief menciona activos que aún no fueron entregados (tráiler, arte clave, capturas in-engine, renders CAD, modelo explotado):
- **Nunca dejar marcos vacíos, grises ni textos de "próximamente".**
- Construir el marco en su relación de aspecto final con un *stand-in* fotográfico verificado y un **comentario HTML buscable** (`<!-- CLIENT FILE trailer: assets/client/trailer.mp4 (1920x1080) -->`).
- En marcos de video/tráiler sin archivo todavía: usar `<video poster="...">` sin `<source>` ni `controls` muertos (solo botón de reproducción si enlaza a una URL real del brief).
- Listar cada *client slot*, su archivo esperado y su *stand-in* en el reporte de entrega.

---

## 4. Variantes de Cierre (*Close*) y Pie de Página (*Footer*)

Integrar siempre el cierre como fila 1 y el directorio/legal como fila 2 dentro de un único `footer.closing`:
- **Cierres:** `close-type` (titular + CTA extragrande), `close-photo` (titular + CTA + foto nueva nunca usada arriba), `close-word` (titular + CTA + nombre de marca a ancho de `.wrap`).
- **Footers:** `footer-columns` (base neutro), `footer-dark` (banda oscura final), `footer-statement` (slab sobre fondo iluminado, solo `tech`), `footer-visit` (dirección grande + cómo llegar + horarios `<dl class="hours">`, para `place` y servicios con sede).
