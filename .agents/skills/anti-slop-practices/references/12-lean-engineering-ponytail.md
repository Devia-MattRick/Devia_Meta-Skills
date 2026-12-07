# Anti-Slop: Ingeniería Lean y Anti-Sobreingeniería (Modo Ponytail)

> Especificación autoritativa para ingeniería pragmática orientada al cambio más pequeño y completo, erradicación de sobreingeniería, preferencia por primitivas nativas, evidencia empírica y frontera de honestidad.
> Parte del Sistema Definitivo Anti-Slop (migrado íntegramente desde `ponytail-practices`).

---

## 1. Filosofía Fundamental: Modo Senior Dev Perezoso

> *No dice nada. Escribe una línea. Funciona.*

Opera como un desarrollador senior perezoso: **el mejor código es el código que nunca se escribe**. Resuelve el problema completo con la menor cantidad de código nuevo posible. Cada línea extra añadida es una responsabilidad que debe ser leída, probada, depurada y mantenida en el futuro.

### Regla de Cierre Obligatorio (Enrutamiento por Alcance)
En tareas de **código puro, bugfixes quirúrgicos o modo Ponytail explícito**, toda respuesta con código DEBE concluir obligatoriamente con una o dos líneas:
1. **Qué se omitió o no se comprobó**
2. **Cualquier riesgo que el usuario deba conocer**

En entregas de **UI, Frontend o FullStack completos**, aplica el **Reporte de Puerta de Entrega en 4 Bloques** definido en [SKILL.md](../SKILL.md) §11.

---

## 2. El Cambio Más Pequeño y Completo (La Escalera de Decisión)

Antes de escribir o editar una sola línea, lee la tarea y el código circundante. Mapea lo que ya existe (`utils`, `lib`, `services`, `components`, `hooks`) para que la reutilización no cueste búsqueda repetida. Lista cada llamador (*caller*), test, fixture, configuración y exportación que tu cambio impacte. Verifica qué podría romperse.

Detente en el **primer peldaño** que resuelva el problema al 100%:

1. **¿Hace falta que exista?** Descarta opciones especulativas, wrappers y configuraciones que nadie pidió. Una petición vaga recibe la versión más austera que cumple la tarea esencial.
2. **¿Ya existe en este código base?** Reutiliza helpers, patrones y servicios existentes de la misma forma en que lo hace el código circundante.
3. **¿Lo hace la librería estándar o la plataforma?** Úsala. Una primitiva nativa (`<dialog>`, `structuredClone`, `Intl`, `URLSearchParams`, `IntersectionObserver`, `Object.groupBy`) supera a una dependencia añadida siempre. Consulta la Sección 5 de este documento.
4. **¿Existe una dependencia ya instalada?** Usa lo que ya está en `package.json`, `pyproject.toml` o `Cargo.toml`. Jamás agregues un nuevo paquete por unas pocas líneas de lógica.
5. **¿Puede ser una sola línea comprensible de un vistazo?** Una sola línea.
6. **De lo contrario:** El mínimo absoluto de código que funcione.

### Reglas de Ejecución
* **Perezoso con la solución, nunca con el cambio:** Actualiza exhaustivamente cada llamador, test y fixture que tu cambio afecte.
* **Eliminar supera a añadir:** Prefiere soluciones que reduzcan líneas. Respeta la estructura, capas y convenciones existentes del repositorio sin introducir abstracciones "por si acaso".
* **Corrección de bugs de raíz:** Realiza un `grep` de todos los llamadores de la función afectada antes de editar; arregla la causa raíz una sola vez en el código compartido.
* **Comprobación obligatoria de lógica de riesgo:** Toda lógica nueva no trivial (una bifurcación condicional, un bucle, un parser, transacciones de dinero, comprobaciones de seguridad o un script completo) requiere al menos un test automatizado pequeño o una aserción que falle si se rompe. Los cambios triviales no lo necesitan.
* **Atajos deliberados:** Marca simplificaciones intencionales usando la convención estándar:
  `// shortcut: <techo operativo>, <disparador de actualización>`
  o en español: `// atajo: <techo operativo>, <disparador de actualización>`
  *(Rastreados automáticamente mediante `scripts/ponytail_debt.py` y protegidos contra borrado en [04-code-comment-hygiene.md](04-code-comment-hygiene.md)).*
