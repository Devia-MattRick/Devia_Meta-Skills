# Anti-Slop: Especificación de Diseño UI, Visual y de Componentes

> Especificación autoritativa para ingeniería de UI y diseño visual. Parte del Sistema Definitivo Anti-Slop.
> Reemplaza todas las guías parciales previas. Somete cada decisión visual a la **Prueba del Propósito**, a la **Barra de Vitalidad** y al estándar de **Quiet Chrome**.
> Integra los principios y herramientas de artesano de [10-visual-craft-unslopping.md](10-visual-craft-unslopping.md).

---

## 1. Filosofía Fundamental: Propósito Sobre Valores Predeterminados

`anti-slop` es un **filtro, no una guía de estilo**. Evita que los agentes de código de IA y los desarrolladores produzcan interfaces genéricas reconocibles como "slop de IA", sin caer en el extremo opuesto: un vacío estéril y desprovisto de vida.

- **Sin dogmas estéticos:** No se imponen colores, tipografías, maquetaciones o estilos rígidos.
- **Las técnicas son herramientas, no defectos:** Los degradados, el glassmorphism, las insignias, las cuadrículas bento y las sombras están permitidos cuando cumplen un propósito articulable. Lo que se rechaza categóricamente es la **técnica sin propósito**.
- **Quiet Chrome y Concentración de Riqueza:** El slop dispersa saturación y efectos sobre el cromo (fondos, bordes, barras y botones). La artesanía mantiene el cromo en silencio (*Quiet Chrome*) y concentra la riqueza visual en uno o dos momentos de contenido (*Moments*). Consulta la especificación detallada en [10-visual-craft-unslopping.md](10-visual-craft-unslopping.md).
- **El Pipeline de 9 Pasos Secuenciales:** Para refactorizar o construir pantallas sin retrabajos, ejecuta en orden: `Spacing` ➔ `Color` ➔ `Icons` ➔ `Copy` ➔ `Type` ➔ `Layout` ➔ `Details` ➔ `Visuals` ➔ `Motion`.
- **La Pregunta de Oro (R-20):**
  > *"Si se intercambiaran el logotipo y el nombre del producto, ¿seguiría este diseño sintiéndose único y con carácter propio?"*
  Si la respuesta es no, el diseño es genérico: vuelve a empezar.

---

## 2. El Estándar de Artesanía Técnica (C-1 a C-5)

"No ser slop" es el mínimo aceptable, no el objetivo final. Un diseño se aprueba únicamente cuando cumple con cinco criterios objetivos de ingeniería:

- **C-1 — Intencionalidad:** Cada decisión visual y de texto tiene una razón que puedes articular. Si la única justificación es "es el valor por defecto de la IA", se considera un defecto y debe ser revisado.
- **C-2 — Completitud Funcional:** Cada elemento interactivo funciona o no debe existir. Un botón inoperativo es un defecto técnico, no un adorno.
- **C-3 — Composición Guiada por el Contenido:** Cada sección existe porque el contenido del producto lo requiere, no para llenar una plantilla predecible de landing page.
- **C-4 — Resiliencia:** La interfaz se mantiene sólida en todos los estados (vacío, carga, error), en todos los temas desplegados, en todas las resoluciones y bajo navegación exclusiva por teclado.
- **C-5 — Evidencia Sobre Afirmaciones:** Todo lo presentado como hecho (testimonios, estadísticas, certificaciones de seguridad) es real y comprobable, o no se muestra.

---

## 3. Las 40 Reglas Obligatorias (R-01 a R-40)

Todas las 40 reglas están organizadas en tres niveles explícitos:

### Grupo 1: Hard Gate (Absoluto, Sin Excepciones)
Incumplir cualquier regla de este grupo genera un FALLO inmediato sin importar la justificación.

- **R-02 — Higiene de Textos (Prohibición del Guion Largo):**
  - **PROHIBIDO:** El carácter de guion largo (`—`) en cualquier texto redactado por el agente.
  - **REMEDIO:** Utiliza coma (`,`), punto (`.`), dos puntos (`:`) o paréntesis `()` en su lugar.
  - **Alcance y Protocolo de Conflicto:** La prohibición rige sobre los textos que escribe el agente. Si una muestra auténtica de voz humana o el brief del cliente incluye guiones largos, activa el protocolo de conflicto R-37: identifica el carácter, cita la regla R-02 y pregunta al usuario si desea conservar su estilo exacto o aplicar la regla. Nunca modifiques la voz humana en silencio.
  - **Excepción:** La documentación estructural (`R-XX — Título`), tablas markdown y definiciones explicativas de las reglas están exentas.
