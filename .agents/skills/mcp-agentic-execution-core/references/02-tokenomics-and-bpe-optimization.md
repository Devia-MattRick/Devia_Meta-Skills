# Dimensión 02: Tokenomics, Modelado Matemático y Optimización BPE (TOON v1.1)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core`.  
> **Propósito:** Formalizar analíticamente las ecuaciones de complejidad atencional ($O(N^2)$ en ReAct vs. $O(1)$ en Code Mode), documentar los benchmarks de BPE (`cl100k_base` y `o200k_base`), definir la especificación formal del formato **TOON v1.1** y cuantificar el retorno de inversión y latencia extremo a extremo.

---

## 1. Formalización Matemática: Complejidad Cuadrática vs. Constante

### 1.1 Bucle ReAct Atómico: Crecimiento Cuadrático $O(N^2)$

Para una tarea descompuesta en $N$ pasos secuenciales interdependientes, la cantidad acumulada de tokens de entrada procesados por la infraestructura autorregresiva escala de forma cuadrática:

$$T_{\text{in}}^{\text{total}} = N \cdot (T_{\text{system}} + T_{\text{tools}}) + \sum_{k=1}^{N} \sum_{i=1}^{k} \left( T_{\text{user}, i} + T_{\text{thought}, i} + T_{\text{action}, i} + T_{\text{obs}, i} \right)$$

* **Efecto de Amplificación:** Si en el paso $i = 2$ una herramienta retorna una tabla con 5.000 tokens de observaciones ($T_{\text{obs}, 2}$), esa carga idéntica se reinyecta en todos los pasos subsiguientes $k = 2, 3, \dots, N$.
* **Latencia Agregada:** Al inducir $N$ viajes WAN completos hacia el motor de inferencia:

$$L_{\text{ReAct}} = \sum_{k=1}^{N} \left( 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P_k) + t_{\text{decode}}(A_k) + 2 \cdot t_{\text{WAN\_Tool}} + t_{\text{tool\_exec}, k} \right)$$

En secuencias de 4 etapas, la latencia total asciende típicamente a **10.000 ms – 18.000 ms**.

### 1.2 Colapso a Complejidad Constante $O(1)$ en Code Mode

Bajo la arquitectura unificada:
- El modelo realiza **1 solo viaje WAN al LLM** (o 2 si requiere `search()` previo).
- Las observaciones intermedias ($T_{\text{obs}, i}$) se almacenan exclusivamente en la memoria RAM heap del sandbox y se reducen mediante sentencias de código (`filter`, `slice`, `map`).
- La complejidad atencional respecto a las observaciones intermedias colapsa a **$O(1)$**.
- La latencia total del sistema se reduce a:

$$L_{\text{CodeMode}} = 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P) + t_{\text{decode}}(C) + \sum_{k=1}^{N} \left( t_{\text{LAN\_Tool}, k} + t_{\text{exec}, k} \right) + t_{\text{eval\_final}}$$

Dado que $t_{\text{LAN\_Tool}} < 2\text{ ms}$, la latencia extremo a extremo cae a **1.800 ms – 3.200 ms** (reducción del 65% al 80%).

---

## 2. Benchmarks de Compresión BPE de Catálogo y Respuestas

Mediciones empíricas sobre 255 herramientas (50 servidores MCP) con tokenizadores `cl100k_base` (OpenAI / Claude) y `o200k_base` (GPT-4o):

| Formato / Modo | Tokens Consumidos (`cl100k`) | Tokens Consumidos (`o200k`) | Ahorro vs. JSON Schema | Impacto Operativo |
| :--- | :---: | :---: | :---: | :--- |
| **JSON Schema Estándar** | 71.929 | 73.410 | Baseline (0%) | Context rot severo; diluye la atención del LLM. |
| **Modo SLIM** | 8.282 | 8.415 | **-88.5%** | Preserva nombres y tipos básicos sin descripciones verbosas. |
| **Modo COMPACT** | 581 | 592 | **-99.2%** | Huella mínima constante (~2.2 tokens por herramienta). |
| **Search & Execute (.d.ts)** | ~1.000 (fijo) | ~1.050 (fijo) | **-98.6%** | Solo entrega signaturas TypeScript de herramientas bajo demanda. |

---

## 3. Especificación Formal de TOON v1.1 (Token-Oriented Object Notation)

Cuando los datos estructurados **deben ingresar** a la ventana de contexto para cognición semántica, TOON v1.1 elimina la sobrecarga sintáctica de llaves, comillas y comas.

### 3.1 Sintaxis Tabular de Arrays Homogéneos
Cuando una lista contiene objetos que comparten la misma estructura de claves, TOON conmuta a formato tabular con contador de elementos `[N]`:

**JSON (98 tokens BPE):**
```json
[
  {"id": "usr_01", "role": "admin", "active": true, "score": 98.5},
  {"id": "usr_02", "role": "developer", "active": true, "score": 91.2},
  {"id": "usr_03", "role": "auditor", "active": false, "score": 84.0}
]
```

**TOON v1.1 (46 tokens BPE — Ahorro del 53.1%):**
```
[3] id, role, active, score:
  usr_01, admin, true, 98.5
  usr_02, developer, true, 91.2
  usr_03, auditor, false, 84.0
```

### 3.2 Reglas Inmutables de Decodificación y Escape
1. **Garantía Round-Trip Bidireccional:** Para cualquier estructura serializable en JSON:  
   $$\text{decode}(\text{encode}(x)) == x$$
2. **Escalares Canónicos:** Literales `true`, `false` y `null` siempre en minúsculas para preservar tokens únicos de vocabulario.
3. **Comillas de Escape Obligatorias:** Si una cadena contiene dos puntos seguidos de espacio (`: `), comas, saltos de línea o coincide literalmente con `"true"`, `"false"`, `"null"` o dígitos numéricos, se encierra entre comillas dobles para preservar el tipo primitivo `str`.
