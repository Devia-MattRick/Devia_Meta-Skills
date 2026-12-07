# Anti-Slop: Protocolos de Revisión de Código, Auditoría de Repositorio y Deuda Técnica

> Especificación autoritativa para revisión rigurosa de diffs/PRs (`/ponytail review`), auditoría integral de código base (`/ponytail audit`) y libro mayor de deuda técnica (`/ponytail debt`).
> Parte del Sistema Definitivo Anti-Slop (migrado íntegramente desde `ponytail-practices`, absorbiendo `ponytail-review`, `ponytail-audit` y la heurística de mapeo rápido de `ponytail-map.js`).

---

## 1. Principios Fundamentales de Inspección

1. **Regla del Caso Concreto (*Sin caso concreto, no hay hallazgo*):**
   Cada hallazgo DEBE estar respaldado por un escenario exacto, tangible y reproducible: *"La entrada X o la condición Y genera el resultado erróneo Z"*. Las preferencias estilísticas ("considera usar X"), el gusto personal o las preocupaciones hipotéticas sin impacto demostrable están estrictamente prohibidas.
2. **Orden Estricto de Prioridad:**
   1. **Corrección (Bugs):** Lo que falla, arroja resultados erróneos o se cae.
   2. **Seguridad y Pérdida de Datos:** Brechas, inyecciones, secretos, pérdida o corrupción silenciosa de transacciones.
   3. **Escala y Concurrencia:** Lo que explota o se degrada bajo la carga real esperada.
   4. **Tests Faltantes:** Lógica no trivial con riesgo desprotegida (ramas, parsers, dinero, seguridad, escrituras).
   5. **Rendimiento:** Ralentizaciones perceptibles en bucles críticos o cuellos de botella reales de E/S.
   6. **Lean (Eliminación de Bloat):** Código que no debería existir, duplicaciones o sobreingeniería.
3. **Trazar Más Allá del Diff:**
   Un cambio puede romper código que no tocó directamente. Si cambian firmas, tipos, valores de retorno o comportamientos de funciones compartidas, siempre haz `grep` de todos los llamadores (*callers*) en todo el repositorio.
4. **Atajos Conscientes y Legítimos:**
   Cualquier simplificación marcada explícitamente con `shortcut: <techo>, <disparador>` (o `atajo:` / `ponytail:`) es una decisión consciente de ingeniería, NO un hallazgo, a menos que la carga actual esperada ya haya superado ese límite operativo.
5. **Mapeo Previo de Código Compartido (*Codebase Map*):**
   Antes de sugerir un nuevo helper o auditar, mapea las utilidades existentes (`utils`, `helpers`, `lib`, `common`, `services`, `components`, `hooks`, `core`). La regla de "reutilizar antes de escribir" no debe costar tiempo de búsqueda repetida.

---

## 2. Las 6 Dimensiones de Inspección de Ingeniería

### 1. Bug (Corrección)
* Resultados erróneos, caídas, excepciones no controladas.
* Casos límite no manejados: entrada vacía, nula/undefined, cero, números negativos, redondeos, último elemento, desbordamiento off-by-one.
* Errores de zona horaria (ej. tomar fecha del reloj del servidor en UTC en vez de la zona horaria del negocio/usuario).
* Llamadores que esperan un contrato o tipo distinto al que la función devuelve.
* La misma regla de negocio aplicada de forma incoherente o divergente en dos partes distintas.

### 2. Riesgo (Seguridad y Pérdida de Datos)
* Vulnerabilidades de inyección (SQL, shell, comandos de SO, path traversal, inyección de plantillas, XSS).
* Secretos hardcodeados o generadores pseudoaleatorios no criptográficos para tokens y claves.
* Falta de validación estricta en los límites de confianza (entradas del usuario, payloads de webhooks, archivos).
* Errores silenciados (`except: pass`, `catch (e) {}`), escrituras en orden erróneo sin atomicidad ni transacciones de base de datos.

### 3. Escala y Concurrencia
* Condiciones de carrera de verificación y escritura (*check-then-write* / TOCTOU).
* Tareas duplicadas ejecutadas simultáneamente por múltiples procesos o instancias.
* Fugas de memoria: listas, sets o cachés en memoria que solo crecen sin política de desalojo (LRU/TTL).
* Consultas a base de datos dentro de bucles (patrón N+1).
* Complejidad $O(n^2)$ o superior sobre colecciones de tamaño no acotado.
* Estado mutable en memoria de proceso que asume una sola instancia en entornos multi-proceso o serverless.