- **R-03 — Responsividad Móvil:**
  - **OBLIGATORIO:** El diseño móvil debe ser de primera clase, no una pantalla de escritorio comprimida.
  - Cero desbordamiento horizontal bajo cualquier circunstancia (prohibido ocultar fallos con `overflow-x: hidden`).
  - El texto nunca debe colisionar ni desbordar sus contenedores.
  - Área táctil mínima de 44×44px en todos los controles interactivos móviles, con separación suficiente entre controles contiguos.
- **R-17 — Datos y Cifras Verificables:**
  - **PROHIBIDO:** Cifras inventadas, recuentos falsos de usuarios ("Más de 10k usuarios felices"), disponibilidad inventada ("99.999%") o métricas no comprobables.
  - Si no se cuenta con datos reales, no muestres cifras. Un espacio vacío es preferible a una mentira.
- **R-18 — Testimonios Auténticos:**
  - **PROHIBIDO:** Avatares generados por IA, nombres aleatorios, cargos ficticios o reseñas simuladas.
  - Si no existen testimonios reales, elimina por completo la sección de testimonios.
- **R-23 — Clarificación y Marcadores Honestos:**
  - **OBLIGATORIO:** Antes de generar recursos sin instrucciones explícitas, solicita aclaración o usa marcadores transparentes.
  - Los marcadores nunca deben simular ser finales: usa `[LOGO]`, avatares con iniciales y `[REAL DATA]`.
- **R-24 — Integridad de Navegación:**
  - **PROHIBIDO:** Enlaces en la barra de navegación que apunten a páginas inexistentes, secciones fantasma o anclas muertas.
  - Cada enlace debe tener un destino funcional y accesible.
- **R-25 — Cumplimiento de Contraste de Color:**
  - **OBLIGATORIO:** Cumplir estándares WCAG AA: 4.5:1 para texto normal, 3:1 para texto grande (18px+ o 14pt negrita).
  - Verificar el contraste sobre *toda* el área de fondo (incluso detrás de gradientes o fotografías).
  - **PROHIBIDO:** Texto gris claro sobre fondos grises; combinaciones oscuras no calculadas sobre fondo negro.
- **R-26 — Comportamiento de Elementos Interactivos:**
  - Cada botón, menú desplegable y enlace debe tener una acción real (abrir modal, scroll suave a sección, cambio de estado, envío de formulario).
  - **PROHIBIDO:** Controles muertos que no hacen nada. Si un elemento no puede implementarse aún, elimínalo o márcalo claramente con `// TODO` en código y una etiqueta visible tipo "Próximamente".
- **R-27 — Tres Estados de UI Obligatorios:**
  - **OBLIGATORIO:** Toda vista que consuma datos debe implementar:
    1. **Estado Vacío (Empty state):** Explica por qué no hay datos y ofrece la acción concreta para generarlos.
    2. **Estado de Carga (Loading state):** Esqueleto accesible o indicador que describe qué se está cargando.
    3. **Estado de Error (Error state):** Explica el motivo del fallo y provee un camino de recuperación (reintentar, soporte).
- **R-28 — Preguntas Frecuentes (FAQ) Específicas del Producto:**
  - **PROHIBIDO:** Preguntas genéricas ("¿Están seguros mis datos?", "¿Puedo cancelar en cualquier momento?") no relacionadas con las consultas reales del producto.
- **R-32 — Accesibilidad Total por Teclado:**
  - Todos los elementos interactivos deben alcanzarse con `Tab`/`Shift+Tab`, activarse con `Enter`/`Espacio` y los modales deben cerrarse con `Escape`.
  - Los elementos enfocados deben mostrar un indicador de foco visible y de alto contraste.
  - **PROHIBIDO:** `outline: none` u `outline: 0` sin un reemplazo visual inmediato y accesible.
- **R-33 — Prohibición de Scripts de Parcheo de Cadenas:**
  - **PROHIBIDO:** Aplicar estilos o características mediante scripts externos que reemplacen texto en CSS o código fuente (`str.replace`). Todo debe escribirse directamente en el código fuente.
