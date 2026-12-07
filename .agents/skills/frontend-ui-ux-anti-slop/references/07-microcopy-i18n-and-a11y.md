# 07 — Microcopy Anti-Slop, Accesibilidad Estructural (WCAG 2.2) e i18n/RTL

---

## 1. Microcopy Anti-Slop y Lenguaje Directo

- **Integridad factual absoluta:** Cero métricas, reseñas, testimonios, identidades, logotipos o certificaciones inventadas. Usar datos reales verificables o marcadores de posición explícitos *(ver [C-26](00-contradictions-resolution.md))*.
- **Contrato de Delegación SSOT con `humanizer-unslop`:** Esta referencia gobierna exclusivamente el **microcopy de componentes de interfaz** (botones, CTAs, pills, tooltips, modales, navegación, tags, inputs, errores). Toda prosa editorial extensa, artículos, documentación de fondo, Prueba del Horóscopo y cálculo de Slop Score cuantitativo se delegan en la skill `humanizer-unslop`.
- **Higiene de Cromo y Puntuación UI:** Cero signos de exclamación (`!` / `!!`) en interfaces; cero puntos finales en etiquetas cortas, botones, badges, pills y tooltips de 1 línea; cero saludos conversacionales en cabeceras de dashboards (`"Welcome back 👋"` → usar contexto/período real como `"Panel de Facturación"` o `"Octubre 2026"`); toda variación métrica incluye su referencia explícita (`+12% vs mes anterior`).
- **Purga de tics léxicos de IA:** Eliminar vocabulario hueco (*desbloquear, potenciar, elevar, revolucionar, sin fisuras, de siguiente nivel, seamless, elevate, reimagined*), atribuciones vagas (*"los expertos señalan"*), rellenos temporales (*"en el acelerado panorama actual"*), adjetivos apilados antes de cada sustantivo, comentarios sobre el propio diseño, pasiva sin agente y fraseo de chatbot. Evitar guiones largos (`—`) en UI/microcopy generado, preservando siempre verbatim el texto provisto por el usuario *(ver [C-05](00-contradictions-resolution.md))*.
- **Encabezados orientados al beneficio:** Liderar `<h1>–<h3>` con el beneficio para el usuario en lugar de especificaciones crudas (`"Chasis ultraliviano"`, no `"Masa de cabina 2.6 kg"`). Mantener titulares completos sin cortes artificiales `<br><em>`.
- **Consistencia léxica y acciones concretas:** Nunca rotar sinónimos para el mismo objeto o acción. Botones en voz activa, segunda persona, **verbo + objeto** (`"Guardar clave de acceso"`, nunca `"Continuar"`, `"Enviar"`, `"Aceptar"`, `"OK"`).
- **Etiquetas y placeholders:** Etiquetas de campo siempre visibles (nunca reemplazadas por placeholder). Placeholders solo para ejemplos de formato terminados en `…`.
- **Acciones destructivas:** Preferir ventana de *Deshacer (Undo)*. Si se requiere diálogo de confirmación, repetir el verbo destructivo concreto en el botón (`"Eliminar proyecto"`, nunca `"Sí"`/`"Aceptar"`).
- **Presupuesto de palabras por pantalla (Landings):** Mantener la densidad verbal baja: `60–80` palabras por pantalla en `tech` (contando fuera de mocks UI/código/diagramas) y `~34–47` palabras en `product/place/service` (`<= 900` palabras totales por página excluyendo footer). Repetir el nombre real del producto en lugar de rotar *"la plataforma / la herramienta / la solución"*.
- **Formularios honestos:** Máximo `6` campos, altura `48px`, `type="text"` para fechas en páginas no inglesas. Confirmación de envío (`"Solicitud recibida"`) **solo tras respuesta real del endpoint** (nunca mostrar "Gracias" falso en un `mailto:` o `action="#"`).

### 1.1 Registros de Voz (12 Registros) y Tics de Copy de 2da Generación