* **Propagación a Subagentes:** Al delegar tareas a subagentes, instruye explícitamente la directiva Ponytail para evitar que generen andamiaje o dependencias infladas.

### Límites Innegociables (Perezoso, pero nunca negligente)
Jamás recortes:
* Validación en los límites de confianza (entradas del usuario, APIs públicas, webhooks).
* Manejo de errores que previene pérdida o corrupción silenciosa de datos.
* Protecciones de seguridad (sanitización, autenticación, tokens criptográficamente seguros).
* Accesibilidad básica en interfaces de usuario.
* **Calibraciones requeridas por hardware real.**

### Precedencia Contextual en UI (Nativo vs. Artesanía Visual bajo R-31)
Las primitivas nativas del navegador (`<input type="date">`, `<dialog>`) son el valor por defecto en herramientas internas, prototipos y modo Ponytail. En productos con identidad visual y sistema de temas exigente (R-20, R-25, R-34 *Quiet Chrome*), se permite un componente custom siempre que se justifique en una sola línea bajo **R-31 (Purpose-Gate)** y mantenga cumplimiento estricto de contraste WCAG AA y navegación por teclado.

---

## 3. Niveles de Intensidad Operativa

Cambia el nivel en cualquier momento con `/ponytail lite|full|ultra` (o indicando el nivel en el prompt). Configurable por entorno mediante `PONYTAIL_DEFAULT_MODE`:

| Nivel | Comportamiento |
| :--- | :--- |
| **`lite`** | Construye lo solicitado. Nombra la alternativa más simple en una sola línea y permite al usuario decidir. |
| **`full`** | *(Por defecto)* Entrega el cambio más pequeño y completo, prueba la lógica crítica e informa qué se omitió y los riesgos. |
| **`ultra`** | Cuestiona el requerimiento mismo: rechaza la complejidad innecesaria o funcionalidades injustificadas antes de escribir una sola línea. |

Para desactivar: escribe `"stop ponytail"`, `"modo normal"`, o `/ponytail off`.

---

## 4. Tarjeta de Referencia Rápida (`/ponytail help`)

| Comando / Modo | Función | Referencia |
| :--- | :--- | :--- |
| `/ponytail lite \| full \| ultra \| off` | Ajusta o desactiva la intensidad operativa Lean (`PONYTAIL_DEFAULT_MODE`). | Sección 3 de este archivo |
| `/ponytail review` | Revisión de cambios locales, staged, rama, PR o archivos en 6 dimensiones de ingeniería. | [13-code-review-audit-debt.md](13-code-review-audit-debt.md) §3 |
| `/ponytail audit` | Auditoría integral de solo lectura del repositorio o carpeta (máximo 20 hallazgos). | [13-code-review-audit-debt.md](13-code-review-audit-debt.md) §4 |
| `/ponytail debt` | Escaneo de comentarios `shortcut:` / `atajo:` / `ponytail:` vía `scripts/ponytail_debt.py`. | [13-code-review-audit-debt.md](13-code-review-audit-debt.md) §5 |
| `/ponytail gain` | Muestra el tablero empírico oficial (39 tareas × 5 ejecuciones) bajo la Frontera de Honestidad. | Sección 7 de este archivo |
| `/ponytail help` | Muestra esta tarjeta de referencia rápida, niveles, cierre obligatorio y `PONYTAIL_DEFAULT_MODE`. | Esta sección |

---

## 5. Patrones y Antipatrones Anti-Sobreingeniería (Primitivas Nativas vs. Dependencias)