- **R-34 — Completitud de Temas:**
  - Si se implementa alternancia de tema (claro/oscuro), **ambos modos deben ser 100% funcionales, contrastados y pulidos visualmente**.
- **R-35 — Verificación Antes de Entregar:**
  - Compila y ejecuta la aplicación, revisa la consola para verificar cero errores y realiza una auditoría de clics control por control.
  - Reporta el log de auditoría de clics como evidencia en las notas de entrega.
- **R-36 — Cero Afirmaciones Falsas:**
  - **PROHIBIDO:** Inventar insignias de cumplimiento normativo ("SOC 2 Tipo II", "ISO 27001", "Preparado para HIPAA") o métricas de velocidad ("300% más rápido") sin evidencia documental.
- **R-37 — Dirección de Diseño y Protocolo de Conflicto:**
  - El trabajo de UI requiere dirección de estilo articulada mediante la **Fórmula de Dirección en 5 Líneas**:
    1. *Product* (qué hace y para quién en 1 oración sobria).
    2. *Character* (2-3 palabras concretas; prohíbe *clean, modern, sleek, minimal, premium*).
    3. *World* (entorno físico: papel/tinta, instrumentos/noche, mapas, etc.).
    4. *Moments* (1-2 puntos focales con riqueza visual real).
    5. *Signature* (1 micro-detalle de identidad único).
  - Si no existe dirección previa y no es posible consultar, la entrega DEBE etiquetarse como *"borrador sin dirección"* y ceñirse a los selectores **ENERGY 1 / RHYTHM 1 / MOTION 1**.
  - Si la guía de marca del cliente solicita un patrón considerado slop, no lo apliques ni lo descartes en silencio: cita la regla, señala el elemento y pregunta.
- **R-38 — Contenido Real o Marcador Transparente:**
  - Todos los textos y componentes deben basarse en información real o ser marcadores honestos (`[REAL DATA]`, `Próximamente`).
- **R-39 — Semántica Accesible y Affordances:**
  - Define `cursor: pointer` una sola vez en la capa CSS base para controles interactivos (`button`, `a[href]`, `summary`, `select`, `input[type="checkbox"]`).
  - Las acciones deben ser `<button>`, la navegación debe ser `<a href="...">`. Prohibido el uso de `<div onClick>`.
  - Los botones que solo contienen iconos deben tener `aria-label` y `aria-hidden="true"` en el SVG.
  - Respeta la directiva `prefers-reduced-motion: reduce`.
- **R-40 — Mecanismos de Rendimiento:**
  - Declarar `width` y `height` explícitos (o `aspect-ratio`) en todos los elementos multimedia para prevenir cambios acumulados de diseño (CLS).
  - Imagen principal en el HTML inicial con `fetchpriority="high"`, nunca con carga perezosa (`loading="lazy"`).
  - Cero scripts externos bloqueantes en `<head>`. Jamás reportes puntuaciones de rendimiento no medidas en producción.

---

### Grupo 2: Purpose-Gate (Técnica Permitida, Justificación Escrita Obligatoria)
La técnica está permitida, pero FALLA si se aplica por inercia o sin una justificación de una sola línea en las notas de entrega.

- **R-01 — Degradados y Colores (Quiet Chrome):**
  - Los degradados azul-púrpura o azul-cian, orbes de neón y fondos con resplandor están prohibidos por defecto.
  - Aplica el estándar de **Quiet Chrome**: cromo neutro (rampas *Graphite*, *Warm* o *Ink* en [10-visual-craft-unslopping.md](10-visual-craft-unslopping.md)), bordes capilares al 6–10% de opacidad y acentos reservados para la acción principal o el dato clave.
  - El color rico se reserva exclusivamente para los *Moments* del contenido (gráficos o renders del producto).