Para evitar el **"Registro 0" por defecto de los LLMs** (cálido, irónico, modesto, ligeramente literario, cerrando párrafos con un guiño seco), elegir **1 registro por cliente** según rubro y comprador:
1. *Solo hechos* (servicios profesionales, finanzas, B2B).
2. *Técnico y seco con prueba* (devtools, APIs, infra, IA).
3. *Carta del fundador* (productos con postura contra un hábito del mercado).
4. *Autoconsciente y juguetón* (bebidas, snacks, estudios pequeños; nunca en dinero/salud).
5. *Literario y formal* (cosmética, fragancias, diseño de alta gama).
6. *Nombres propios y contención* (hoteles de lujo, arquitectura; nunca usar la palabra "lujo").
7. *Hechos sensoriales en presente* (cafés, panaderías, spas, fitness).
8. *Escena histórica fechada* (negocios con linaje real).
9. *Activista llano* (marcas con métricas reales de impacto).
10. *Rechazo y estrechez* (especialistas y artesanos definidos por lo que NO hacen).
11. *El producto como sujeto* (hardware y productos físicos, casi sin "nosotros").
12. *Apresurado y conversacional* (estudios pequeños, freelancers, portafolios).

**Presupuesto de recursos retóricos por página (Tics de 2da generación):**
- Títulos en 2 fragmentos (`"Doce habitaciones. Tres formas de quedarse."`): **máx. `1`**.
- Títulos de par numérico (`"Cuatro proyectos, cuatro problemas."`): **`0–1`**.
- Cadenas de negación (`"Sin formularios. Sin vueltas."`): **máx. `1`** (solo refutaciones verificables).
- Marcos de contraste (`"X, no Y"`, `"en lugar de"`, `"sin el"`): **máx. `2` en total** (contarlos juntos).
- Palabras de virtud sobre uno mismo (*honest, calm, quiet, actually, simply, thoughtful, carefully*): **`0`** (demostrarlo con un hecho o admisión).
- *Sign-off* o juego de palabras en el footer: **`0`** (el footer lleva solo hechos).
- **Elenco por defecto prohibido (nombres sintéticos cliché):** Personas (*Priya, Okafor, Marcus, Elena/Elara, Maya, Nora, Mara & Theo*); Empresas (*Kestrel, Halcyon, Fieldnote, Lumen, Nimbus, Apex, Zenith, Vertex, Acme, Northwind*).

**Tabla Anti-Sobrecorrección:**
| Regla aplicada | Mal hábito que genera si se abusa | Contramedida |
|---|---|---|
| Sin guiones largos (`—`) | Comas empalmadas o solo puntos seguidos | Usar dos puntos, paréntesis o punto y coma naturales |
| Sin `"no X, sino Y"` | Multiplicar `"en lugar de"` / `"sin el"` | Contarlos juntos y afirmar el hecho positivo |
| Sin palabras hype | Vocabulario "tranquilo" (*honesto, calmo, simple*) | Reemplazar el adjetivo por un dato o mecanismo |
| Oraciones cortas y punzantes | Tamborileo de fragmentos sin ritmo | Permitir 1 oración larga explicativa por sección |

### 1.2 Higiene de Contactos, Legales, Créditos y Datos Asumidos
- **Direcciones:** Solo calle y distrito (o solo distrito si el brief no da calle). **Nunca** inventar número de puerta, código postal, coordenadas, teléfono, VAT/CUIT ni página de Imprint.
- **Emails y dominios de prueba:** Nunca imprimir una dirección `.example` en texto visible (solo en `mailto:` si falta endpoint, y listarlo en el reporte).
- **Créditos de fotografía:** Agrupar en **1 sola línea** en el footer (*"Fotografías vía Unsplash y Wikimedia Commons"*) que enlaza a la lista completa; prohibido crear un muro de 15–20 enlaces de crédito en el footer.
- **Hechos asumidos (`data-assumed`):** Si se asumen precios u horarios plausibles en un borrador de lugar físico, marcarlos con `data-assumed` para el reporte y **nunca** generar un indicador dinámico *"Abierto ahora"* a partir de horarios asumidos.

