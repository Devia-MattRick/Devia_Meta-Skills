# 09 — Flujos Operativos, Edición Sustractiva y Auditoría Independiente

---

## 1. Catálogo de 24 Comandos / Modos Operativos

Estos flujos estructuran cualquier intervención sobre una interfaz:

- **Construcción:** `init` (descubrimiento → `PRODUCT.md`), `shape` (brief sin escribir código), `document` (extraer tokens → `DESIGN.md`), `extract` (consolidar patrones repetidos `3+` veces en componentes/tokens), `new-work` (creación/rediseño completo con Contrato de Dirección).
- **Evaluación:** `critique` (evaluación dual aislada `/40`), `audit` (auditoría técnica de código `/20`).
- **Refinamiento:** `polish` (cierre de calidad sin rediseño oculto en orden de triaje), `bolder` (amplificación focal usando *skeleton test*), `quieter` (desaturar `70–85%`, suavizar pesos `900→600`, reducir distancia de motion `10–20px`), `distill` (edición sustractiva), `harden` (resiliencia), `onboard` (activación y *time-to-value*).
- **Mejora:** `animate`, `colorize`, `typeset`, `layout`, `delight` (tesis de deleite de 1 oración calibrada por frecuencia/consecuencia; nunca bromear con dinero, pérdida o privacidad), `overdrive` (View Transitions, `@starting-style`, WebGL/WebGPU con fallback, proponiendo 2–3 direcciones antes de construir).
- **Corrección:** `clarify` (microcopy), `adapt` (responsive/nativo), `optimize` (CWV y rendimiento).
- **Mantenimiento:** `foundations` (checklist de 23 puntos), `doctor` (reparar deriva documental).

---

## 2. Edición Sustractiva (`distill` en 4 Pasos)

1. **Aislar la esencia:** Identificar el 20% de componentes que entrega el 80% del valor (1 objetivo primario por vista).
2. **Podar estructura y ruido visual:** Aplanar anidamientos, quitar bordes/sombras/fondos que no construyan jerarquía, reducir a `1–2` colores de marca + neutros, y consolidar a `~3` variantes de componente que cubran `~90%` de los casos.
3. **Podar interacción y copy:** Preferir edición inline frente a modales evitables, usar valores por defecto sensatos y eliminar introducciones que repiten el encabezado.
4. **Proteger contra la sobre-simplificación:** Verificar que no se ocultó información crítica ni se perdió claridad operativa.

---

## 3. Las 6 Pruebas Perceptuales Rápidas