- **R-04 — Iconos:** Iconos genéricos de destellos, estrellas, rayos, robots o sets uniformes de Lucide están prohibidos por defecto; permitidos cuando representan de forma específica el concepto del dominio. Se prohíben emojis en navegación y etiquetas de conteo.
- **R-06 — Tipografía:** Encabezados en monospace y mayúsculas con espaciado exagerado están prohibidos por defecto; permitidos cuando el carácter de marca lo exige. Escala de 2 pesos principales (400 y 500) con `tabular-nums` en cifras.
- **R-07 — Fondos:** Cuadrículas, planos técnicos o tramas de puntos están prohibidos por inercia; permitidos cuando refuerzan el motivo de identidad del producto.
- **R-08 — Flechas en Botones:** Colocar flechas (`→` o `↗`) en cada botón como decoración está prohibido; permitido solo en acciones que indiquen avance real de flujo.
- **R-09 — Insignias y Píldoras:** Insignias de IA ("Impulsado por IA", "Beta", "Nuevo" con borde delgado + brillo + punto) están prohibidas; permitidas cuando comunican estado real del sistema.
- **R-10 — Glassmorphism:** Limitado a un **máximo de 1 a 2 elementos** (límite de dosis). Prohibido en barra de navegación, tarjetas, modales y barra lateral al mismo tiempo.
- **R-12 — Elevación y Sombras:** Las sombras deben reflejar jerarquía de elevación, no hacer flotar la página entera en una nube blanda.
- **R-13 — Acentos de Brillo (Glow):** Limitado a un máximo de 1 a 2 elementos focales. Prohibido en todos los bordes, botones y tarjetas a la vez.
- **R-14 — Tarjetas de Características y Métricas (Stat Cards & Charts):**
  - Cuadrículas idénticas copiadas y pegadas están prohibidas; el tamaño y diseño de las tarjetas debe reflejar la jerarquía del contenido.
  - **Stat Cards sin ruido:** Cifra principal grande, etiqueta y delta comparativo (`+12% vs mes anterior`). Prohibido colocar micro-sparklines o barras decorativas en cada tarjeta.
  - **Jerarquía de Gráficos:** Un solo gráfico dominante en la pantalla ($\ge 2/3$ de ancho, 280–360px de alto). Si hay datos secundarios, deben presentarse en tablas o listas ranqueadas, nunca compitiendo con un segundo gráfico idéntico. Un solo color de acento para la serie principal; las demás en tonos neutros.
- **R-19 — Movimiento y Animaciones:** Apilar animaciones predeterminadas (Fade Up + Scale + Bounce) está prohibido; el movimiento debe facilitar la comprensión de UX y coincidir con el selector de MOTION. Curva unificada: `cubic-bezier(0.22, 1, 0.36, 1)`.
- **R-22 — Ilustraciones y Visuales de Producto:**
  - Ilustraciones genéricas tipo Undraw, Storyset, orbes 3D o personajes amorfos están prohibidas.
  - Usa capturas de pantalla reales o una vista previa funcional construida en código.
  - Si se genera una escena mediante IA, sigue la **Receta de Prompts de 7 Partes** de [10-visual-craft-unslopping.md](10-visual-craft-unslopping.md), difumina los bordes con máscaras radiales CSS y aplica tratamientos de código (glifos ASCII, semitonos) cuando corresponda al dominio.

---

### Grupo 3: Quality Locks (Consistencia y Originalidad)

- **R-05 — Estructura Guiada por el Contenido:**
  - Prohibiciones por defecto: "Cómo funciona" en 3 pasos fijos, cuadrículas bento por defecto, terminal falsa como hero, tablas de precios fijas en 3 columnas y pies de página genéricos de 4 columnas.
  - La estructura de la página debe derivarse del viaje del usuario y la narrativa del producto.
- **R-11 — Disciplina en Radios de Borde (Ley del Radio Anidado):**
  - Define una escala coherente de radios en los tokens de diseño (controles 8–10px, tarjetas 12–16px, paneles 14–20px). Prohibido hacer todo con forma de píldora (`rounded-full` en botones, entradas, tarjetas e insignias).
  - **Fórmula Matemática Obligatoria de Radio Anidado:**
    $$\text{radius}_{\text{inner}} = \text{radius}_{\text{outer}} - \text{padding} \quad (\text{con un piso mínimo de } 4\text{px})$$
    *Ejemplo:* Una tarjeta con `rounded-2xl` (16px) y `p-2` (8px) debe contener elementos internos con radio de exactamente 8px (`rounded-lg`), nunca píldoras ni esquinas en punta.
- **R-15 — CTAs Específicos de la Acción:**
  - Prohibido: "Empezar", "Saber más", "Probar ahora", "Descubrir".
  - Requerido: Verbos contextuales ("Comenzar prueba gratis de 14 días", "Descargar CLI de migración", "Explorar documentación de API").