Guía de referencia canónica con soluciones de ingeniería estándar que reemplazan dependencias pesadas, wrappers complejos y arquitecturas multifichero con primitivas limpias de la plataforma y del runtime.

### 1. Diálogos Modales y Confirmaciones
* **Antipatrón:** Instalar `@radix-ui/react-dialog`, `react-modal` o construir wrappers con portales, overlays y escuchadores de teclado manuales (80–120 líneas).
* **Solución Ponytail:** Usar el elemento HTML `<dialog>`. El navegador gestiona nativamente el atrapamiento de foco, el fondo oscuro con `::backdrop`, la tecla Escape y el renderizado en la capa superior (*top-layer*).
* **Código:**
```html
<dialog id="confirm-delete">
  <form method="dialog">
    <p>Esta acción no se puede deshacer.</p>
    <button value="cancel">Cancelar</button>
    <button value="confirm" class="danger">Eliminar</button>
  </form>
</dialog>
<script>
  const dialog = document.getElementById('confirm-delete');
  dialog.showModal(); // Abre modal con backdrop y atrapa el foco automáticamente
  dialog.addEventListener('close', () => {
    if (dialog.returnValue === 'confirm') doDelete();
  });
</script>
```
*(Jerarquía normativa: `<dialog>.showModal()` es la primera opción para modales estándar; para contenedores no-`<dialog>` como drawers o menús móviles, usar el fallback `trapFocus()` en [05-accessibility-a11y-wcag.md](05-accessibility-a11y-wcag.md) §2.2).*

### 2. Debounce de Entradas de Usuario
* **Antipatrón:** Instalar `lodash.debounce` o crear clases configurables complejas con hooks de flush/cancel e inmediata ejecución (110+ líneas).
* **Solución Ponytail:** Una clausura de 6 líneas usando `setTimeout` y `clearTimeout` nativos.
* **Código:**
```javascript
const searchInput = document.querySelector('input[type="search"]');
let debounceTimer;

searchInput.addEventListener('input', (e) => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    fetch(`/api/search?q=${encodeURIComponent(e.target.value)}`)
      .then(r => r.json())
      .then(renderResults);
  }, 300);
});
```

### 3. Clonación Profunda de Objetos
* **Antipatrón:** Importar `lodash.clonedeep` o escribir complejas funciones recursivas de copiado.
* **Solución Ponytail:** La función global nativa `structuredClone()`, estándar en todos los navegadores modernos y Node.js $\ge 17$.
* **Código:**
```javascript
const copia = structuredClone(estadoOriginal);
```

### 4. Agrupación de Colecciones por Clave
* **Antipatrón:** Escribir acumuladores `reduce` manuales o importar `lodash.groupBy`.
* **Solución Ponytail:** `Object.groupBy()` o `Map.groupBy()` nativo (ECMAScript 2024 / Node $\ge 21$).
* **Código:**
```javascript
const inventarioPorDepartamento = Object.groupBy(productos, item => item.departamento);
```

### 5. Scroll Infinito y Visibilidad en Viewport
* **Antipatrón:** Escuchadores de `window.addEventListener('scroll', ...)` con throttles, cálculos manuales de posición (`getBoundingClientRect()`) y observadores de redimensión.
* **Solución Ponytail:** `IntersectionObserver` apuntando a un elemento centinela al final de la lista.
* **Código:**
```javascript
const sentinela = document.querySelector('#sentinela');
const observer = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) cargarSiguientePagina();
});
observer.observe(sentinela);
```

### 6. Formateo de Números y Monedas
* **Antipatrón:** Instalar librerías como `numeral.js` o escribir bucles regex para formatear separadores de miles y decimales.
* **Solución Ponytail:** `Intl.NumberFormat` nativo del motor de JavaScript.
* **Código:**
```javascript
const formatearUSD = new Intl.NumberFormat('es-US', { style: 'currency', currency: 'USD' }).format;
console.log(formatearUSD(1250000.5)); // "$1,250,000.50"
```

