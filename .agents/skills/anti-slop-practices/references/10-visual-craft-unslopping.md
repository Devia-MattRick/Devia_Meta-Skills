# Anti-Slop: Artesanía Visual, Dirección de Producto y Pipeline de Rediseño

> Especificación autoritativa para dirección de producto, pipeline de rediseño secuencial, rampas cromáticas neutras, geometría de radios y tratamientos visuales en código.
> Parte del Sistema Definitivo Anti-Slop.
> Incorpora y adapta las prácticas y metodologías de `unslop` creadas por Damir Sokolovsky ([@heydamir](https://x.com/heydamir), [heydamir.design/unslop](https://heydamir.design/unslop)), bajo licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

---

## 1. Filosofía de Artesanía: Dónde Reside la Riqueza

La interfaz generada por IA (vibecoded UI) fracasa de formas predecibles: cada superficie brilla, cada etiqueta tiene un emoji, los espacios son arbitrarios y el copy grita.
Eliminar el contenido genérico es solo la mitad del trabajo. Una pantalla que queda limpia pero podría pertenecer a cualquier producto es simplemente la siguiente plantilla genérica.

> **La Regla de Oro de la Riqueza Visual:**  
> **El slop dispersa color y efectos sobre el cromo:** fondos con gradientes púrpura, botones brillantes, bordes de neón y etiquetas con destellos.  
> **La artesanía mantiene el cromo en silencio (*Quiet Chrome*) y concentra la riqueza en uno o dos momentos de contenido (*Moments*)** que la gente recuerda: un objeto renderizado, un gráfico multiserie con curvas suaves o una escena visual que pertenece al mundo del producto.

---

## 2. La Fórmula de Dirección en 5 Líneas (Product Direction)

Antes de editar o generar una sola línea de código en una interfaz, redacta **cinco líneas precisas**. Derívalas directamente de lo que la página dice que hace el producto y para quién es, **nunca de lo que está de moda**.

1. **Product (Producto):** Qué hace y para quién, en una sola oración sobria y exacta.
2. **Character (Carácter):** Dos o tres palabras concretas (ej. *calmo, exacto, ligeramente cálido* o *veloz, técnico, lúdico*).  
   > [!WARNING]
   > Quedan terminantemente prohibidas palabras genéricas como `clean`, `modern`, `sleek`, `minimal` o `premium`. Esas palabras describen cualquier plantilla y no definen una dirección.
3. **World (Mundo):** El entorno físico o material al que el producto pertenece naturalmente:
   - Una app de notas vive cerca del *papel, madera y tinta*.
   - Una herramienta de monitoreo/infraestructura vive cerca del *instrumental, consolas y turnos nocturnos*.
   - Una app de viajes vive cerca de los *mapas, brújulas y luz de ventana*.
   - Una API financiera vive cerca del *dinero, recibos impresos y tarjetas físicas*.  
   Este *World* determina el tinte de las rampas neutras, el color de acento y la imaginería visual.
4. **Moments (Momentos):** Uno o dos lugares específicos donde la pantalla adquiere color rico, materialidad física y detalle:
   - Una tarjeta física o dispositivo renderizado dentro de la vista previa del producto.
   - Un gráfico principal donde cada serie cromática tiene un significado real.
   - Un objeto del mundo colocado junto al bloque de contenido principal.
5. **Signature (Firma):** Un único micro-detalle característico que solo este producto tendría, aplicado con estricta consistencia:
   - Un punto de estado en vivo para monitoreo.
   - Keycaps de atajos de teclado para herramientas de desarrollo.
   - Subrayados orgánicos para una app educativa.
   - Una línea de ruta trazada para una app de logística.  
   *Exactamente un detalle distintivo, nunca cinco.*

---

## 3. El Pipeline de Rediseño en 9 Pasos Secuenciales

Cuando se realiza una refactorización de interfaz en modo `AFTER` o `DURING`, ejecuta los cambios en este **orden estricto de capas**. Cada capa transforma cómo se percibe la siguiente:

```
[1. Spacing] ──> [2. Color] ──> [3. Icons] ──> [4. Copy] ──> [5. Type]
                                                                  │
[9. Motion]  <── [8. Visuals] <── [7. Details] <── [6. Layout] <──┘
```

### Paso 1: Spacing (Espaciado y Ritmo)
- **Escala canónica basada en 4px:** `4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128`.
- Todo margen, padding, gap y alto fijo es múltiplo de 4. Se eliminan valores arbitrarios (`mt-[13px]`, `py-[11px]`).
- **Misma entidad, mismo tamaño:** Todas las filas de una lista comparten idéntica altura y gap; todas las tarjetas hermanas comparten el mismo padding.
- **El espacio expresa agrupación:** La separación interna de un grupo es menor que la separación entre grupos diferentes.
- **Alineación rigurosa:** Iconos en una columna exacta, etiquetas iniciando en la misma línea, números alineados a la derecha en columna.
- **Densidad de navegación:** Las filas de sidebar miden de 32 a 36px con 2 a 4px entre ellas. La etiqueta de sección se sitúa más cerca de sus ítems (ej. 24px arriba, 8px abajo).

### Paso 2: Color (Quiet Chrome y Rampas Tintadas)
- Construye desde **una sola rampa neutra**, tintada hacia el *World* de la dirección (*Graphite*, *Warm* o *Ink*).
- En aplicaciones y dashboards, fondos, tarjetas, bordes y texto permanecen neutros. El contenido y los *Moments* llevan el color.
- **Exactamente tres roles de texto:** Primario, secundario y atenuado (muted).
- **Un solo color de acento en el cromo:** Usado con moderación extrema (acción principal, selección activa o la cifra clave). Debe cumplir contraste 4.5:1.
- **Bordes capilares sutiles:** Opacidad de 6% a 10% del color de texto primario.
- Se eliminan gradientes de tono a tono, texto con gradiente, resplandores de color (glows) y fondos con manchas borrosas.

### Paso 3: Icons (Iconografía Unificada)
- Se erradica cada emoji utilizado como icono de navegación, decoración o viñeta (🏠, 📥, 🚀, 💰, ⚠️, 📈, 🔥, ✨).
- Un único set de iconos de línea (ej. Lucide o el set existente del proyecto) a tamaño único (16 o 18px) con trazo uniforme (1.5px).
- Los iconos adoptan el color del rol de texto secundario o atenuado; nunca colores propios ni fondos de color individuales.
- El contenedor del icono tiene ancho idéntico en cada fila para garantizar alineación de las etiquetas.

### Paso 4: Copy (Textos Orientados al Contexto)
- Los titulares declaran lo que el producto hace y para quién con hechos concretos de la página.
- Sin signos de exclamación en interfaces (y jamás `!!`).
- Sin titulares de saludo genérico (`Bienvenido de nuevo, Juan! 👋`); el título nombra el contexto o período (`Octubre 2026`, `Panel de Facturación`).
- Etiquetas concisas (`Buscar`, no `Buscar cualquier cosa...`).
- Toda variación métrica incluye su referencia (`+12% vs mes anterior`, no `+12%!!`).
- Titulares, botones y etiquetas terminan sin punto final.
- Erradicación de palabras de moda vacías (*supercharge, seamless, unlock, revolucionario*).
- Datos de prueba plausibles con nombres y cifras realistas, nunca `123,456` o `[X]`.

### Paso 5: Type (Tipografía con Jerarquía Estricta)
- Selección tipográfica basada en el *Character* del producto (ver tabla de familias).
- Escala restringida y solo dos pesos: 400 y 500 (600 exclusivamente para énfasis excepcional). Sin encabezados 800 o 900.
- La jerarquía proviene del tamaño y contraste de color, no del grosor excesivo.
- *Sentence case* en todas partes (eliminar mayúsculas sostenidas con tracking abierto como `NAVIGATION` o `TOTAL PAGADO`).
- Cero tracking negativo en texto pequeño (<16px).
- Números con `tabular-nums` y formato uniforme en toda la pantalla.

### Paso 6: Layout (Composición y Proporciones Reales)
- Mantén las secciones y su orden semántico.
- Dashboards y apps con proporciones reales de escritorio: sidebar de 240 a 280px, contenido fluido topado a 1440–1600px, padding de página 24 a 32px.
- Hero de landing page: la composición más potente es una **Escena de fondo completo** con el sujeto a un lado y espacio calmo vacío para el titular, con la vista previa del producto emergiendo desde el borde inferior.
- Sin escena, utiliza división asimétrica (texto en un lado, visual ocupando al menos 50% del ancho).
- Un solo botón primario y como máximo una acción secundaria; el resto sale del hero.

### Paso 7: Details (Micro-Artesanía Geométrica)
- **Ley del Radio Anidado:** $\text{inner} = \text{outer} - \text{padding} \ge 4\text{px}$.
- Los atajos de teclado se presentan como keycaps pequeños y sobrios.
- **Stat Cards sin adornos:** Número grande, etiqueta y delta comparativo. Cero sparklines o mini-barras decorativas añadidas por rellenar.
- **Jerarquía de Gráficos:** Un solo gráfico principal dominante ($\ge 2/3$ de ancho, 280–360px de alto). Datos secundarios en tablas o listas ranqueadas.
- Un acento por gráfico: solo la serie activa lleva el acento; el resto se mantiene en tonos neutros.
- Estado activo como un escalón sutil de superficie con resalte superior capilar (`inset 0 1px 0 rgba(255,255,255,0.1)`), no un gradiente con brillo.

### Paso 8: Visuals (Representación Verídica del Producto)
- Eliminación de rellenos decorativos: orbes 3D flotantes, nebulosas púrpuras, cerebros holográficos, robots o cuadrículas cibernéticas.
- La pantalla muestra el producto real: maquetar en código una vista previa funcional con datos plausibles que demuestre la promesa del titular.
- Si se genera un visual mediante IA, aplicar la receta de prompts de 7 partes y difuminar los bordes hacia el fondo con máscaras CSS.

### Paso 9: Motion (Movimiento con Propósito de UX)
- Eliminar animaciones en bucle sin motivo (`animate-pulse`, `animate-ping`, brillos palpitantes, shimmers continuos).
- Eliminar `transition-all` y `hover:scale` en tarjetas.
- Una sola curva de aceleración para toda la interfaz: `cubic-bezier(0.22, 1, 0.36, 1)`.
- Transicionar exclusivamente propiedades optimizadas por GPU: `opacity`, `transform`, `color`, `background-color`, `border-color`. Jamás animar `width`, `height`, `top` o `left`.

---

## 4. Rampas Neutras Tintadas y Tokens Canónicos

### Rampas para Modo Oscuro (Dark Theme)

| Rol | Graphite (Equilibrado) | Warm (Humano / Papel) | Ink (Técnico / Noche) |
| :--- | :--- | :--- | :--- |
| **Superficie profunda (Sidebar)** | `#0f0f10` | `#12110f` | `#07080d` |
| **Fondo de página** | `#141415` | `#161513` | `#0b0d14` |
| **Tarjeta / Contenedor** | `#19191b` | `#1c1a18` | `#11141c` |
| **Superficie elevada / Input** | `#232325` | `#262421` | `#1a1e28` |
| **Línea capilar (Borde)** | Texto primario al 8% | Texto primario al 8% | Texto primario al 8% |
| **Texto Primario** | `#ededed` | `#efe9de` | `#eef0f5` |
| **Texto Secundario** | `#a1a1a6` | `#aaa398` | `#a3a9b8` |
| **Texto Atenuado (Muted) e Iconos** | `#85858b` | `#8a847a` | `#7a8296` |

### Rampas para Modo Claro (Light Theme)

| Rol | Graphite | Warm | Ink |
| :--- | :--- | :--- | :--- |
| **Fondo de página** | `#fafafa` | `#f7f4ee` | `#f5f7fa` |
| **Tarjeta / Contenedor** | `#ffffff` | `#fdfbf7` | `#ffffff` |
| **Superficie elevada / Input** | `#f4f4f5` | `#efe9df` | `#eceff4` |
| **Línea capilar (Borde)** | Texto primario al 8% | Texto primario al 8% | Texto primario al 8% |
| **Texto Primario** | `#171717` | `#1f1b16` | `#111827` |
| **Texto Secundario** | `#525252` | `#5e554a` | `#4b5565` |
| **Texto Atenuado e Iconos** | `#737373` | `#7b7266` | `#6b7487` |

### Familias Tipográficas por Carácter

| Carácter del Producto | Familia de Interfaz | Acompañante Opcional |
| :--- | :--- | :--- |
| **Preciso, técnico, calmo** | Geist, Inter, IBM Plex Sans | Geist Mono, JetBrains Mono (para cifras y metadatos) |
| **Cálido, amigable, humano** | Instrument Sans, DM Sans, Figtree | Instrument Serif o Newsreader (solo para el titular hero) |
| **Editorial, artesanal, literario** | Inter o Instrument Sans | Newsreader, Instrument Serif o Fraunces |
| **Lúdico, audaz** | Space Grotesk, Bricolage Grotesque | Mono correspondiente para etiquetas |

---

## 5. Receta de Prompts para Visuales de Hero y Escenas

Cuando una landing page requiere una escena o un objeto 3D/renderizado generado por IA, formula el prompt con esta estructura de 7 componentes:

1. **Subject:** El sujeto físico en una frase sobria y concreta (ej. *un faro solitario sobre una costa rocosa oscura con su haz proyectándose en la niebla*).
2. **Setting:** El entorno inmediato, sin clutter ni objetos aleatorios.
3. **Light and Palette:** Coincidente con la rampa de la página. Nombra el color hexadecimal de fondo para facilitar el fundido y especifica la dirección de la luz.
4. **Style:** Dirección visual coherente (ej. *cinematic photograph, matte 3D render, editorial print, painted animated film background*). Evita pedir "grano de película" o texturas ruidosas que la IA interpreta como artefactos visuales.
5. **Composition:** Asimetría calculada: sujeto en una mitad (ej. mitad derecha), dejando la otra mitad vacía y calmada para albergar el texto del titular. El 20% inferior debe ser neutro para que la vista previa del producto emerja limpiamente.
6. **Exclusions (Negative Prompt):** `No text, no letters, no logos, no user interface, no watermarks, no glowing abstract blobs`.
7. **Format:** Relación de aspecto del contenedor a 2x de densidad para nitidez retina (WebP / AVIF).

### Integración en CSS: Blending por Máscara Radial
Para que la imagen generada se funda sin cortes duros en la rampa de fondo:

```css
.hero-visual-mask {
  mask-image: radial-gradient(ellipse at center, rgba(0, 0, 0, 1) 60%, rgba(0, 0, 0, 0) 100%);
  -webkit-mask-image: radial-gradient(ellipse at center, rgba(0, 0, 0, 1) 60%, rgba(0, 0, 0, 0) 100%);
}
```

---

## 6. Tratamientos Generativos en Canvas 2D (Efectos en Código)

Técnicas en código para convertir imágenes genéricas en material con identidad técnica propia del producto, respetando invariantes duras de GPU:

### 1. Renderizado en Glifos (ASCII / Matriz de Caracteres)
Dibuja la imagen como una matriz de caracteres donde el brillo determina el glifo seleccionado, utilizando símbolos del dominio:
- **Finanzas / Pagos:** `. : 1 7 4 0 8 $ %`
- **Herramientas de Desarrollador / Código:** `. : / { } < > = #`
- **Música / Audio:** `c d e g a ♭ ♯`
- **Telemetría / Datos:** `. · : | + ▪`

#### Invariantes Críticas de Rendimiento GPU:
1. **Lectura única de píxeles:** Invocar `getImageData` exactamente una vez al cargar la imagen. **Jamás llamarlo dentro de `requestAnimationFrame`**, ya que detiene el pipeline de renderizado y hunde los FPS.
2. **Atlas pre-renderizado:** Dibujar la cuadrícula de glifos en un canvas fuera de pantalla (*offscreen canvas*) y transferir con `drawImage`.
3. **Pausado fuera de vista:** Conectar `IntersectionObserver` para suspender el bucle de animación cuando el canvas no esté visible.
4. **Frecuencia acotada:** Ejecutar la animación a 8–12 FPS, no a 60 FPS, modificando solo un subconjunto estocástico de celdas por fotograma.

### 2. Dithering y Semitonos (Halftone)
- **Halftone:** Puntos sobre cuadrícula cuyo radio escala con la luminosidad (`radio = brillo * celda / 2`), utilizando tinta única sobre el fondo de la rampa.
- **Duotone en CSS:** Alternativa ultraliviana sin canvas: imagen en escala de grises con `mix-blend-mode: color` utilizando el color de acento o filtro SVG `feColorMatrix`.

---

## 7. Herramientas de Automatización en `scripts/`

El repositorio incluye dos herramientas de automatización basadas en Playwright:

### 1. Captura Hermética de Sitios en Vivo (`scripts/snapshot.mjs`)
Descarga cualquier página web en vivo y la convierte en un archivo HTML completamente autocontenido para auditorías o rediseños offline:
- Inyecta hojas de estilo externas y convierte recursos/fuentes a Data URIs en base64 (<3MB).
- Elimina scripts de rastreo, loaders y normaliza la preferencia de color (`--dark` o `--light`).
- Guarda un screenshot testigo `.live.png` junto al `.html`.

```bash
node skills/anti-slop/scripts/snapshot.mjs https://example.com landing-original.html --dark
```

### 2. Generador de Video Story de Rediseño (`scripts/story.mjs`)
Genera un video en formato cuadrado (1:1) o panorámico (`--wide` 16:9) que muestra la transformación morphing de la interfaz paso a paso:
- **Transición fluida en el lugar:** Las clases `.s1`, `.s2`, etc., aplican cambios incrementales de CSS (espaciado, radios, colores) con retardo espacial en onda (`--wave`).
- **Roll de texto letra por letra:** Transición suave de textos modificados (`.swap > .to .ch`).
- **Reglas dinámicas de medición roja:**
  - `data-gap="main"`: Rulers rojos que miden distancias en píxeles y se tornan blancos al fijarse.
  - `data-radius`: Cuadros de selección que marcan el radio de las esquinas.
  - `data-slop="Texto degradado"`: Etiquetas que señalan defectos detectados en el paso de auditoría inicial.

```bash
# Previsualización interactiva en ventana de navegador:
node skills/anti-slop/scripts/story.mjs story.html --play

# Renderizado final en MP4 (requiere Playwright y ffmpeg):
node skills/anti-slop/scripts/story.mjs story.html rediseño.mp4
```

---

## 8. Atribución y Licencia

Este módulo adapta principios de diseño, rampas cromáticas, fórmulas matemáticas de radios y herramientas de rediseño originadas en el proyecto **unslop**, creado por **Damir Sokolovsky** ([@heydamir](https://x.com/heydamir)), distribuido bajo licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se preserva este reconocimiento en todas las copias y trabajos derivados.