- **R-16 — Erradicación de Palabras de Moda:**
  - Prohibido: "Impulsado por IA", "Próxima generación", "Revolucionario", "Sin fisuras", "De vanguardia", "Sin esfuerzo".
  - Requerido: Descripciones funcionales concretas ("Ejecuta inferencia local a 60 fps", "Sincroniza archivos mediante WebRTC").
- **R-20 — Verificación de Identidad Visual:**
  - El diseño debe mantener un carácter distintivo aun si se retira el logotipo.
- **R-21 — Justificación del Tema:**
  - Selecciona modo claro u oscuro con base en la ergonomía del usuario y la marca. Si es neutro, implementa un alternador funcional.
- **R-29 — Disciplina en la Paleta de Color:**
  - Máximo de 2 a 3 colores principales + 1 color de acento, construidos sobre una rampa neutra (*Graphite*, *Warm*, *Ink*).
- **R-30 — Prohibición de Clonar Productos:**
  - Prohibido: Imitar la estética de Linear, Vercel, Stripe o Notion sin solicitud explícita del usuario.
- **R-31 — Regla Clave (Cada Decisión Debe Tener una Razón Escrita):**
  - Antes de concluir una interfaz, escribe una justificación de una sola línea para cada decisión clave:
    - *¿Por qué este color?*
    - *¿Por qué esta disposición y ritmo de secciones?*
    - *¿Por qué esta tipografía?*
    - *¿Por qué esta jerarquía de tarjetas?*
  - Si una decisión no puede defenderse en una línea concisa, es un valor predeterminado: descártala o rediséñala.

---

## 3.5 El "Nuevo Default" (Slop Minimalista Silencioso) y Reglas Granulares de Fricción

El slop moderno ya no siempre usa gradientes púrpura ni brillos de neón; muchas IAs lo reemplazan por un aspecto limpio y calmado que sigue siendo una plantilla genérica intercambiable:

- **El "Nuevo Default" (Checklist de detección):**
  - Todo sobre blanco o gris claro, cada grupo encerrado en una tarjeta redondeada con borde gris de 1px, sombra suave y un solo radio en todas partes.
  - **Iconos en cuadrado tintado (`icon-tile`):** Un icono metido en un cuadrado redondeado de color suave al inicio de cada fila o tarjeta de característica.
  - **Puntos de estado decorativos (`status-dot`):** Pequeños puntos de color junto a etiquetas que no comunican un estado accionable con respaldo textual o de forma.
  - **Etiquetas en mayúsculas con tracking (`tracked-caps-label`):** Encabezados de sección tipo `OVERVIEW`, `QUICK ACTIONS`, `RECENT ACTIVITY` en gris pequeño con letter-spacing.
  - Subtítulos grises bajo cada título que repiten el título con otras palabras, y filas de 3 stat tiles en la parte superior de cada pantalla principal.
  - *Prueba de identidad:* Cubre el logotipo y el nombre. ¿Podría esta pantalla pertenecer igual a una app bancaria, de fitness y de tareas? Si sí, es el nuevo default.

- **Reglas Granulares de Fricción, Verdad y Web Floor:**
  - **Verdad en estados de red:** Prohibido disfrazar una carga fallida como estado vacío (*"Sin registros aún"* cuando el fetch falló) o calcular totales globales desde una sola página de resultados paginados.
  - **Errores accionables (`oops-error`):** Prohibido `"Oops! Something went wrong"`. Todo error debe explicar qué falló en el lenguaje del producto y ofrecer el siguiente paso (reintentar, revisar conexión, contactar soporte).
  - **Zoom habilitado (`zoom-disabled`):** Prohibido `maximum-scale=1` o `user-scalable=no` en el viewport; los inputs deben tener `font-size >= 16px` en móvil para evitar zoom automático en iOS sin bloquear el pellizco del usuario.
  - **Etiquetas reales en formularios (`placeholder-label`):** Prohibido usar `placeholder` como única etiqueta de un `<input>`. Todo campo requiere `<label>`, `label[for]` o `aria-label`.
  - **URLs con estado real:** El botón atrás del navegador debe volver a la vista previa; filtros, pestañas, búsquedas y paginación compartibles deben vivir en la URL y funcionar al abrir en nueva pestaña.
  - **Movimiento sin hábito (`transition-all`, `hover-scale`, `decorative-pulse`):** Prohibido `transition-all` (nombrar propiedades explícitas), tarjetas que crecen al hacer hover (`hover:scale-*`) y puntos/badges con animación infinita (`animate-pulse` / `animate-ping`).