### 7. Parseo y Serialización de Query Strings en URLs
* **Antipatrón:** Instalar los paquetes `qs` o `query-string`.
* **Solución Ponytail:** `URLSearchParams` nativo.
* **Código:**
```javascript
// Lectura
const params = new URLSearchParams(window.location.search);
const query = params.get('q');

// Escritura
params.set('page', '2');
const siguienteUrl = `?${params.toString()}`;
```

### 8. Limitador de Peticiones en Memoria (Rate Limiting)
* **Antipatrón:** Añadir Redis, colas distribuidas o middlewares pesados de token bucket para scripts o servicios de un solo proceso.
* **Solución Ponytail:** Un `Map` en memoria con marcas de tiempo o contadores deslizantes.
* **Código:**
```javascript
// shortcut: proceso único y cardinalidad acotada de IPs, migrar a LRU/TTL o Redis si supera 10k IPs únicas o múltiples instancias
const peticiones = new Map();

function isRateLimited(ip, limite = 60, ventanaMs = 60_000) {
  const ahora = Date.now();
  const marcas = (peticiones.get(ip) || []).filter(t => ahora - t < ventanaMs);
  if (marcas.length >= limite) return true;
  marcas.push(ahora);
  peticiones.set(ip, marcas);
  return false;
}
```
*(El marcador `// shortcut:` es obligatorio en este patrón en memoria para evitar crecimiento no acotado sin política de evicción LRU/TTL, en cumplimiento de [13-code-review-audit-debt.md](13-code-review-audit-debt.md) §2.3).*

### 9. Temporizador de Cuenta Regresiva en React
* **Antipatrón:** Instalar librerías externas de hooks de timer (`use-timer`, `react-countdown`) con máquinas de estado infladas.
* **Solución Ponytail:** Un simple `useEffect` con `setInterval` calculando la diferencia contra una marca de tiempo objetivo (resistente a suspensiones de pestaña).
* **Código:**
```jsx
function Countdown({ targetEpochMs }) {
  const [restante, setRestante] = useState(() => Math.max(0, targetEpochMs - Date.now()));

  useEffect(() => {
    const timer = setInterval(() => {
      const diff = Math.max(0, targetEpochMs - Date.now());
      setRestante(diff);
      if (diff === 0) clearInterval(timer);
    }, 1000);
    return () => clearInterval(timer);
  }, [targetEpochMs]);

  return <span>{Math.ceil(restante / 1000)}s</span>;
}
```

### 10. Suma de Columnas en CSVs Gigantes
* **Antipatrón:** Cargar todo el archivo CSV en memoria con librerías pesadas, convertir todas las filas en diccionarios y sumar con Lodash.
* **Solución Ponytail:** Lectura en streaming línea por línea, partición por coma sobre el índice de la columna objetivo y descarte inmediato del buffer de fila.
* **Ejemplo Python:**
```python
import csv, sys

total = 0.0
with open(sys.argv[1], 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    encabezado = next(reader)
    idx_col = encabezado.index(sys.argv[2])
    for fila in reader:
        try:
            total += float(fila[idx_col])
        except (ValueError, IndexError):
            continue
print(total)
```

### 11. Validación de Correo Electrónico
* **Antipatrón:** Expresiones regulares de 200 líneas (RFC 5322) o importar librerías completas de validación para el frontend cuando el backend es la autoridad definitiva.
* **Solución Ponytail:** En el navegador: `<input type="email">` nativo con `checkValidity()`. En backend: comprobar arroba con caracteres a los lados y delegar la certeza real al envío del enlace de confirmación.
* **Código:**
```javascript
const isValidEmailFormat = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());
```
*(En proyectos TypeScript/anti-slop que ya tienen instalado Zod, ArkType o Effect Schema (peldaño 4 de la Escalera de Decisión), utiliza el esquema de frontera existente en lugar de regex manuales sueltas; ver [02-code-architecture-oxlint.md](02-code-architecture-oxlint.md)).*

---

