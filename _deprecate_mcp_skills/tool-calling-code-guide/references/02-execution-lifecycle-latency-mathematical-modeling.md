# Dimensión 02: Ciclo de Vida de Ejecución, Latencia y Modelado Matemático

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Formalizar analíticamente las diferencias de rendimiento, latencia de red y consumo de tokens entre el bucle ReAct atómico y Code Mode, modelar matemáticamente la complejidad cuadrática vs. constante, documentar benchmarks de la industria (Anthropic y Cloudflare) y detallar el procesamiento de cargas útiles masivas en memoria heap.

---

## 1. Topología de Red y Mecánica de Roundtrips

Para evaluar analíticamente el comportamiento en tiempo de ejecución, se examina una secuencia operativa representativa de 4 pasos secuenciales interdependientes:

1. **`search_customer`:** Búsqueda inicial de cliente por nombre o razón social.
2. **`get_transactions`:** Obtención del historial de transacciones vinculadas al identificador devuelto.
3. **`calculate_risk`:** Evaluación algorítmica de riesgo crediticio sobre transacciones anómalas.
4. **`post_summary`:** Publicación del resumen ejecutivo en el sistema de registro empresarial.

### 1.1 Topología del Bucle ReAct Atómico Tradicional

En el paradigma atómico tradicional estructurado como bucle ReAct (*Reasoning and Acting*), cada invocación técnica requiere una ronda completa e independiente de inferencia autorregresiva:

```
[Usuario] ──(1) Prompt Inicial──► [LLM]
                                   │
                                   ▼ Emite tool_call (JSON)
[Host] ◄────(2) WAN Roundtrip──────┘
  │
  ├─► Ejecuta search_customer() vía WAN
  │
  └─► Concatena tool_result al contexto
                                   │
                                   ▼ Re-inferencia (Paso 2)
[LLM] ◄─────(3) WAN Roundtrip──────┘
  │
  ▼ Emite tool_call: get_transactions()
... (Se repite el ciclo para calculate_risk y post_summary)
```

Cada etapa acumula:
- Latencia de transporte sobre la red WAN entre el host y la API del proveedor LLM ($2 \cdot t_{\text{WAN\_LLM}}$).
- Tiempo de espera hasta el primer token en la red neuronal ($t_{\text{TTFT}}$).
- Tiempo de decodificación autorregresiva de la respuesta ($t_{\text{decode}}$).
- Latencia de transporte y ejecución de la API externa ($2 \cdot t_{\text{WAN\_Tool}} + t_{\text{tool\_exec}}$).

### 1.2 Topología Unificada en Code Mode

Bajo Code Mode, la interacción se consolida en una única transacción de generación de código:

```
[Usuario] ──(1) Prompt Inicial──► [LLM]
                                   │
                                   ▼ Genera script procedural único
[Sandbox Isolate] ◄──(2) Código────┘
  │
  ├── 1. search_customer()      ┐
  ├── 2. get_transactions()     ├─ Resueltas en LAN troncal / memoria compartida
  ├── 3. calculate_risk()       │  (t_LAN_Tool < 2 ms por llamada)
  └── 4. post_summary()         ┘
  │
  ▼ Salida consolidada filtrada (stdout / JSON)
[LLM] ◄─────(3) Respuesta Final───┘ (Deducción semántica final)
```

La ejecución se delega a un sandbox (V8 Isolate o Wasm) ubicado en la misma infraestructura troncal o centro de datos donde residen los servidores MCP o adaptadores de red. El intercambio de datos intermedio transita a velocidades nativas de memoria compartida o red LAN ($t_{\text{LAN\_Tool}} < 2\text{ ms}$).

---

## 2. Modelado Matemático de Complejidad

### 2.1 Bucle ReAct Atómico: Complejidad Cuadrática $O(N^2)$ en Tokens

Para una tarea descompuesta en $N$ pasos secuenciales, el total acumulado de tokens de entrada procesados por la infraestructura del transformador ($T_{\text{in}}^{\text{total}}$) escala con complejidad cuadrática respecto al número de turnos de razonamiento:

