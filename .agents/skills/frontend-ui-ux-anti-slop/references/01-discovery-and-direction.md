# 01 — Descubrimiento, Modos de Superficie y Contrato de Dirección

Antes de dibujar una sola pantalla o escribir CSS, el diseño debe anclarse en el dominio real del producto. El *AI Slop* nace cuando se salta directamente a generar componentes desde promedios estadísticos.

---

## 1. Arquitectura de Autoridad en 3 Documentos

Para evitar que la verdad del producto se mezcle con recetas visuales o decisiones locales de una ruta:

1. **`PRODUCT.md` (Verdad del Producto):** Usuarios, tareas, propósito, posicionamiento, contexto operativo, restricciones, compromisos de marca, evidencia real disponible, principios, accesibilidad y plataforma (`web | ios | android | adaptive`). Nunca contiene recetas visuales.
2. **`DESIGN.md` + sidecar de tokens (Sistema Visual Duradero):** Tokens normativos (`colors`, `typography`, `rounded`, `spacing`, `components`) y 8 secciones canónicas en orden fijo: *Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components, Do's and Don'ts*. **Regla de oro:** la evidencia visual del código existente manda sobre la ausencia de un archivo `DESIGN.md` (un codebase coherente sin `DESIGN.md` no es *greenfield*).
3. **Brief de Superficie y Contrato de Dirección:** Estrategia específica de una ruta o flujo. **Nunca** se filtra en comentarios de código fuente, atributos DOM ni bundles de producción.

> **Refinar preserva; Rediseñar reemplaza.** Al refinar, se mantiene la identidad visual, el comportamiento y los hechos del producto. Al rediseñar, se conserva la verdad del producto y sus funciones, pero la apariencia anterior se trata estrictamente como anti-referencia (nunca hacer un "término medio").

---

## 2. Los 4 Modos de Superficie

El modo se asigna **por superficie/ruta**, nunca a todo el producto por igual. Esto resuelve la tensión entre diferenciación visual y la Ley de Jakob:

| Modo | Superficies Típicas | Principio Rector | Tipografía y Color | Movimiento | Fallo Típico |
|---|---|---|---|---|---|
| **1. Persuadir** | Landings, campañas, precios, lanzamientos | Alta diferenciación comprometida; el visitante decide o actúa | Escala expresiva (`1.250–1.333+`), contraste claro, paleta comprometida o completa | 1 momento focal autoral + microfeedback | Plantilla cliché o exceso ornamental sin pruebas |
| **2. Operar** | Dashboards, editores, ajustes, tablas, herramientas | Familiaridad ganada (la herramienta desaparece en la tarea). El mundo visual solo presta: tipografía, paleta, densidad y 1 gesto firma | 1 familia sans legible, escala fija en `rem` (`1.067–1.200`), paleta contenida con semántica rica de estados | Transiciones rápidas (`150–250ms`) solo para estado; cero coreografías de carga | Extrañeza sin propósito o decoración que estorba |
| **3. Leer** | Docs, artículos, guías, changelogs | Estructura predecible, orientación persistente y escaneabilidad; el mundo visual vive en el *marco*, la columna de lectura queda en calma | Medida `60–75ch`, interlineado `1.50–1.70`, contraste sostenido | Mínimo, solo para orientación | Líneas demasiado anchas, títulos sin anclaje, ruido tras el texto |
| **4. Experimentar** | Portafolios, galerías, exhibiciones | El artefacto lidera desde la primera vista; el cromo de la UI se retira al mínimo | Tipografía y color subordinados a la obra exhibida | Movimiento espacial coherente con el material | El marco de UI compite con la obra |

---

## 3. Descubrimiento Estructurado

### 3.1 Content-First (Prohibido Lorem Ipsum)
Auditar el copy real, las pruebas verificables y los rangos de datos **mínimo, típico y extremo** (nombres cortos vs. cadenas de `100+` caracteres; `0` vs. `10,000` filas) antes de diseñar contenedores.

### 3.2 Top Task Analysis (Gerry McGovern)
1. Inventario exhaustivo de tareas (soporte, analítica, búsquedas, competencia).
2. Deduplicar y clarificar etiquetas.
3. Priorización basada en demanda real de usuarios.
4. Concentrar la visibilidad primaria en las *top tasks* (validar con *card sorting* y *tree testing*). Nunca reflejar el organigrama interno en la arquitectura de información.

### 3.3 OOUX / ORCA (Sophia V. Prater)
Modelar la interfaz desde los objetos reales del dominio en 4 pilares (**O**bjetos, **R**elaciones, **C**alls-to-Action, **A**tributos) × 4 rondas (*Descubrimiento, Requisitos, Priorización, Representación*). Elimina:
- *Objetos enmascarados* (mismo objeto con apariencias distintas).
- *Objetos mutantes* (objetos distintos con la misma apariencia).
- *Objetos aislados* (sin navegación a sus relaciones).
- *Objetos rotos* (sin acciones coherentes).

