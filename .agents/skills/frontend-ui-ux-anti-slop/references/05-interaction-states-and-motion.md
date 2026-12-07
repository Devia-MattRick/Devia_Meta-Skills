# 05 — Interacción, Cobertura de Estados y Movimiento Funcional

---

## 1. Ergonomía Cognitiva y Revelación Progresiva (NN/g)

- **Memoria de trabajo:** Limitar grupos y puntos de decisión a **`<= 4` elementos** (`5–7` límite, `8+` sobrecargado). Navegación de primer nivel: `<= 5` ítems.
- **Ley de Hick:** Una acción primaria inconfundible por pantalla.
- **5 Reglas de Revelación Progresiva:**
  1. **Prueba del banco de trabajo:** `80%` de las *top tasks* completables en Nivel 1 sin abrir paneles secundarios.
  2. **Techo estricto de 2 niveles:** Si aparece un 3er nivel, podar complejidad en lugar de enterrarla.
  3. **Progresiva vs. Escalonada (*wizard*):** Progresiva por frecuencia en pantallas recurrentes; escalonada cronológica solo en flujos únicos.
  4. **Nunca ocultar información crítica:** Precios, permisos, advertencias de seguridad, compromisos legales, acciones irreversibles o atributos de comparación lado a lado.
  5. **Trazabilidad y memoria espacial:** Disparadores específicos con conteo (`"Todos los filtros (14)"` en lugar de `"Más..."`), reflejar filtros activos de Nivel 2 en Nivel 1, y prohibir menús adaptativos que reordenan controles solos.

---

## 2. Matriz de Ciclo de Vida de 9 Estados + 7 Estados Atómicos

Toda vista o módulo debe cubrir explícitamente los **9 estados**:

1. **Primer uso / Inicial:** 5 piezas de activación (qué vive aquí, por qué importa, acción directa o plantilla precargada, apoyo visual sobrio, ayuda opcional). Nunca tours forzados no saltables (si hay tour guiado: `3–7` pasos, saltable).
2. **Carga (*Loading*):** Skeletons con geometría coincidente (previene CLS), texto contextual (`"Cargando proyectos…"`), visualmente distinto del estado vacío. No flashear spinners en operaciones `< 400ms`.
3. **Vacío (*Empty*):** Distinguir 4 subtipos (vaciado por usuario, cero resultados de búsqueda/filtro con CTA de limpiar filtros, sin permisos con ruta de solicitud, fallo de carga). Prohibido `"No hay datos"`.
4. **Parcial / Uno:** Estabilidad visual con un solo registro.
5. **Ideal / Poblado:** Estado nominal.
6. **Desborde / Extremo:** Cadenas `100+` chars con wrap/truncamiento controlado + acceso al texto completo; `1,000+` registros con paginación/virtualización a partir de `> 50` ítems; imágenes rotas; campos faltantes.
7. **Error:** Aislar al módulo afectado, preservar lo que escribió el usuario, causa en lenguaje claro + reintento/recuperación directa.
8. **Éxito / Confirmación:** Confirmación breve, indicar consecuencia solo si cambia la decisión del usuario, anunciar actualizaciones asíncronas a lectores de pantalla (`aria-live="polite"`).
9. **Concurrencia y Permisos:** Mantener submit habilitado hasta iniciar la petición, deshabilitar *in-flight* (prevenir doble envío); limpiar timers/suscripciones al desmontar; UI optimista siempre respaldada por *rollback* automático en error.

**7 Estados Atómicos de Control:** `reposo`, `hover` (solo `pointer: fine`), `foco visible`, `activo/presionado`, `deshabilitado` (sin tooltips inaccesibles), `cargando`, `error`.

**Verdad Operativa e Interactividad Real:**
- **Cero botones muertos (`R-26`):** Todo botón, menú o enlace debe ejecutar una acción real. Si un control aún no puede implementarse, eliminarlo (en producción) o marcarlo con `// TODO` y etiqueta honesta (en prototipos internos; *ver [C-26](00-contradictions-resolution.md)*).
- **Verdad en estados de red:** Prohibido disfrazar una carga fallida como estado vacío (*"Sin registros aún"* cuando el fetch falló) o calcular totales globales desde una sola página de resultados paginados.