### 4. Tests Faltantes
* Cualquier lógica no trivial nueva o modificada (una bifurcación condicional, un parser, lógica financiera/dinero, compuertas de seguridad, escrituras a disco/BD o corrección de bugs) que carezca de un test que falle cuando se rompa.
* *Objetivo:* Un buen test enfocado en la lógica crítica; no métricas vanas de cobertura porcentual.

### 5. Velocidad (Rendimiento)
* Ralentizaciones de gran impacto que degradan la experiencia de usuario o la latencia de APIs.
* Operaciones de E/S síncronas o serialización/parseo de JSON repetitivo dentro de bucles calientes.
* *Nota:* Las mejoras menores en bucles secundarios son solo sugerencias; las ralentizaciones macro son problemas.

### 6. Lean (Anti-Sobreingeniería y Eliminación)
* **Borrar:** Código muerto, parámetros sin uso, opciones, flags y configuraciones especulativas.
* **Reutilizar:** Helpers duplicados cuando el repositorio ya dispone de uno equivalente (indicar la ruta).
* **Nativo / Librería Estándar:** Paquetes externos que resuelven lo que la plataforma o el runtime ya solucionan de fábrica con primitivas limpias.
* **YAGNI:** Interfaces con una sola implementación, fábricas para un único producto, clases wrapper que solo hacen de pasamanos.
* **Fusionar:** Casi-copias que divergen con el tiempo y deben evolucionar juntas.
* **Dividir:** Funciones o clases que mezclan responsabilidades no relacionadas haciéndolas difíciles de leer o probar. Dividir siempre por responsabilidad de negocio, jamás por conteo arbitrario de líneas ni creando micro-helpers que solo existen para acortar una función.

---

## 3. Protocolo para Revisión de Cambios y PRs (`/ponytail review`)

Ejecuta una revisión rigurosa de calidad técnica como el senior dev al que llamarán cuando algo falle en producción.

### Alcance de la Revisión
* Revisa el objetivo indicado por el usuario: cambios sin commitear (`uncommitted`), en área de preparación (`staged`), una rama (`branch`), un enlace a PR, o archivos concretos.
* **Si no se indica nada:** Revisa los cambios no commiteados (`git diff`), o el último commit (`git show HEAD`) si el árbol de trabajo está limpio.
* **Paso indispensable:** Lee el diff y de inmediato el código que este toca: llamadores de cada función modificada, funciones que invoca, tests existentes y documentación/README. Declara la carga esperada asumida (script de un solo usuario vs sistema concurrente).

### Formato de Salida para `/ponytail review`
1. Comienza con `Qué hace este cambio:` en 2 o 3 oraciones sencillas y la carga asumida.
2. Lista de hallazgos agrupados en tres categorías (omite categorías vacías), numerados correlativamente:
   * **Hay que arreglarlo:** Bug, brecha de seguridad, pérdida de datos, ruptura bajo la carga esperada.
   * **Conviene arreglarlo:** Lógica arriesgada sin test, lentitud real, duplicación, funciones con mezcla de responsabilidades, código innecesario.
   * **Estaría bien:** Pequeñas optimizaciones de velocidad, sintaxis más concisa e idiomática.
3. Cada hallazgo debe tener estrictamente las 4 partes (1–2 oraciones directas cada una):
   ```markdown
   <Número>. **<Título descriptivo del problema>** (`<ruta/al/archivo>:<líneas>`)
      - **Qué es esto:** Qué hace este código en lenguaje sencillo.
      - **Problema:** El escenario concreto donde falla y su consecuencia técnica.
      - **Arreglo:** La solución completa más pequeña posible (priorizar arreglos que borran código).
      - **Si no se arregla:** Qué impacto real sufrirá producción, el usuario o el negocio.
   ```
4. Cierre obligatorio:
   * `Veredicto: Listo para producción.` o `Veredicto: Arreglar 1 y 3 primero.`
   * `Lean: -<N> líneas posibles.` (cuando existan hallazgos de reducción).
   * `No comprobado:` Una línea explícita indicando qué partes relevantes no se pudieron verificar.