---

## 3.6 Triaje de Intervención y Severidad `Ask first`

Antes de refactorizar una pantalla existente, clasifica el caso con honestidad:
- **Heavy:** Señales generadas en color, tipografía, iconos, copy y layout, o bloqueo grave de flujo/verdad. Aplica el Pipeline completo de 9 Pasos tras aprobar la Dirección en 5 Líneas.
- **Light:** Pantalla mayormente diseñada con pocos hallazgos aislados. Corrige únicamente los hallazgos manteniendo paleta, tipografía y layout actuales.
- **Healthy:** Pantalla sana. Decláralo explícitamente, ofrece 2–3 ajustes menores opcionales con valores exactos y **no la modifiques** sin autorización (nunca cambies una pantalla sana solo para que se vea distinta).

**Regla de Severidad `Ask first`:**
Nunca muevas, elimines ni redefinas un control de uso frecuente, gesto familiar, URL existente, estructura de navegación o identidad visual sin preguntar primero al usuario y listar el impacto bajo la sección `Ask first`.

---

## 4. El Kit de Vitalidad: Artesanía Positiva

Eliminar el contenido genérico deja un vacío. La vitalidad debe **añadirse** de manera deliberada a través de parámetros explícitos:

### Los Tres Selectores (Dials)
Cada interfaz debe declarar sus 3 selectores al inicio:

| Selector | Nivel 1 (Calmado) | Nivel 2 (Equilibrado) | Nivel 3 (Audaz) | Propósito |
| :--- | :--- | :--- | :--- | :--- |
| **ENERGY** | Minimalista, funcional, sobrio | Estructurado, moderno, nítido | Dinámico, expresivo, de alto impacto | ¿Con qué intensidad se presenta visualmente la interfaz? |
| **RHYTHM** | Cuadrícula uniforme y predecible | Consistente con pausas deliberadas | Composiciones asimétricas y mixtas | ¿Cuánto varía la composición entre secciones consecutivas? |
| **MOTION** | Estados de hover y foco únicamente | Aparición con scroll, transiciones suaves | Transiciones coreografiadas, física interactiva | ¿Cuánto movimiento existe y cuál es su función de UX? |

### La Lectura de Diseño (Design Read)
Antes de generar código de UI, declara la lectura combinando los selectores con la Dirección de Producto:
> `Lectura de diseño: <tipo de página> para <audiencia>, en estilo <lenguaje visual>, selectores ENERGY <1-3> / RHYTHM <1-3> / MOTION <1-3>.`  
> `Dirección de producto: [World: <entorno>] / [Moments: <puntos focales>] / [Signature: <micro-detalle>].`

### Palancas Visuales de Artesanía
- **Un Punto Focal por Pantalla:** Solo una prioridad visual dominante en cada vista; los demás elementos ceden protagonismo.
- **Espacio en Blanco Estructural:** El espaciado se utiliza como elemento arquitectónico de ritmo basado en la cuadrícula de 4px, no como margen sobrante.
- **Un Acento Deliberado:** Un solo gesto de acento intencional en momentos clave de decisión o selección.
- **Motivo de Identidad y Firma (*Signature*):** Una firma tipográfica, geométrica o de estado recurrente que da autenticidad técnica.

---

## 5. Puerta de Entrega: Protocolo de Verificación en 4 Bloques

Antes de entregar cualquier trabajo de UI, el agente debe compilar y adjuntar el Reporte de Puerta de Entrega con evidencia comprobable:

```markdown
### Reporte de Puerta de Entrega Anti-Slop

#### Bloque 1: Hard Gate (Verificación Absoluta)
- R-02 (Prohibición de Guion Largo): PASS - Eliminados todos los guiones largos; puntuación natural verificada.
- R-03 (Responsividad Móvil): PASS - Probado en 360px, 768px y 1200px; 0 desbordamientos, botones táctiles de 44px verificados.
- R-17 (Datos/Números): PASS - Cifras reales citadas de fuentes legítimas o señaladas como [REAL DATA].
- R-18 (Testimonios): PASS - Sin avatares ficticios; citas auténticas únicamente.
- R-23 (Marcadores de Posición): PASS - Marcadores señalados explícitamente como [REAL DATA] / [LOGO].
- R-24 (Integridad de Navegación): PASS - Todos los enlaces resuelven a nodos DOM existentes.
- R-25 (Contraste WCAG AA): PASS - Comprobado con contrast-check.py (normal >= 4.5:1, grande >= 3.0:1).
- R-26 (Elementos Interactivos): PASS - Cada control ejecuta lógica operativa; cero botones muertos.
- R-27 (Estados de UI): PASS - Estados Vacío, Carga y Error completamente diseñados e implementados.
- R-28 (Preguntas Frecuentes): PASS - Preguntas específicas que responden a inquietudes reales del producto.
- R-32 (Accesibilidad por Teclado): PASS - Navegación lógica con Tab, anillo de foco visible, Escape cierra modales.
- R-33 (Sin Parcheo de Cadenas): PASS - Todos los estilos creados de forma nativa en código fuente.
- R-34 (Completitud de Temas): PASS - Modos claro y oscuro auditados con cero regresiones de contraste sobre rampa neutra.
- R-35 (Evidencia en Tiempo de Ejecución): PASS - Compilación limpia; consola sin errores; clics verificados:
  * Botón de Registro -> abre modal de autenticación
  * Menú móvil -> abre panel con trampa de foco activa
  * Enviar formulario -> muestra errores de validación en campos vacíos
- R-36 (Veracidad de Afirmaciones): PASS - Sin certificaciones falsas ni métricas no comprobadas.
- R-37 (Dirección Resuelta): PASS - 5 Líneas articuladas (Product, Character, World, Moments, Signature); selectores ENERGY X / RHYTHM Y / MOTION Z.
- R-38 (Contenido Real): PASS - Todo el texto representa datos reales del dominio o marcadores transparentes.
- R-39 (Affordances): PASS - Cursor tipo puntero en capa base, etiquetas ARIA en iconos, soporte a prefers-reduced-motion.
- R-40 (Rendimiento): PASS - Dimensiones intrínsecas en medios, hero con fetchpriority="high", cero scripts bloqueantes.

#### Bloque 2: Purpose-Gate (Auditoría de Justificaciones)
- R-01 (Paleta & Quiet Chrome): PASS - Cromo neutro en rampa Graphite/Warm/Ink; saturación concentrada exclusivamente en los Moments.
- R-04 (Iconos): PASS - Iconos contextuales alineados de trazo 1.5px; cero emojis en navegación o etiquetas.
- R-06 (Tipografía): PASS - Dos pesos principales (400/500); cifras con tabular-nums; sentence case estricto.
- R-10 (Glassmorphism): PASS - Aplicado únicamente a la barra superior fija (1 elemento, dentro del límite de dosis).
- R-13 (Glow / Brillo): PASS - Brillo de acento aplicado exclusivamente al indicador de estado activo.
- R-14 (Jerarquía de Tarjetas & Gráficos): PASS - Stat cards solo con cifras y deltas comparativos; exactamente 1 gráfico dominante.
- R-19 (Movimiento): PASS - Transiciones con curva cúbica única respetando prefers-reduced-motion.

#### Bloque 3: Auditoría de Vitalidad y Artesanía
- Fórmula de Dirección en 5 Líneas Cumplida: SÍ
- Selectores Declarados y Honrados: SÍ (ENERGY X / RHYTHM Y / MOTION Z)
- Punto Focal Único por Pantalla (Moments): SÍ
- Espacio en Blanco Estructural Aplicado (Grilla 4px): SÍ
- Un Solo Acento Deliberado en Cromo: SÍ
- Motivo de Identidad y Firma (Signature) Presente: SÍ

#### Bloque 4: Cierres de Calidad y Geometría
- Principios C-1 a C-5 Satisfechos: SÍ
- Ley del Radio Anidado Cumplida (inner = outer - padding >= 4px): SÍ
- Pipeline de 9 Pasos Ejecutado Secuencialmente: SÍ
- R-05, R-11, R-15, R-16, R-20, R-21, R-29, R-30, R-31 Verificados: SÍ
- Razones Clave Escritas Registradas: SÍ
```