---

## 3. Movimiento Funcional, Interrumpibilidad y Latencia

### 3.1 Presupuesto Estratificado *(ver [C-07](00-contradictions-resolution.md), [C-08](00-contradictions-resolution.md))*
- **Alta frecuencia / atajos / menús contextuales recurrentes:** **`0ms`** (o cambio de color/opacidad `<= 150ms`). Cero coreografías de carga en modo *Operar*.
- **Feedback inmediato / press:** **`100–150ms`**.
- **Cambios de estado rutinarios:** **`150–250ms`** (salidas `~30%` más rápidas que entradas, ej. `150ms` vs. `300ms`).
- **Layout / overlays / View Transitions:** **`300–450ms`**.
- **Entrada focal autoral (*Persuadir/Experimentar*):** **`500–800ms`** (máximo 1 momento coreografiado por página; evitar clones mecánicos de scroll-reveal en cada bloque).
- **Curvas:** `ease-out` exponencial (`cubic-bezier(0.16, 1, 0.3, 1)` o `(0.22, 1, 0.36, 1)`) para entradas y salidas; `ease-in-out` para desplazamientos internos; `linear` solo para progreso continuo. **Prohibido `ease-in`** en controles interactivos.
- **Umbrales de latencia percibida:** Nielsen (`0.1s` instantáneo, `1.0s` flujo, `10s` pérdida de foco), Doherty (`< 400ms`), latencia de puntero (`34–137ms`). Prohibido barras de progreso deshonestas atascadas en `90%`.

### 3.2 Interrumpibilidad y Patrones Concretos
- **CSS Transitions vs. Keyframes:** Usar **CSS transitions** para cambios de estado interactivos (se reorientan sin saltos si el usuario cambia de opinión a mitad de camino). Reservar `@keyframes` para secuencias únicas (*one-shot*).
- **Split & Stagger (entradas infrecuentes):** Dividir en bloques semánticos (título, descripción, CTA) y escalonar `~100ms` (`~80ms` entre palabras en títulos) usando exclusivamente `opacity` (`0 → 1`) y `transform: translate3d(0, 12px, 0) → translate3d(0, 0, 0)` *(prohibido `filter: blur()` en texto, tarjetas o heroes; ver [C-14](00-contradictions-resolution.md))*. Nunca escalonar interacciones frecuentes.
- **Salidas sutiles:** Usar un `translateY(-12px)` fijo pequeño en lugar de `100%` de altura (excepto cajones/tarjetas donde el contexto espacial importa).
- **Iconos contextuales (exacto, *ver [C-14](00-contradictions-resolution.md)*):** Animar con `scale: 0.25 → 1`, `opacity: 0 → 1` y, únicamente si el elemento cumple la cota preventiva (`<= 48×48px` / `2,304 CSS px²`, radio `<= 4px` terminando en `filter: none`, máximo `3` elementos concurrentes, sin `backdrop-filter`, sin `border-radius`+`overflow: hidden` sin margen, fuera de capas en scroll activo y sin `will-change: filter` persistente), `filter: blur(4px) → none`. Con `motion`/`framer-motion`: `{ type: "spring", duration: 0.3, bounce: 0 }` (respetar el paquete ya instalado). Sin librería: mantener ambos iconos en el DOM (uno `position: absolute`) y hacer cross-fade con `transition: opacity 300ms, filter 300ms, scale 300ms` y `cubic-bezier(0.2, 0, 0, 1)`. Bajo `prefers-reduced-motion: reduce`, resolver con `filter: none` y transición simple de opacidad. Para elementos grandes (`> 48×48px`), usar *crossfade* de `opacity` sobre una copia estática pre-desenfocada.
- **Scale on Press** *(ver [C-09](00-contradictions-resolution.md))*: `active:scale-[0.96]` (`0.98` en superficies anchas, nunca `< 0.95`) con `transition: scale 150ms ease-out` y prop `static` para desactivarlo.
- **Omitir animación al cargar página:** Usar `initial={false}` en `AnimatePresence` para toggles, tabs e iconos que ya nacen en su estado por defecto (verificar que no rompa entradas intencionales de hero).
- **Hover sin mover el objetivo:** En tarjetas con elevación al hover, levantar el hijo interno (`translateY(-2px)`), nunca mover la caja receptora del puntero.