$$T_{\text{in}}^{\text{total}} = N \cdot (T_{\text{system}} + T_{\text{tools}}) + \sum_{k=1}^{N} \sum_{i=1}^{k} \left( T_{\text{user}, i} + T_{\text{thought}, i} + T_{\text{action}, i} + T_{\text{obs}, i} \right)$$

Donde:
- $T_{\text{system}}$: Tokens del prompt de sistema.
- $T_{\text{tools}}$: Tokens de la definición de esquemas de herramientas en el contexto.
- $T_{\text{obs}, i}$: Tokens devueltos por la observación de la API en el paso $i$.

> **Efecto de Amplificación:** Si una sola llamada intermedia ($i = 2$) arroja una lista densa de transacciones equivalente a 6.000 tokens, dicha carga completa se reinyecta de forma redundante en los pasos $k = 2, 3, 4, \dots, N$. Esto satura el mecanismo de atención y consume masivamente memoria en el caché de claves y valores (KV-Cache).

### 2.2 Latencia Sistémica Acumulada en ReAct ($L_{\text{ReAct}}$)

La latencia total del ciclo ReAct es la suma acumulativa de los tiempos de transmisión hacia el LLM, el prellenado de contexto, la decodificación y la ejecución de herramientas sobre redes WAN:

$$L_{\text{ReAct}} = \sum_{k=1}^{N} \left( 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P_k) + t_{\text{decode}}(A_k) + 2 \cdot t_{\text{WAN\_Tool}} + t_{\text{tool\_exec}, k} \right)$$

En una secuencia típica de 4 etapas, la acumulación de 4 roundtrips WAN contra el motor de inferencia eleva la latencia agregada habitualmente entre **10.000 ms y 18.000 ms**.

### 2.3 Colapso a Complejidad Constante $O(1)$ en Code Mode

Bajo Code Mode:
- El modelo realiza **1 solo roundtrip WAN al LLM** (o excepcionalmente 2 si requiere una búsqueda inicial de esquemas).
- Las observaciones intermedias ($T_{\text{obs}, i}$) residen exclusivamente en la memoria RAM del sandbox y **nunca entran en la ventana de inferencia del LLM**.
- La complejidad atencional respecto al volumen de las observaciones intermedias colapsa a **$O(1)$**.
- La latencia total del sistema se reduce a:

$$L_{\text{CodeMode}} = 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P) + t_{\text{decode}}(C) + \sum_{k=1}^{N} \left( t_{\text{LAN\_Tool}, k} + t_{\text{exec}, k} \right) + t_{\text{eval\_final}}$$

Donde $\sum t_{\text{LAN\_Tool}, k}$ opera en rangos de sub-milisegundos a milisegundos bajos, situando la latencia E2E típica entre **1.800 ms y 3.500 ms**.

---

## 3. Matriz Comparativa de Rendimiento

| Métrica de Rendimiento | Bucles ReAct Atómicos Tradicionales | Code Mode (Programmatic Execution) | Beneficio Observado |
|:---|:---|:---|:---|
| **Roundtrips WAN al LLM** | $N$ viajes (4 en el escenario de referencia) | 1 solo viaje (excepcionalmente 2 con discovery) | **Reducción de hasta un 75%** |
| **Crecimiento de Contexto** | Acumulación acumulativa cuadrática $O(N^2)$ | Lineal plano $O(1)$ sobre datos intermedios | Eliminación radical del context bloat |
| **Latencia I/O Inter-Herramienta** | Sujeta a velocidad WAN del ciclo de inferencia | Sub-milisegundo a nivel de red troncal / IPC | Disminución de 10x a 50x en I/O |
| **Latencia Total Extremo a Extremo** | 10.000 ms – 18.000 ms | 1.800 ms – 3.500 ms | **Reducción neta de latencia de 65% a 80%** |
| **Huella Estática de Catálogo** | Lineal $O(M)$ (1.17M tokens para 2.500 tools) | Constante (~1.000 tokens en Search & Execute) | **Ahorro de 99,9% en prefill** |

---