5. **Si todo está limpio:**
   * `Qué hace este cambio:` (2–3 oraciones).
   * `Todo correcto. Listo para producción.`
   * Una línea detallando qué se comprobó (llamadores, tests, seguridad).
   * Modifica cero código.

---

## 4. Protocolo para Auditoría de Repositorio Completo (`/ponytail audit`)

Audita el repositorio completo o la carpeta solicitada sin modificar código.

### Alcance de la Auditoría
* Audita la carpeta, módulo o paquete indicado por el usuario. Si no especifica ninguno: el repositorio completo.
* Mapea primero: README, configuración de despliegue/build, dependencias, puntos de entrada (main, rutas, controladores, jobs, comandos CLI) y tests.
* Deduce y declara la carga esperada: uso local monousuario vs muchos usuarios y procesos concurrentes.
* Traza los flujos principales de extremo a extremo: entrada de datos, almacenamiento persistente, salida de datos. Profundiza en rutas de alto impacto: dinero, autenticación, escritura de datos y procesos en background.
* En repositorios grandes: profundiza donde un error cueste más dinero o tiempo de parada; declara qué carpetas no se inspeccionaron.

### Formato de Salida para `/ponytail audit`
1. Comienza con `Qué hace este repositorio:` en 2 o 3 oraciones y la carga asumida.
2. Hallazgos numerados a través de los tres grupos (*Hay que arreglarlo*, *Conviene arreglarlo*, *Estaría bien*).
3. **Límite estricto:** Máximo 20 hallazgos en total. Si quedaron fuera hallazgos menores, indica explícitamente cuántos se omitieron.
4. Cada hallazgo con sus 4 partes obligatorias (*Qué es esto*, *Problema*, *Arreglo*, *Si no se arregla*).
5. Cierre obligatorio:
   * `Veredicto:` Una sola línea evaluando si el repositorio es saludable o señalando qué corregir primero.
   * `Lean: -<N> líneas, -<M> dependencias posibles.` (si aplican hallazgos lean).
   * `No comprobado:` Las secciones del repositorio que no se leyeron o que no pudieron ejecutarse.
6. **Si el repositorio está impecable:**
   * `Qué hace este repositorio:` (2–3 oraciones).
   * `Saludable. Nada que arreglar.`
   * Una línea con lo que fue comprobado.
   * Modifica cero código; es un reporte solicitado de solo lectura.

> **Enrutamiento Dual de Auditoría:** Este protocolo rige las auditorías y revisiones de **código, diffs, PRs y repositorios** (`CODE REVIEW` / `CODE AUDIT`). Para auditorías visuales y de flujos de interfaz aplica `AUDIT UI` (scoring 0–24 en 6 dimensiones UX en `anti-slop/visits/`). En auditorías FullStack se ejecutan ambos protocolos en secciones separadas.

---

## 5. Libro Mayor de Deuda Técnica (`/ponytail debt`)

Rastrea comentarios de atajo intencionales (`shortcut:`, `atajo:`, `ponytail:` o palabras clave personalizadas como `TODO`) en todo el repositorio para mantener trazabilidad honesta de simplificaciones deliberadas.

### Convención de Marcadores
```ts
// shortcut: <techo operativo>, <disparador de actualización>
// atajo: <techo operativo>, <disparador de actualización>
```
* **Techo operativo (`ceiling`):** Hasta qué volumen, carga o condición es válida la simplificación.
* **Disparador de actualización (`upgrade trigger`):** Qué señal objetiva obliga a reemplazar el atajo por una solución de mayor escala.
* **Alerta de degradación silenciosa (`sin-disparador`):** Todo marcador sin disparador explícito (o con valores vagos como `none`, `ninguno`, `tbd`, `todo`, `later`, `despues`, `más adelante`) se marca automáticamente con `[RIESGO: sin-disparador]`.

### Ejecución vía Script Autónomo (`scripts/ponytail_debt.py`)
Escáner CLI en Python 3 estándar con cero dependencias externas (usa `git grep` prioritariamente con fallback recursivo respetando carpetas ignoradas y extensiones binarias):

```bash
# Salida en texto plano agrupado por archivo
python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py

# Exportar libro mayor directamente a tabla Markdown
python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --out PONYTAIL-DEBT.md

# Escanear directorio específico en formato JSON estructurado
python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --dir src/ --json

# Buscar un marcador personalizado (ej. TODO)
python .agents/skills/anti-slop-practices/scripts/ponytail_debt.py --marker TODO
```
