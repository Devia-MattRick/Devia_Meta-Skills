# Dimensión 05: Resiliencia, Manejo de Errores y Determinismo Cognitivo

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Analizar la mecánica de excepciones en tiempo de ejecución, instrumentar la captura estructurada de trazas, diseñar la reversibilidad transaccional mediante Rollback Hooks y Staging Buffers, evaluar la economía FinOps de los reintentos, tipificar los modos de falla algorítmicos del LLM e implementar el Patrón Jerárquico Agéntico.

---

## 1. Excepciones en Tiempo de Ejecución frente a Corrección Paso a Paso

La sustitución del razonamiento secuencial por la generación de scripts monolíticos altera los patrones de respuesta ante fallos en tiempo de ejecución:

- **En Tool Calling Atómico:** Si una llamada inicial arroja un código HTTP 404 o una estructura con campos nulos inesperados, la respuesta parcial se añade al contexto conversacional. El LLM razona dinámicamente en el siguiente paso para bifurcar hacia una ruta alternativa o autocorregir argumentos.
- **En Code Mode:** La interrupción del script por un fallo no controlado (como `UnhandledPromiseRejection` o `TypeError: Cannot read properties of undefined`) colapsa la ejecución si no se han implementado cláusulas de control defensivas en el código generado.

### 1.1 Telemetría del Motor de Ejecución para Autocorrección

Para otorgar observabilidad y permitir que el modelo autocorrija el script, los arneses avanzados de Code Mode implementan intercepción en el punto de fallo:

1. **Captura Estructurada de Trazas:** El runtime captura la excepción en el bucle de eventos global y genera un objeto sintético que transporta:
   - Tipo exacto de excepción (`SyntaxError`, `TypeError`, `RangeError`, `CustomApiError`).
   - Línea y columna precisas de la instrucción fallida.
   - Volcado estructurado del *stack trace*.
   - Reconstrucción cronológica de los registros emitidos a `stdout` y `stderr` antes de la interrupción.
2. **Inspección de Ámbito Local:** Determinados entornos analizan el estado de las variables en el momento del fallo mediante protocolos de depuración en proceso, informando al LLM sobre el contenido y tipo de los objetos en memoria inmediatamente previos al error.

---

## 2. Inconsistencia de Estado y Transaccionalidad Durable

En tareas que involucran mutaciones de infraestructura o transacciones críticas de negocio, el fallo a mitad de un script monolítico expone al sistema a estados corruptos o mutaciones parciales no recuperadas (por ejemplo, un débito completado en la línea 3 previo a un colapso por `TypeError` en la línea 8).

Para mitigar este riesgo, los entornos enterprise de Code Mode implementan dos salvaguardas arquitectónicas:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   MECANISMOS DE TRANSACCIONALIDAD DURABLE              │
├────────────────────────────────────────────────────────────────────────┤
│ 1. BUFFER DE INTENCIONES (Staging Context)                             │
│    Mutaciones -> stagingContext (En memoria temporal del host)         │
│    ¿Script finalizó exitosamente?                                      │
│      ├── SÍ  ──► Commit atómico a APIs externas (status: complete)    │
│      └── NO  ──► Descarte del buffer sin efectos secundarios          │
├────────────────────────────────────────────────────────────────────────┤
│ 2. ROLLBACK HOOKS (Funciones de Compensación)                          │
│    Conectores exponen revertAction() simétrica.                       │
│    Ante excepción terminal no capturada:                              │
│      └── rollback({ executionId }) ejecuta reversiones en orden       │
│          cronológico inverso.                                         │
└────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Registro de Trazas Durables y Rollback Hooks
- Los conectores que exponen métodos de modificación definen funciones simétricas de compensación (`revertAction()`).
- Al suscitarse una falla terminal en el sandbox, el arnés invoca automáticamente la instrucción `rollback({ executionId })`.
- El runtime ejecuta las funciones de compensación en **orden cronológico inverso** para revertir los efectos colaterales persistidos en los sistemas de destino.

### 2.2 Aislamiento Transaccional por Buffer de Intenciones (*Staging Context*)
- Las llamadas que ejecutan mutaciones dentro del sandbox se almacenan en un contexto de preparación temporal (`stagingContext`).
- Las llamadas a servicios externos no se confirman de forma real hasta que el script finaliza sin errores (`status: complete`).
- Permite descartar las intenciones de escritura de forma atómica en caso de excepciones intermedias.

---

## 3. FinOps y Economía de la Corrección de Errores

La corrección de errores en Code Mode impone una penalización económica que debe ponderarse con rigor matemático:
1. **Asimetría de Costos:** Los tokens de salida (*output tokens*) de un modelo cotizan generalmente entre **3 y 4 veces por encima** de los tokens de entrada (*input tokens*).
2. **Costo de Reescritura Completa:** La reescritura correctiva implica regenerar el bloque de código procedural en su totalidad (frecuentemente entre **400 y 1.000 tokens de salida** por reintento).
3. **Umbral Crítico de Rentabilidad:** Si una tarea compleja experimenta una tasa de fallos en ejecución superior al **25% – 30%**, el costo acumulado de reintentos supera los ahorros iniciales de contexto del enfoque de un solo paso.
4. **Sobrecosto en Tareas Simples ($\tau^2$-bench):** En mediciones empíricas sobre flujos de 1 o 2 pasos con respuestas cortas, Code Mode incrementa el costo total en un **8%** debido al gasto de sintaxis de salida (~2.2× tokens de salida), sin aportar mejoras en la precisión.