### 3.4 Declaraciones *Even-Over*
Definir **3 a 5 compromisos explícitos** entre dos atributos positivos deseables ("**A** incluso sobre **B**"), por ejemplo:
- *Familiaridad operativa incluso sobre novedad visual.*
- *Densidad escaneable incluso sobre amplitud editorial.*
- *Eficiencia para usuarios recurrentes incluso sobre simplificación guiada.*

---

## 4. Entrevista Acotada y Protocolo Anti-Convergencia

- **Entrevista acotada:** `2–3` preguntas esenciales por ronda (`1` ronda por defecto, máximo `2`). Preguntar por audiencia, problema, evidencia real irreplicable, estados relevantes y qué haría que un resultado "prolijo" se sienta incorrecto. Nunca pedir parámetros técnicos de estilo ni ofrecer menús prefabricados de estéticas.
- **Anti-Convergencia:**
  1. Derivar **5 a 7 topologías/sistemas visuales materialmente distintos** desde el mundo cultural y material de la audiencia (cubriendo `>= 3` familias materiales y excluyendo el cliché de la categoría).
  2. Seleccionar **3 candidatos diversos** evaluados en 2 ejes: *identificación de la audiencia* y *claridad del producto*.
  3. Aplicar el **Mirror Test:** si un producto vecino de la misma vertical recibiría exactamente la misma combinación estructural, reemplazar explícitamente al menos 1 decisión fundamental.

---

## 5. Contrato de Dirección (~150 palabras, 6 bloques)

Todo trabajo nuevo o rediseño debe cerrar el descubrimiento con un Contrato de Dirección de 6 bloques:

1. **THESIS:** Idea central de diseño y patrón genérico rechazado explícitamente.
2. **OWN-WORLD:** Identidad propia (color, tipografía, lenguaje visual) reconocible incluso ocultando el logotipo.
3. **STORY / TASK:** Narrativa o tarea central que guía el flujo.
4. **FIRST VIEWPORT:** Composición exacta por encima del pliegue (*above-the-fold*) y ubicación inequívoca de la acción primaria.
5. **FORM:** Forma estructural elegida y referencia semilla.
6. **FINISH:** Condición de cierre (verificación renderizada en vivo + documentación del sistema generada *desde* la UI construida, nunca en abstracto antes).

---

## 6. Taxonomía de Tipo de Negocio (Gate `tech` vs. `other`)

En superficies **Persuadir**, el tipo de negocio define qué medios, polaridad y efectos son legítimos *(ver [C-18](00-contradictions-resolution.md) y [`styles/05-page-architectures-and-section-recipes.md`](styles/05-page-architectures-and-section-recipes.md))*:

| Tipo de Negocio | Clasificación | Medio Líder | Efectos / Shaders / Loops |
|---|---|---|---|
| **Software** (App, SaaS, AI, DevTool, Fintech) | `tech` | UI real en HTML vivo (`app-frame` + fragmentos) + iconos reales | Permitidos con presupuesto estricto (máx. 1 efecto + 1–2 momentos) |
| **Gaming** (Juego o estudio lanzando un juego) | `tech` | Nombre + arte clave / capturas in-engine / tráiler (sin widgets SaaS) | Permitidos (nunca reemplazando el arte clave) |
| **Hardware / Tech Device** (Dron, robot, teclado) | `tech` | Fotografías reales / CAD (render 3D solo si el brief lo pide) | Permitidos (nunca reemplazando el producto) |
| **Producto físico** (Silla, bici, café online) | `other` | Fotografías reales del producto en uso y detalles | Prohibidos por defecto (fondos planos, 1–2 momentos foto/tipo) |
| **Servicio** (Clínica, estudio, firma, agencia) | `other` | Fotografías del trabajo, equipo y espacios + iconos reales | Prohibidos por defecto (fondos planos, 1–2 momentos foto/tipo) |
| **Lugar físico (`place`)** (Café, panadería, hotel, tienda, gym) | `other` | Fotografías reales del lugar (`8–20` fotos; *la puerta decide*: si abre al público o enseña, es `place`) | Prohibidos (fondos planos, fotos cuadradas, 1–2 momentos foto/tipo) |

---

## 7. Hoja de Hechos (*Fact Sheet*), Tarjeta de Voz y Disciplina Anti-Repetición