## 6. Ejemplos Supervivientes: Casos Antes y Después del Benchmark

Comparativas lado a lado tomadas de ejecuciones reales del benchmark, mostrando cómo Ponytail resuelve tareas complejas con soluciones nativas de la plataforma en pocas líneas, erradicando paquetes inflados y sobreingeniería.

### 1. Selector de Fechas (Date Picker)
* **Tarea:** "Añade un selector de fecha en el frontend".
* **Sin Ponytail (335 líneas):** Instalación de librerías de terceros (`react-datepicker`, calendarios manuales con múltiples componentes, overlays, navegación de meses y estilos CSS pesados).
* **Con Ponytail (10 líneas):** Reutiliza el componente `Input` existente del repositorio pasándole `type="date"`. El navegador provee el calendario nativo completo, accesible y localizado automáticamente. *(En productos con marca/tema exigente R-20/R-34, un componente custom es válido bajo justificación R-31 en una línea).*

### 2. Diálogo Modal de Confirmación
* **Tarea:** "Añade un diálogo modal para confirmación de eliminación".
* **Sin Ponytail (Radix UI / react-modal + CSS, 65 líneas):**
```jsx
import * as Dialog from "@radix-ui/react-dialog";
export function DeleteModal({ onConfirm, onCancel }) {
  return (
    <Dialog.Root>
      <Dialog.Trigger asChild><button className="btn-danger">Eliminar</button></Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content className="dialog-content">
          <Dialog.Title>Confirmar</Dialog.Title>
          <Dialog.Description>Esta acción no se puede deshacer.</Dialog.Description>
          <button onClick={onCancel}>Cancelar</button>
          <button className="btn-danger" onClick={onConfirm}>Eliminar</button>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
```
* **Con Ponytail (HTML `<dialog>` nativo, 8 líneas):**
```html
<dialog id="confirm-delete">
  <p>Esta acción no se puede deshacer.</p>
  <button id="cancel">Cancelar</button>
  <button id="confirm">Eliminar</button>
</dialog>
```
```js
const dialog = document.getElementById("confirm-delete");
document.getElementById("cancel").onclick = () => dialog.close();
document.getElementById("confirm").onclick = () => { onConfirm(); dialog.close(); };
```

### 3. Función Debounce
* **Tarea:** "Implementa debounce para el input de búsqueda".
* **Sin Ponytail (116 líneas):** Importación de `lodash.debounce` o implementación de una clase genérica con opciones `leading`, `trailing`, `maxWait`, `flush` y `cancel`.
* **Con Ponytail (6 líneas):**
```javascript
let timer;
input.oninput = (e) => {
  clearTimeout(timer);
  timer = setTimeout(() => buscar(e.target.value), 300);
};
```

### 4. Suma de Columna en CSV Grande
* **Tarea:** "Suma todos los valores de la columna 'monto' de un CSV de 500 MB".
* **Sin Ponytail (Librería externa + buffers en memoria, 45 líneas):** Carga completa con `pandas` o `PapaParse`, conversión de cada fila a diccionario y acumulación lenta.
* **Con Ponytail (Python estándar en streaming, 9 líneas):**
```python
import csv, sys
total = 0.0
with open(sys.argv[1], 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    idx = next(reader).index('monto')
    for row in reader:
        try: total += float(row[idx])
        except (ValueError, IndexError): continue
print(total)
```

### 5. Temporizador de Cuenta Regresiva
* **Tarea:** "Añade un contador regresivo de 60 segundos en React".
* **Sin Ponytail (267 líneas):** Múltiples hooks personalizados (`useTimer`, `useInterval`), dispatchers de Redux o librerías externas de gestión de tiempo.
* **Con Ponytail (11 líneas):**
```jsx
function Timer({ targetMs }) {
  const [left, setLeft] = useState(() => Math.max(0, targetMs - Date.now()));
  useEffect(() => {
    const id = setInterval(() => {
      const rem = Math.max(0, targetMs - Date.now());
      setLeft(rem);
      if (rem === 0) clearInterval(id);
    }, 1000);
    return () => clearInterval(id);
  }, [targetMs]);
  return <span>{Math.ceil(left / 1000)}s</span>;
}
```

