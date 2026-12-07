# Anti-Slop: Rendimiento Web y Core Web Vitals

> Especificación autoritativa para rendimiento web en tiempo de ejecución. Parte del Sistema Definitivo Anti-Slop.
> Alinea la implementación técnica con los estándares Core Web Vitals de Google y los pipelines modernos de renderizado del navegador.

---

## 1. Los Tres Core Web Vitals (Estándar p75)

Todos los Core Web Vitals se miden en el **percentil 75** de las visitas de usuarios reales (CrUX):

| Métrica | Meta (Bueno) | Requiere Mejora | Pobre | Enfoque Operativo |
| :--- | :--- | :--- | :--- | :--- |
| **LCP** (Largest Contentful Paint) | **$\le$ 2.5s** | 2.5s – 4.0s | > 4.0s | Velocidad de carga percibida del elemento visual principal. |
| **INP** (Interaction to Next Paint) | **$\le$ 200ms** | 200ms – 500ms | > 500ms | Capacidad de respuesta de la interfaz ante clics/pulsaciones. |
| **CLS** (Cumulative Layout Shift) | **$\le$ 0.10** | 0.10 – 0.25 | > 0.25 | Estabilidad visual durante el ciclo de vida de la página. |

> **Directiva R-40:** Jamás reportes puntuaciones sintéticas o no medidas de Web Vitals como verdades absolutas. Si no hay datos de campo en producción, indícalo explícitamente: "No medido en producción".

---

## 2. Directivas de Optimización de LCP

1. **Imagen Principal (Hero) Descubrible (R-40):**
   - El recurso visual principal debe existir en el marcado HTML inicial como una etiqueta `<img>` nativa, nunca inyectada dinámicamente con JavaScript ni escondida en `background-image` de CSS.
   - Declara `fetchpriority="high"` y jamás uses carga perezosa (`loading="lazy"`):
     ```html
     <!-- ✅ Elemento LCP descubrible y priorizado -->
     <img src="/assets/hero.webp" alt="Arquitectura del Sistema"
          width="1200" height="630" fetchpriority="high">
     ```
2. **Eliminar Recursos que Bloquean el Renderizado:**
   - Inserta el CSS crítico (< 14KB) en línea dentro de `<head>`.
   - Difiere hojas de estilo y scripts no esenciales: `<script defer src="...">`.
3. **Speculation Rules API para Navegación Instantánea:**
   Prerenderiza páginas siguientes altamente predecibles dentro del mismo origen:
   ```html
   <script type="speculationrules">
   {
     "prerender": [{
       "where": { "href_matches": "/docs/*" },
       "eagerness": "moderate"
     }]
   }
   </script>
   ```
   *Precaución: Condiciona analíticas y llamadas que muten estado en el cliente a `document.prerendering` para evitar dispararlas mientras la página se procesa en segundo plano.*

---

## 3. Directivas de Optimización de INP

1. **Dividir Tareas Largas (> 50ms):**
   Devuelve el control al hilo principal del navegador utilizando `scheduler.yield()` o `setTimeout`:
   ```ts
   async function processLargeDataset(items: Item[]) {
     for (const item of items) {
       transform(item);
       if (scheduler?.yield) {
         await scheduler.yield();
       } else {
         await new Promise((resolve) => setTimeout(resolve, 0));
       }
     }
   }
   ```
2. **Evitar Re-renderizados Pesados en Respuestas a Entradas:**
   Aplica debounce en campos de búsqueda (prefiriendo la clausura nativa de 6 líneas con `setTimeout`/`clearTimeout` sobre `lodash.debounce`; ver [12-lean-engineering-ponytail.md](12-lean-engineering-ponytail.md) §5.2) y gestiona actualizaciones masivas de interfaz mediante `React.startTransition`, Signals de Angular o Web Workers.

---

## 4. Directivas de Estabilidad CLS

1. **Dimensiones Intrínsecas en Medios:**
   Cada `<img>`, `<video>` e `<iframe>` debe declarar atributos explícitos `width` y `height`, o la propiedad CSS `aspect-ratio` para reservar el espacio antes de la descarga de los activos:
   ```css
   img {
     aspect-ratio: 16 / 9;
     width: 100%;
     height: auto;
   }
   ```
2. **Espacio Reservado para Inyecciones Dinámicas:**
   Declara contenedores con altura mínima (`min-height`) para alertas, banners o widgets asíncronos para evitar saltos bruscos en el contenido inferior.

---

## 5. Regla Estricta de Reporte y Sospechas Estáticas por Stack

### Regla de No-Alucinación de Rendimiento
> **El rendimiento jamás se califica como "sano" desde lectura estática de código.** *(Alineado con la Frontera de Honestidad en [12-lean-engineering-ponytail.md](12-lean-engineering-ponytail.md) §7.3: jamás inventes métricas de ahorro o rendimiento no medidas).*
> Toda auditoría o reporte de entrega que no haya ejecutado un profiler real en compilación de producción/release debe incluir explícitamente la línea:
> `Performance: Not profiled.` (junto con las sospechas estáticas encontradas, etiquetadas como *suspected*).
> Si se perfiló realmente, indicar dispositivo/navegador, tipo de build y herramienta:
> `Performance: Profiled on <dispositivo/navegador>, <build type>, with <herramienta>: LCP X, INP Y, CLS Z.`

### Pistas Estáticas de Bajo Rendimiento (Sospechas en Código)
Reportar bajo severidad *Noticeable* como sospecha hasta confirmar con profiler:
- **Listas sin virtualización (`unvirtualized-list`):** Mapear colecciones largas dentro de contenedores con scroll plano en lugar de usar listas virtualizadas (`FlatList`/`FlashList`, `LazyColumn`, `ListView.builder`, virtual scroller web), o `FlatList` sin `keyExtractor` ni `renderItem` memoizado.
- **Trabajo pesado en hilo principal:** Parseo de JSON, ordenamiento o filtrado complejo directamente dentro de `render`, `body`, `build` o getters de plantilla; lecturas síncronas de almacenamiento (`AsyncStorage` en bucle, `UserDefaults` grandes).
- **Imágenes:** Descargar imágenes remotas de tamaño completo para mostrar miniaturas sin redimensionamiento ni caché.
- **Arranque (Startup):** Inicializar todos los SDKs, analíticas y configuración remota de forma bloqueante antes del primer frame.
- **Animación:** Animaciones manejadas por JS en React Native existiendo driver nativo/Reanimated, o animaciones de layout aplicadas a cada fila de una lista.