### 1.3 Anatomía de Errores (Heurística 9 de NN/g)
- **Ubicación y momento:** Inline junto al campo afectado, disparado *al perder foco (blur)* o al enviar (nunca prematuramente mientras el usuario escribe, salvo reglas de contraseña en vivo).
- **Preservación y tono:** Nunca borrar lo que el usuario ingresó. Tono no acusatorio (prohibido *inválido, ilegal, incorrecto*).
- **Redundancia accesible (`>= 3` señales):** Texto explícito + icono + estilo de alto contraste (nunca solo color rojo).
- **3 preguntas obligatorias:**
  1. **Qué falló** (lenguaje llano; códigos técnicos en detalle colapsable).
  2. **Por qué** (solo si se conoce con certeza).
  3. **Cómo recuperarse** (acción directa o corrección concreta).

---

## 2. Accesibilidad Estructural (WCAG 2.2 AA / AAA)

- **Áreas táctiles y de clic (*Hit Areas*)** *(ver [C-10](00-contradictions-resolution.md))*:
  - Piso legal WCAG 2.2 AA (`SC 2.5.8`): `24×24px`.
  - Objetivo táctil Web e iOS (`SC 2.5.5` AAA): **`44×44px/pt`**.
  - Objetivo Android Material: **`48×48dp`** con separación `>= 8dp` (`12–16px` en barras densas).
  - Escritorio denso (puntero fino): **`>= 40×40px`**.
  - Si el control visible es más pequeño (ej. checkbox `20×20`), extender el hit area con `::after` centrado (`width: 44px; height: 44px;`) verificando que **nunca solape** a un control vecino. Checkboxes y radios comparten hit area continuo con su `<label>`.
- **Semántica, teclado y foco:**
  - Elementos HTML nativos (`<button>`, `<a>`, `<input>`), nombres accesibles verificables, orden de tabulación DOM = orden visual.
  - Anillo de foco visible (`>= 3:1`), **nunca** `outline: none` sin reemplazo equivalente.
  - **`SC 2.4.11` Focus Not Obscured (AA)** (y AAA `2.4.12`): ningún header fijo, banner de cookies o barra inferior puede tapar el elemento enfocado (usar `scroll-padding-top/bottom`, diálogos modales o cierre con `Escape`).
  - **Modales:** Atrapan foco (*focus trap*), cierran con `Escape` y restauran el foco al disparador al cerrarse.
  - **Widgets compuestos (tabs, menús, toolbars):** Implementar *roving tabindex*.
  - **Live regions:** `aria-live="polite"` para actualizaciones asíncronas; `assertive` solo para errores/alertas críticas.
  - **Alternativa de arrastre (`SC 2.5.7`):** Todo drag-and-drop o gesto complejo debe tener alternativa de un solo clic y teclado.
- **Pruebas de elasticidad obligatorias:**
  - Zoom al **`200%`** (`SC 1.4.4`).
  - Reflow a **`400%` / `320px`** sin scroll bidireccional (`SC 1.4.10`).
  - Espaciado de texto simultáneo (`SC 1.4.12`): `line-height >= 1.5×`, espaciado entre párrafos `>= 2.0×`, `letter-spacing >= 0.12×`, `word-spacing >= 0.16×`.