1. **Squint Test (Entrecerrar ojos):** Los 1–3 bloques más visibles al desenfocar deben ser el mensaje principal y el CTA.
2. **Grayscale Test:** Al 100% de desaturación, la jerarquía, legibilidad, agrupación y estados de error/éxito deben seguir intactos.
3. **5-Second Test:** Un observador externo identifica oferta, audiencia y acción primaria en 5 segundos.
4. **Logo Swap:** Ocultar logo y nombre; la composición y el tono siguen siendo reconocibles.
5. **Regla Anti-Promedio:** Nombrar 3–6 decisiones concretas justificadas por el dominio que un generador por defecto no tomaría.
6. **Tríada de Autoría Humana:** ¿Se siente que viene de algún lugar real? ¿Tiene voz propia? ¿Se notaría si desapareciera?
7. **Prueba del Nombre del Rival (*Rival's Name Test*) y Consistencia entre Páginas:** Sustituir el nombre del cliente por el de un competidor en `<h1>`, subtítulo y encabezados; si la línea sigue siendo verdadera, reescribirla desde la Hoja de Hechos. Al construir múltiples páginas, comparar los primeros encabezados lado a lado para romper cadencias o chistes repetidos. Cuando sea posible, pasar el texto solo a un subagente lector fresco (*Fresh Reader*) para verificar comprensión de oferta, audiencia, diferenciación y líneas genéricas.

---

## 4. Evaluación Independiente sobre Interfaz Renderizada

### 4.1 Las 4 Salvaguardas y Disciplina de Compuerta (*Finish Gate*)
1. **Check 0 (Evidencia Renderizada Obligatoria):** Inspeccionar la app viva en servidor local (escritorio `1440px` arriba y abajo del pliegue, tablet vertical `768×1024` y `820×1180`, móvil `390×844` y reflow `320px`, ultra-ancho `1920+`, temas claro/oscuro, teclado, táctil, red lenta). Verificar también `<title>` distinto de `meta description`, `og:image` real del hero y `theme-color` = fondo base. Capturas faltantes o en blanco → veredicto inmediato `recapture`.
2. **Separación Productor vs. Evaluador:** El evaluador opera en contexto aislado, nunca edita archivos ni califica sus propios arreglos, y reporta hallazgos localizados (`archivo:línea` o región). Si se ejecuta en un solo contexto, marcar explícitamente `⚠️ DEGRADED: single-context`.
3. **Inspección de Doble Capa y Política de *Waivers*:** Escaneo determinista ([`scripts/ui-anti-slop-audit.mjs`](../scripts/ui-anti-slop-audit.mjs) + [`scripts/contrast-check.mjs`](../scripts/contrast-check.mjs)) + auditoría heurística de evidencia (NN/g 10 heurísticas, severidad `0–4`). Neutralizar el *Efecto Estética-Usabilidad*. **Prohibido** editar linters o detectar `navigator.webdriver`/`HeadlessChrome` para engañar al verificador; un falso positivo real se documenta con un *waiver* explícito (ID + objetivo puntual + razón `>= 12` caracteres; máximo `5` waivers por entrega).
4. **Veredictos Vinculantes:** `recapture` | `rebuild` | `fix` | `ship` (solo con cero contradicciones y cero hallazgos materiales abiertos). Detener para revisión humana tras `3` rondas consecutivas sin cierre (`OPEN`) y listar en el reporte final todo hallazgo abierto, *waiver*, hecho asumido (`data-assumed`), *stand-in* fotográfico y *client slot* pendiente.

### 4.2 Escalas de Puntuación Independientes
La calidad técnica y la autenticidad de diseño se miden por separado; ambas deben aprobar:
- **Critique (`/40`, 10 Heurísticas NN/g × 0–4, con 5 Personas: *Alex* power user, *Jordan* novato, *Sam* a11y, *Riley* stress tester, *Casey* móvil distraído):** `36–40` Excelente, `28–35` Bueno, `20–27` Aceptable, `12–19` Pobre, `0–11` Crítico.
- **Audit Técnico (`/20`, 5 dimensiones × 0–4 — A11y, Performance, Theming, Responsive/Adaptivity, Implementation Integrity):** `18–20` Excelente, `14–17` Bueno, `10–13` Aceptable, `6–9` Pobre, `0–5` Crítico.
- **Rúbrica Ponderada de Diseño (`1–10`, aprobación `>= 7.0`):** `30%` Design Quality, `30%` Craft, `20%` Originality, `20%` Functionality.

---

## 5. Formato de Revisión de Pulido (`quick` / `full`)

Usar `full` por defecto si no se especifica modo:
- **`quick`:** Ruta primaria y estados de mayor tráfico; reportar solo `HIGH` y `MEDIUM` (máx. `5` hallazgos, `1–3` candidatos rechazados).
- **`full`:** Alcance completo en Tipografía, Superficies, Animaciones, Iconos y Rendimiento (máx. `15` hallazgos, `2–5` candidatos rechazados).

Estructura obligatoria:
1. **Alcance y Cobertura:** Tabla `Categoría | Evidencia inspeccionada | Resultado` (nunca insinuar que se revisó lo no inspeccionado).
2. **Hallazgos agrupados por principio:** Tabla `Severity | Location (file:line) | Before | After | Why` (consolidar patrones sistémicos en una fila).
3. **Considerados pero Rechazados:** Tabla `Location | Candidate | Rejected because`.
4. **Verificación y Veredicto:** Comandos/interacciones ejecutados (incluyendo motion al 10%) y veredicto: `Block` (si queda `HIGH`), `Needs changes` (`MEDIUM`/`LOW`), o `Approve`.

---

## 6. Compuerta Maestra de Entrega (PASS/FAIL)

Antes de cerrar cualquier entrega, verificar los 4 bloques (marcar `N/A` en bloques no tocados en ediciones acotadas):
- **Bloque 1 — Piso No Negociable (P0/P1):** Contraste exacto, teclado/foco, `prefers-reduced-motion`, targets táctiles, cero `transition: all`, cero overflow horizontal.
- **Bloque 2 — Propósito, Jerarquía y Contención:** Ajuste de primera pantalla al modo, escala tipográfica disciplinada, cero eyebrows/chips decorativos/tarjetas anidadas/muros de botones.
- **Bloque 3 — Cobertura de Estados, Microcopy y Datos:** 9 estados cubiertos, copy directo sin tics de IA ni datos inventados, errores NN/g H9.
- **Bloque 4 — Triaje y Evidencia Renderizada:** Triaje `P0–P3` atacando la raíz en tokens/patrones compartidos, capturas renderizadas verificadas y veredicto independiente `ship`.

---

## 7. Pipeline de Rediseño en 9 Pasos, Triaje, Seguimiento Longitudinal y Herramientas Playwright

*(Migrado de `anti-slop-practices` / `unslop` CC BY 4.0 & `unslop-anything` MIT)*

### 7.1 Pipeline de Rediseño en 9 Pasos Secuenciales
Al construir (`DURING`) o refactorizar (`AFTER`) una UI, ejecutar las capas en orden estricto:
`1. Spacing` (grilla 4px, alineación) → `2. Color` (Quiet Chrome, 1 rampa, 3 roles de texto, 1 acento) → `3. Icons` (1 set 16–18px trazo 1.5px, cero emojis) → `4. Copy` (contexto/hechos, sin exclamaciones ni saludos) → `5. Type` (2 pesos 400/500, `tabular-nums`, sentence case) → `6. Layout` (proporciones reales de escritorio o hero asimétrico) → `7. Details` (radio anidado, keycaps, stat cards limpias, 1 gráfico dominante) → `8. Visuals` (producto real en código o prompt de 7 partes + máscara radial) → `9. Motion` (curva cúbica única, cero `transition-all` / `animate-pulse`, propiedades GPU).

### 7.2 Triaje de Intervención (`Heavy` / `Light` / `Healthy`), `Ask first` y Walk-through de 3 Personas
- **Walk-through de 3 Personas (antes del detector):** Recorrer la tarea principal como: (a) usuario nuevo, (b) usuario recurrente con prisa (1 pulgar en móvil / solo teclado en web), y (c) usuario con texto al `200%` / `accessibility-XXXL` y lector de pantalla.
- **Triaje:**
  - **`Heavy`:** Señales generadas en múltiples capas o bloqueo grave → aplicar Pipeline de 9 Pasos tras aprobar Dirección en 5 Líneas.
  - **`Light`:** Pantalla mayormente diseñada con pocos hallazgos aislados → corregir solo los hallazgos manteniendo paleta, tipografía y layout.
  - **`Healthy`:** Pantalla sana → declararlo explícitamente, ofrecer 2–3 ajustes menores opcionales con valores exactos y **no modificarla** sin autorización.
- **Severidad `Ask first`:** Nunca mover, eliminar ni redefinir un control frecuente, gesto familiar, URL existente, navegación o identidad visual sin preguntar primero al usuario.
- **Integridad de edición y ejecución (`R-33`, `R-35`):** Prohibido parchear CSS/código fuente con scripts `str.replace` externos; verificar siempre con compilación real, consola limpia y auditoría de clics elemento por elemento.

### 7.3 Seguimiento Longitudinal (`anti-slop/visits/`) con Escala Unificada
*(Ver [C-30](00-contradictions-resolution.md)).* La única escala oficial de puntuación es **`critique /40` + `audit /20`** (se retira la escala paralela `AUDIT UI 0–24` para evitar deriva entre agentes). Para `follow-up` entre visitas de una misma pantalla:
- Registrar las puntuaciones `critique /40` y `audit /20` (marcando con `~` cualquier subcriterio estimado sin ejecución en vivo), el triaje (`Heavy` / `Light` / `Healthy`) y los hallazgos priorizados.
- Limitar `Minor` a un máximo de `8` ítems y guardar el registro en `anti-slop/visits/<YYYY-MM-DD-HHmm>-<scope>.md`.

### 7.4 Herramientas de Automatización Incluidas en `scripts/`
- **`scripts/ui-detect.js`:** Detector estático multi-stack (0 dependencias, 33 reglas) para React, Vue, Svelte, Astro, Angular, HTML/CSS/Tailwind, SwiftUI, UIKit, Compose, Android XML, React Native, Flutter e Ionic (`node scripts/ui-detect.js src/ --json --platform web|mobile|universal`). Soporta `.anti-slop/config.json` e `anti-slop-ignore <rule-id>`.
- **`scripts/snapshot.mjs`:** Captura hermética de cualquier página en vivo a HTML autocontenido con Data URIs + `.live.png` testigo (`node scripts/snapshot.mjs https://ejemplo.com original.html --dark`).
- **`scripts/story.mjs`:** Renderiza video morphing (Playwright + ffmpeg, 1:1 o `--wide` 16:9) con reglas dinámicas rojas (`data-gap`, `data-radius`, `data-slop`).
- **`scripts/contrast-check.py` / `scripts/contrast-mcp.py`:** Verificador CLI WCAG 2.x (`--selftest`) y servidor MCP stdio `check_contrast` (complementarios a `scripts/contrast-check.mjs`).
