# Ejemplos Supervivientes: Casos Antes y Después de Ponytail

Comparativas lado a lado tomadas de ejecuciones reales del benchmark, mostrando cómo Ponytail resuelve tareas complejas con soluciones nativas de la plataforma en pocas líneas, erradicando paquetes inflados y sobreingeniería.

---

## 1. Selector de Fechas (Date Picker)
* **Tarea:** "Añade un selector de fecha en el frontend".
* **Sin Ponytail (335 líneas):** Instalación de librerías de terceros (`react-datepicker`, calendarios manuales con múltiples componentes, overlays, navegación de meses y estilos CSS pesados).
* **Con Ponytail (10 líneas):** Reutiliza el componente `Input` existente del repositorio pasándole `type="date"`. El navegador provee el calendario nativo completo, accesible y localizado automáticamente.

---

## 2. Diálogo Modal de Confirmación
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

---

## 3. Función Debounce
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

---

## 4. Suma de Columna en CSV Grande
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

---

## 5. Temporizador de Cuenta Regresiva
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

---

## 6. Limitador de Peticiones (Rate Limiter)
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
