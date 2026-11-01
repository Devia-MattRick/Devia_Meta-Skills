# Patrones y Antipatrones Anti-Sobreingeniería de Ponytail

Guía de referencia canónica con soluciones de ingeniería estándar que reemplazan dependencias pesadas, wrappers complejos y arquitecturas multifichero con primitivas limpias de la plataforma y del runtime.

---

## 1. Diálogos Modales y Confirmaciones

* **Antipatrón:** Instalar `@radix-ui/react-dialog`, `react-modal` o construir wrappers con portales, overlays y escuchadores de teclado manuales (80-120 líneas).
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

---

## 2. Debounce de Entradas de Usuario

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

---

## 3. Clonación Profunda de Objetos

* **Antipatrón:** Importar `lodash.clonedeep` o escribir complejas funciones recursivas de copiado.
* **Solución Ponytail:** La función global nativa `structuredClone()`, estándar en todos los navegadores modernos y Node.js $\ge 17$.
* **Código:**
```javascript
const copia = structuredClone(estadoOriginal);
```

---

## 4. Agrupación de Colecciones por Clave

* **Antipatrón:** Escribir acumuladores `reduce` manuales o importar `lodash.groupBy`.
* **Solución Ponytail:** `Object.groupBy()` o `Map.groupBy()` nativo (ECMAScript 2024 / Node $\ge 21$).
* **Código:**
```javascript
const inventarioPorDepartamento = Object.groupBy(productos, item => item.departamento);
```

---

## 5. Scroll Infinito y Visibilidad en Viewport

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

---

## 6. Formateo de Números y Monedas

* **Antipatrón:** Instalar librerías como `numeral.js` o escribir bucles regex para formatear separadores de miles y decimales.
* **Solución Ponytail:** `Intl.NumberFormat` nativo del motor de JavaScript.
* **Código:**
```javascript
const formatearUSD = new Intl.NumberFormat('es-US', { style: 'currency', currency: 'USD' }).format;
console.log(formatearUSD(1250000.5)); // "$1,250,000.50"
```

---

## 7. Parseo y Serialización de Query Strings en URLs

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

---

## 8. Limitador de Peticiones en Memoria (Rate Limiting)

* **Antipatrón:** Añadir Redis, colas distribuidas o middlewares pesados de token bucket para scripts o servicios de un solo proceso.
* **Solución Ponytail:** Un `Map` en memoria con marcas de tiempo o contadores deslizantes.
* **Código:**
```javascript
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

---

## 9. Temporizador de Cuenta Regresiva en React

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

---

## 10. Suma de Columnas en CSVs Gigantes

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

---

## 11. Validación de Correo Electrónico

* **Antipatrón:** Expresiones regulares de 200 líneas (RFC 5322) o importar librerías completas de validación para el frontend cuando el backend es la autoridad definitiva.
* **Solución Ponytail:** En el navegador: `<input type="email">` nativo con `checkValidity()`. En backend: comprobar arroba con caracteres a los lados y delegar la certeza real al envío del enlace de confirmación.
* **Código:**
```javascript
const isValidEmailFormat = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());
```