## 4. Evidencia Empírica y Benchmarks de la Industria

### 4.1 Mediciones de Anthropic (Programmatic Tool Calling)

Las evaluaciones empíricas publicadas por Anthropic en sus investigaciones formales demuestran:
- **Consumo Total de Tokens en Tareas Analíticas Complejas:** Reducción de 43.588 tokens a 27.297 tokens, certificando un **ahorro neto del 37%** sobre el ciclo de vida completo de la tarea.
- **Sobrecarga de Contexto en Secuencias Extensas:** En cadenas compuestas por múltiples herramientas encadenadas, el ahorro en sobrecarga acumulada de contexto alcanzó el **98,7%**.
- **Precisión en Benchmark GIA (*General Intelligence Agent*):** Incremento de la precisión resolutiva de **46,5% a 51,2%**.
- **Precisión en Modelos de Frontera (Claude Opus 4):** Aumento del **49% al 74%** en tasa de acierto, atribuible directamente a la supresión de alucinaciones y errores sintácticos en la transferencia manual de variables entre llamadas intermedias.

### 4.2 Mediciones de Cloudflare (Catálogo Hiper-Escalado)

Cloudflare documentó el impacto de migrar su catálogo institucional de más de 2.500 endpoints de API:
- **Formato MCP Declarativo Tradicional:** 1.170.000 tokens únicamente para serializar las herramientas en el prompt.
- **Formato Code Mode (Search and Execute):** Reducción a **~1.000 tokens** constantes para las primitivas `search` y `execute`.
- **Resultado:** **Decremento del 99,9%** en la huella de inicialización de contexto.

---

## 5. Procesamiento de Cargas Útiles Masivas y Filtrado en Heap de Memoria

El retorno de respuestas de gran volumen desde APIs externas (por ejemplo, volcados JSON de 20 MB con 15.000 registros provenientes de transacciones financieras, sistemas ERP o logs de infraestructura) ilustra la divergencia operativa entre ambos paradigmas:

### 5.1 Colapso en el Tool Calling Tradicional
1. La API externa devuelve 20 MB de datos JSON.
2. El arnés tradicional carece de criterio para filtrar los datos antes de alimentar al modelo; la respuesta completa se convierte en texto y se inyecta en el prompt.
3. 20 MB equivalen a aproximadamente **5.000.000 de tokens BPE**.
4. Detona excepciones fatales inmediatas de tipo `context_length_exceeded`.
5. Incluso si la ventana del modelo admitiera 5M de tokens, la dilución de la atención en el transformador impide correlacionar atributos específicos con fiabilidad matemática.

### 5.2 Aislamiento y Filtrado en Memoria Heap en Code Mode
1. La respuesta de 20 MB es transferida desde la API externa directamente a la memoria heap del sandbox de ejecución (típicamente dimensionada entre **128 MB y 512 MB de RAM**).
2. El volumen masivo reside en el heap como una estructura de datos nativa en tiempo de ejecución (un array de objetos en JavaScript) sin interactuar con el modelo de lenguaje.
3. El agente escribe sentencias nativas del compilador (`filter`, `slice`, `reduce`, `map`) para aislar los elementos requeridos:

```typescript
// Script ejecutado en el sandbox (V8 Isolate)
const rawTransactions = await erpConnector.fetchAuditLogs({ period: "Q3-2026" }); // 20 MB en Heap

// Filtrado determinista en memoria
const anomalies = rawTransactions
  .filter((tx: Transaction) => Math.abs(tx.credit - tx.debit) > 0.01)
  .slice(0, 5)
  .map((tx: Transaction) => ({ id: tx.id, diff: tx.credit - tx.debit, account: tx.accountId }));

console.log(JSON.stringify(anomalies)); // Retorna ~180 tokens al LLM
```

4. El sandbox serializa y devuelve al contexto del LLM únicamente el subconjunto destilado (**~180 tokens**).
5. Las **14.995 filas restantes y los 19,9 MB de datos accesorios son liberados por el Garbage Collector (GC)** del runtime sin haber consumido presupuesto de tokens ni degradado la atención de la red neuronal.