Antes de redactar copy o diseñar componentes:
1. **Hoja de Hechos del Brief (11 campos):** Extraer verbatim del brief: *Qué es (sin adjetivos)*, *Para quién (y para quién NO)*, *Qué usan hoy en su lugar*, *Diferencia verificable*, *Palabras literales de clientes*, *Números con fuente*, *Personas reales*, *Detalles peculiares verdaderos*, *Un límite real (admisión)*, *Un enemigo (hábito o categoría, nunca el lector)* y *Oferta/acción principal*. Si un campo está vacío, **no se inventa**: la sección se encoge o se omite y el reporte lista lo que el cliente debe proveer.
2. **Tarjeta de Voz (*Voice Card*):** Registrar en el plan (nunca en la página) el registro elegido *(ver [`07-microcopy-i18n-and-a11y.md`](07-microcopy-i18n-and-a11y.md))*, persona gramatical, ritmo de oración, presupuesto de humor, palabras de la casa y prohibiciones.
3. **Disciplina de Variación (Anti-Plantilla entre Proyectos):** Variar deliberadamente la combinación estructural entre proyectos (tipo de navegación, pie de página, cierre, ritmo de bandas, estilo de botones y marca) en lugar de repetir siempre la misma plantilla favorita.

---

## 8. Estándar de Artesanía (C-1 a C-5), Fórmula de 5 Líneas y Kit de Vitalidad

*(Migrado de `anti-slop-practices` / `unslop` CC BY 4.0 — Damir Sokolovsky)*

### 8.1 El Estándar de Artesanía Técnica (C-1 a C-5) y Regla Clave (R-31)
"No ser slop" es el suelo, no la meta. Toda interfaz se aprueba solo si cumple:
- **C-1 — Intencionalidad:** Cada decisión visual y de texto tiene una razón articulable en una línea (**Regla Clave R-31**: *¿Por qué este color, ritmo, tipografía y jerarquía?* Si la respuesta es "es el valor por defecto", reelaborar o descartar).
- **C-2 — Completitud Funcional:** Cada control interactivo funciona o no debe existir.
- **C-3 — Composición Guiada por el Contenido:** Cada sección existe porque el contenido del dominio lo requiere.
- **C-4 — Resiliencia:** Sólida en todos los estados, temas, resoluciones y navegación por teclado.
- **C-5 — Evidencia Sobre Afirmaciones:** Solo hechos reales y comprobables.

**Protocolo de Conflicto con Guía de Marca (R-37):** Si la guía de marca del cliente solicita explícitamente un patrón considerado slop, nunca lo apliques ni lo descartes en silencio: cita la regla, señala el elemento y pregunta al usuario.

### 8.2 Fórmula de Dirección en 5 Líneas (Complemento Rápido del Contrato)
Antes de editar o generar UI, redactar 5 líneas concretas derivadas del dominio:
1. **Product:** Qué hace y para quién en una oración sobria.
2. **Character:** 2–3 palabras concretas (**prohibido:** `clean`, `modern`, `sleek`, `minimal`, `premium`).
3. **World:** Entorno físico o material al que pertenece el producto (papel/tinta, instrumentos/noche, mapas/luz de ventana, recibos/tarjetas) — determina el tinte neutro, acento e imaginería.
4. **Moments:** 1–2 lugares específicos donde la pantalla concentra color rico, materialidad y detalle.
5. **Signature:** Exactamente **1** micro-detalle característico aplicado con consistencia (keycaps, punto de estado en vivo, subrayado orgánico, línea de ruta), nunca cinco.

### 8.3 Kit de Vitalidad (Liveliness Toolkit) y Lectura de Diseño
Declarar al inicio de la tarea los 3 selectores (`1` Calmado, `2` Equilibrado, `3` Audaz) — si no hay dirección previa ni posibilidad de consultar, etiquetar como *"borrador sin dirección"* en **`ENERGY 1 / RHYTHM 1 / MOTION 1`**:

| Selector | Nivel 1 (Calmado) | Nivel 2 (Equilibrado) | Nivel 3 (Audaz) |
|---|---|---|---|
| **ENERGY** | Minimalista, funcional, sobrio | Estructurado, moderno, nítido | Dinámico, expresivo, alto impacto |
| **RHYTHM** | Cuadrícula uniforme y predecible | Consistente con pausas deliberadas | Composiciones asimétricas y mixtas |
| **MOTION** | Hover y foco únicamente | Aparición con scroll y transiciones suaves | Transiciones coreografiadas y física interactiva |

> **Lectura de diseño:** `<tipo de página> para <audiencia>, en estilo <lenguaje visual>, selectores ENERGY <1-3> / RHYTHM <1-3> / MOTION <1-3>.`

---

## 9. Memoria de Proyecto (`.anti-slop/chart.md`)

Si existe `.anti-slop/chart.md` (<1 página), leerlo antes de auditar o editar. Almacena:
- **Stack y Plataformas**, **Top 1–3 Tareas**, **Contexto de uso** y **Reglas de marca**.
- **Excepciones aceptadas (`Accepted`):** regla, motivo, autor y fecha (no volver a reportar excepciones registradas).
- **Zonas intocables (`Off limits`):** áreas que no deben modificarse sin autorización explícita.