### 2.1 Patrones A11y Listos para Usar (Migrados de `anti-slop-practices`)
- **Capa Base de `cursor: pointer` y estados deshabilitados (Web puntero fino, *ver [C-27](00-contradictions-resolution.md)*):** Encapsular en `@media (any-pointer: fine)` (cubre híbridos táctiles/iPadOS con trackpad sin afectar dispositivos puramente táctiles). Los controles alcanzables con `[aria-disabled="true"]` que abren tooltip/validación al clicar conservan `cursor: default` o `help`; solo `:disabled` y controles inertes usan `cursor: not-allowed` como señal visual no cromática. Excepción explícita a `cursor: default` en `<button>` solo en portales estrictos GOV.UK.
  ```css
  @media (any-pointer: fine) {
    a[href],
    button:not(:disabled):not([aria-disabled="true"]),
    [role="button"]:not([aria-disabled="true"]),
    [role="link"], [role="tab"], [role="menuitem"], [role="option"], [role="switch"],
    select:not(:disabled):not([aria-disabled="true"]),
    summary, label[for],
    label:has(> input[type="checkbox"]:not(:disabled), > input[type="radio"]:not(:disabled)),
    input[type="checkbox"]:not(:disabled):not([aria-disabled="true"]),
    input[type="radio"]:not(:disabled):not([aria-disabled="true"]),
    input[type="file"]:not(:disabled), input[type="submit"]:not(:disabled),
    input[type="button"]:not(:disabled), input[type="reset"]:not(:disabled),
    input[type="range"]:not(:disabled), input[type="color"]:not(:disabled) {
      cursor: pointer;
    }
    button:disabled, select:disabled, input:disabled,
    [data-inert-disabled="true"][aria-disabled="true"] {
      cursor: not-allowed;
    }
  }
  ```
- **Jerarquía de Modales (`<dialog>` nativo primero):** Usar `<dialog>` con `dialog.showModal()` para modales estándar (gestiona nativamente focus trap, `::backdrop`, `Escape` y *top-layer*). Reservar un helper `trapFocus(modal, onClose)` manual únicamente para contenedores no-`<dialog>` (drawers, menús móviles o popovers custom).
- **Skip Link:** `<a href="#main-content" class="skip-link">Saltar al contenido principal</a>` oculto con `top: -40px` y visible en `:focus { top: 0; }` apuntando a `<main id="main-content" tabindex="-1">`.
- **Errores de Formulario y Arrastre:** Vincular inputs con `aria-invalid="true"` + `aria-describedby="field-error"` y mensaje `<p id="field-error" role="alert">` dentro de contenedor `aria-live="polite"`. En listas arrastrables (`SC 2.5.7`), añadir botones alternativos `<button aria-label="Mover tarea arriba">↑</button>` / `↓`. En pestañas, aplicar `role="tablist"`, `role="tab"` (`aria-selected`, `aria-controls`, `tabindex="-1"` en inactivas) y `role="tabpanel"` (`aria-labelledby`, `hidden`).

---

## 3. Internacionalización (i18n), RTL y Resiliencia de Datos

- **Prueba del Alemán:** Presupuestar **`+30–40%` de expansión de texto**. Prohibir anchos fijos en botones, pestañas y cabeceras.
- **Cadenas traducibles completas:** Nunca concatenar fragmentos de oración en código; usar variables reordenables y reglas reales de pluralización (`Intl.PluralRules`).
- **Soporte RTL real:** Usar propiedades lógicas CSS (`margin-inline-start`, `padding-inline-end`, `inset-inline`), espejar iconos direccionales *(ver [`06-icons-imagery-and-dataviz.md`](06-icons-imagery-and-dataviz.md))* y verificar visualmente en renderizado.
- **Escrituras complejas y formatos regionales:**
  - Preservar el carácter **ZWNJ (`U+200C`)** en sanitización UTF-8 (esencial en árabe, persa y kurdo) y considerar equivalencia Yeh/Kaf en búsquedas.
  - Formatear números, monedas y fechas con `Intl.NumberFormat` / `Intl.DateTimeFormat` (soportando calendarios Jalali/Hijri cuando aplique).
  - Detectar idioma por preferencias del cliente (`Accept-Language` / `navigator.languages`), nunca por geolocalización IP.
  - Proteger marcas e identificadores técnicos con `translate="no"`.
