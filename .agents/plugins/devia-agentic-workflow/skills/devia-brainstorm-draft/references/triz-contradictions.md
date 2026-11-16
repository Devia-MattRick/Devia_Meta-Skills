# Resolución de Contradicciones Técnicas con TRIZ

En ingeniería de software convencional, ante dos requisitos en conflicto (ej. rendimiento vs. seguridad, flexibilidad vs. simplicidad), la mayoría de los desarrolladores cae en un **compromiso mediocre** (sacrificar la mitad de cada uno).

El enfoque **TRIZ (Teoría de Resolución de Problemas Inventivos)** prohíbe los compromisos mediocres y busca **invertir la contradicción** para obtener lo mejor de ambos mundos.

---

## Los 10 Principios TRIZ Adaptados a Software

### 1. Segmentación (Principio 1)
- **Problema:** Un componente monolítico se vuelve lento o inmanejable al crecer.
- **Resolución TRIZ:** Dividir el objeto en partes independientes. Modularizar en componentes desacoplados, micro-funciones puras o particionar estructuras en memoria.

### 2. Extracción / Separación (Principio 2)
- **Problema:** Una parte crítica de la lógica genera efectos colaterales o bloquea el hilo principal.
- **Resolución TRIZ:** Aislar la propiedad o función conflictiva (ej. delegar tareas intensivas a un worker secundario, separar comandos de consultas en CQRS).

### 3. Calidad Local (Principio 3)
- **Problema:** Aplicar una regla homogénea a todo el sistema degrada partes críticas.
- **Resolución TRIZ:** Cambiar de estructura uniforme a no-uniforme; optimizar exclusivamente el *hot-path* crítico dejando el resto con abstracciones simples.

### 4. Asimetría (Principio 4)
- **Problema:** La sincronía simétrica fuerza esperas innecesarias o cuellos de botella.
- **Resolución TRIZ:** Diseñar interfaces asimétricas (ej. lecturas en memoria cacheada en $O(1)$ vs escrituras en cola asíncrona persistente).

### 5. Combinación / Integración (Principio 5)
- **Problema:** Demasiados saltos de red o lecturas a disco fragmentadas.
- **Resolución TRIZ:** Agrupar operaciones idénticas o contiguas en lotes (*batching*, *vectorization* o un solo recorrido de memoria).

### 6. Universalidad / Multifuncionalidad (Principio 6)
- **Problema:** Proliferación de adaptadores y clases accesorias para cada caso particular.
- **Resolución TRIZ:** Diseñar la estructura para que cumpla múltiples roles sin inflar el código (ej. contratos tipados que validan en compilación y tiempo de ejecución simultáneamente).

### 7. Acción Previa / Precarga (Principio 10)
- **Problema:** Latencia perceptible en el momento de uso del usuario.
- **Resolución TRIZ:** Computar de antemano lo que es predecible; pre-cargar datos en segundo plano antes de la solicitud.

### 8. Compensación / Inversión (Principio 13)
- **Problema:** La ruta directa está saturada o bloqueada por dependencias complejas.
- **Resolución TRIZ:** Invertir la acción; en vez de que el cliente pregunte repetitivamente (*polling*), hacer que el servidor notifique reactivamente (*reactive streams*, eventos).

### 9. Mediador / Intermediario (Principio 24)
- **Problema:** Dos módulos no pueden comunicarse sin acoplamiento estrecho.
- **Resolución TRIZ:** Introducir un intermediario ligero o un bus de eventos efímero que se destruya tras la comunicación.

### 10. Copia Barata / Virtualización (Principio 27)
- **Problema:** Manipular el objeto real es costoso, lento o riesgoso.
- **Resolución TRIZ:** Operar sobre una representación virtual ligera (ej. AST virtual, sombra en memoria, dry-run o vistas de solo lectura).

---

## Cómo Completar la Sección TRIZ en el Brief
1. **Identificar la Tensión:** ¿Qué parámetro empeora si intentamos mejorar el parámetro objetivo?
2. **Seleccionar el Principio:** ¿Cuál de los 10 patrones invierte la tensión?
3. **Describir la Solución:** ¿Cómo implementamos la inversión en el código concreto?