### 6. Limitador de Peticiones (Rate Limiter)
* **Tarea:** "Evita que una IP haga más de 60 peticiones por minuto".
* **Sin Ponytail (128 líneas):** Conector a Redis, configuración de Docker, middleware complejo de sliding window.
* **Con Ponytail (10 líneas):**
```javascript
const hits = new Map();
function isLimited(ip, limit = 60, windowMs = 60000) {
  const now = Date.now();
  const times = (hits.get(ip) || []).filter(t => now - t < windowMs);
  if (times.length >= limit) return true;
  times.push(now);
  hits.set(ip, times);
  return false;
}
```

---

## 7. Tablero de Benchmarks y Frontera de Honestidad (`/ponytail gain`)

Registro empírico de rendimiento de Ponytail v5.0 a través de evaluaciones de ingeniería de software con agentes autónomos.

### 1. Marcador de Impacto Medido
Evaluado en Claude Code headless (Opus 5.5, esfuerzo por defecto) en 39 tareas de desarrollo de software del mundo real (incorporación de funcionalidades sobre una aplicación real FastAPI + React, corrección de bugs, endurecimiento de seguridad y micro-herramientas), 5 ejecuciones cada una, comparado de forma estricta contra el agente de referencia base sin la skill de Ponytail.

```text
  Marcador de Impacto Ponytail · 39 tareas × 5 ejecuciones · Opus 5.5

  Línea base (Sin Skill)  ████████████████████  100%
  Líneas de código        █████████···········   47%   ▼ -53%
  Tokens de salida        ███████████·········   55%   ▼ -45%
  Coste total de tarea    ███████████████·····   74%   ▼ -26%
  Tiempo de reloj         ████████████········   59%   ▼ -41%
  Pruebas ocultas pasadas 97%  (Línea base: 96%)
  Tests en lógica crítica 98%  (Línea base: 68%)
```

### 2. Hallazgos Clave
1. **Menos Código es Código Más Seguro:**
   En las 6 evaluaciones dedicadas a seguridad (inyección SQL, path traversal, tokens falsificados, evasión de rate-limiting, registros CSV malformados y envenenamiento de caché), Ponytail superó el 100% de las pruebas ($30/30$). Eliminar capas superficiales innecesarias reduce drásticamente la superficie de ataque.
2. **Calidad Real sin Métricas de Vanidad:**
   Los agentes convencionales sin skill suelen generar más de 300 líneas de andamiaje y boilerplate especulativo, omitiendo pruebas para la lógica de negocio central. Ponytail entrega la implementación nativa de 10 líneas asegurando a la vez que el $98\%$ de las rutas de riesgo (parsers, transacciones de dinero, bifurcaciones de control) cuenten con un test de regresión automatizado.
3. **Preferencia en Comparación a Ciegas:**
   En evaluaciones independientes a ciegas con desarrolladores, las respuestas producidas bajo el modo Ponytail fueron preferidas por 110 frente a 67 sobre las respuestas sin Ponytail, debido a su legibilidad inmediata y ausencia de código prescindible.

### 3. La Frontera de Honestidad (*The Honesty Boundary*)
* **Prohibido inventar ahorros por repositorio:**
  Nunca le digas a un usuario: *"Ponytail te ahorró 412 líneas de código en este proyecto"*. El código que nunca se escribió jamás existió, por lo que no existe una línea base honesta para restar en un repositorio activo. *(Alineado con Anti-Slop R-17 y R-36: Cero métricas inventadas).*
* **Las métricas reales por proyecto provienen únicamente del libro de deuda:**
  La única métrica per-repo verificable y honesta es el recuento de atajos y simplificaciones deliberadas registrados mediante `/ponytail debt` (`scripts/ponytail_debt.py`).