### 3.3 Higiene, Accesibilidad y Revisión de Movimiento
- **El movimiento nunca es el único canal de feedback:** Siempre acompañar con una señal estática (color, icono o etiqueta).
- **Suprimir transiciones durante el cambio de tema claro/oscuro.** Pausar bucles fuera de pantalla; proveer control de pausa/detención para animaciones automáticas `> 5s`.
- **`prefers-reduced-motion: reduce`:** Proveer una **alternativa intencional suavizada** (fade de opacidad o cambio directo preservando confirmación de estado). **Flaggear como defecto de a11y** el kill global de `0.01ms`.
- **Revisión al 10% de velocidad:** Reproducir animaciones al 10% en DevTools buscando las 5 formas de fallo: `entrance-replay`, `crossfade-dip`, `orphan-linger`, `end-paint-swap`, `start-jump`/`end-jump` en `box-shadow`.

---

## 4. Arquitectura de Movimiento en 3 Capas y Bucles de Tarjeta (Landings / *Persuadir*)

*(Ver [C-22](00-contradictions-resolution.md))*

1. **Capa 1 — Entrada única del Hero al cargar (`~1.1s`):** El `<h1>` entra línea por línea desde máscaras (`700ms`, `80ms` entre líneas), seguido del subtítulo y CTA (`520ms`, `+12px`, `60ms` entre elementos), mientras la fotografía asienta de `1.05 → 1` (`1.1s`) o la ventana UI de `0.98 → 1` (`900ms`). **Invariante:** sin JS, bajo `prefers-reduced-motion` o si el script tarda `> 700ms`, el hero siempre se muestra completo y legible. Nunca usar loaders, pantallas de espera ni una segunda entrada.
2. **Capa 2 — 1 a 2 Momentos Focales Dedicados:** Cada momento vive en su propia sección (nunca dentro de una tarjeta ni en dos secciones vecinas). En sitios `other` (`place`, `product`, `service`), usar exclusivamente momentos liderados por fotografía o tipografía (capítulos fotográficos, revelado de foto, resaltado de frase al scroll) con `position: sticky` nativo. **Prohibido** cualquier *scroll-reveal* (fade/rise/stagger) en tarjetas, filas o listas, parallax sobre texto, scroll-jacking o librerías de smooth-scroll (Lenis/Locomotive).
3. **Capa 3 — Capa de Hover y Press (Universal):**
   - Tarjeta enlazada: elevación `2px` (`180ms/120ms`), borde ligeramente más oscuro; tarjeta sin enlace: sin movimiento.
   - Fotografía enlazada: `scale(1.02–1.03)` (`600ms in / 400ms out`) dentro de `overflow: hidden` (el marco nunca crece ni se mueve).
   - Botón: paso visual sutil (`1px` arriba / tono `14%` hacia tinta en hover `150ms/120ms`; press `90ms` con `scale(0.96–0.985)`). Flecha inline: `+3px` derecha. Subrayado de enlace: dibuja de izquierda a derecha.
   - Anillo de foco (`:focus-visible`): `2px` sin transición (aparece en el primer frame).
4. **Bucles dentro de visuales de tarjeta (solo `tech`):** Máximo `1` bucle activo por grupo de tarjetas (`data-ui-loop`) y nunca `2` bucles visibles en la misma pantalla. Ciclo de `2.5–4s`, sembrado en su **estado final completo** (nunca arranca en una ventana vacía), reinicia al entrar puntero o foco, se pausa fuera de pantalla/pestaña oculta, y lleva botón de pausa `32px` obligatorio si corre `> 5s` (WCAG 2.2.2). En móvil (`< 640px`) y `prefers-reduced-motion`, mostrar el estado final estático.