> **Regla de Decisión:** En tareas con alta incertidumbre de esquema o cuando el modelo exhibe tasas de fallo >25%, el razonamiento atómico incremental ofrece un mejor balance económico y de estabilidad.

---

## 4. Modos de Falla Deterministas en la Síntesis de Código

A pesar de sus ventajas computacionales, delegar la lógica procedural a bloques de código generados por un transformador introduce modos de falla deterministas característicos:

### 4.1 Paginación por Cursores y Bucles Infinitos
- **Falla Típica:** Los modelos fallan recurrentemente al modelar bucles `while` dependientes de cursores opacos devueltos por APIs paginadas.
- **Patrón Erróneo:** Omitir la actualización de la variable de control (`cursor = res.next_cursor`) o no prever condiciones de parada cuando `has_more` es falso.
- **Consecuencia:** Atrapa la ejecución en bucles infinitos que agotan el tiempo límite de CPU (*timeout*) o saturan los límites de tasa (*rate limits*) de los endpoints externos.

### 4.2 Concurrencia Ingenua y Saturación de Conexiones
- **Falla Típica:** Al optimizar la latencia, los modelos suelen recurrir a construcciones como `await Promise.all(records.map(fetchDetail))` sin limitadores de concurrencia.
- **Consecuencia:** Ante arrays con miles de elementos, este patrón desata miles de peticiones TCP simultáneas en microsegundos, saturando el pool de conexiones del host anfitrión y provocando bloqueos masivos por parte de balanceadores de carga y Web Application Firewalls (WAF) externos vía códigos **HTTP 429 Too Many Requests**.
- **Solución Obligatoria:** Envolver las llamadas concurrentes con limitadores de ventana deslizante (chunks o p-limit).

### 4.3 Pérdida de Precisión Aritmética
- **Falla Típica:** En cálculos financieros o transacciones de alta precisión, el código generado en JavaScript procesa valores monetarios utilizando tipos de coma flotante de doble precisión (`Number`, IEEE 754).
- **Consecuencia:** Induce errores de redondeo acumulativos inadvertidos (por ejemplo, `0.1 + 0.2 !== 0.3`).
- **Solución Obligatoria:** Utilizar aritmética entera de punto fijo en centavos o tipos de precisión arbitraria (`BigInt`).

---

## 5. Cognición Semántica vs. Determinismo: Patrón Jerárquico Agéntico

Existen dominios donde los datos no pueden procesarse mediante algoritmos convencionales y requieren forzosamente el paso de la información a través del espacio latente de la red neuronal:

| Dimensión | Lógica Determinista (Código en Sandbox) | Cognición Semántica (Espacio Latente LLM) |
|:---|:---|:---|
| **Evaluación Cualitativa** | Inviable (Regex y matching léxico devuelven falsos positivos). | Óptima (discernir riesgo reputacional, urgencia velada o sentimiento). |
| **Inspección Multimodal** | Inviable (el sandbox no procesa tensores de visión nativos). | Óptima (análisis de documentos escaneados, capturas de pantalla, diagramas). |
| **Clasificación Ontológica** | Rígida (falla ante variaciones léxicas sin normalizar). | Óptima (mapeo semántico difuso entre terminologías heterogéneas). |

### 5.1 Implementación del Patrón Jerárquico Agéntico

En flujos híbridos, la arquitectura debe desacoplar la ingesta masiva del juicio semántico:

```typescript
// Script ejecutado en el sandbox (V8 Isolate) bajo el Patrón Jerárquico Agéntico
const tickets = await zendeskConnector.getRecentTickets({ status: "open", limit: 500 });

// 1. Filtrado determinista primario en Sandbox (elimina el 95% del volumen)
const candidateTickets = tickets.filter(t => t.priority === "high" && t.responsesCount > 3);

// 2. Invocación recursiva a modelo condensado para juicio semántico
const analyzedTickets = [];
for (const ticket of candidateTickets) {
  // Llamada RPC interna hacia un modelo rápido (ej. Haiku / Flash) dentro del sandbox
  const semanticEval = await ai.classify({
    text: ticket.latestCustomerComment,
    instruction: "Determina si el cliente amenaza con cancelar el contrato (churn risk: boolean)"
  });

  if (semanticEval.isChurnRisk) {
    analyzedTickets.push({ id: ticket.id, reason: semanticEval.reason });
  }
}

// 3. Salida consolidada: solo 2 tickets con riesgo real ingresan al LLM orquestador
console.log(JSON.stringify(analyzedTickets));
```

El script en Code Mode ejecuta la ingesta masiva y el filtrado determinista primario en el sandbox, y expone dentro del mismo entorno llamadas RPC recursivas hacia modelos de lenguaje condensados (`await ai.classify(chunk)`), delegando únicamente el núcleo semántico al transformador antes de continuar la orquestación programática.
