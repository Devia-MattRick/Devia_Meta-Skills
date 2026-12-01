# Dimensión 02: Tokenomics, Evidencia Empírica, Modelado TCO y Optimización BPE (TOON v1.1)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Formalizar el modelado matemático ($O(N^2)$ vs. $O(1)$), consolidar la **evidencia empírica comparativa (2025–2026)** entre demostraciones de proveedores, benchmarks independientes y estudios académicos, establecer las **cuatro leyes operativas de TCO y punto de equilibrio económico**, documentar benchmarks BPE (`cl100k_base` / `o200k_base`) y especificar el formato **TOON v1.1**.

---

## 1. Formalización Matemática: Complejidad Cuadrática vs. Constante

### 1.1 Bucle ReAct Atómico: Crecimiento Cuadrático $O(N^2)$

Para una tarea descompuesta en $N$ pasos secuenciales interdependientes, la cantidad acumulada de tokens de entrada procesados por la infraestructura autorregresiva escala de forma cuadrática:

$$T_{\text{in}}^{\text{total}} = N \cdot (T_{\text{system}} + T_{\text{tools}}) + \sum_{k=1}^{N} \sum_{i=1}^{k} \left( T_{\text{user}, i} + T_{\text{thought}, i} + T_{\text{action}, i} + T_{\text{obs}, i} \right)$$

* **Efecto de Amplificación:** Si en el paso $i = 2$ una herramienta retorna una tabla con 5.000 tokens de observaciones ($T_{\text{obs}, 2}$), esa carga idéntica se reinyecta en todos los pasos subsiguientes $k = 2, 3, \dots, N$.
* **Latencia Agregada:** Al inducir $N$ viajes WAN completos hacia el motor de inferencia:

$$L_{\text{ReAct}} = \sum_{k=1}^{N} \left( 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P_k) + t_{\text{decode}}(A_k) + 2 \cdot t_{\text{WAN\_Tool}} + t_{\text{tool\_exec}, k} \right)$$

En secuencias de 4+ etapas con respuestas intermedias pesadas, la latencia total asciende típicamente a **10.000 ms – 18.000 ms**.

### 1.2 Colapso de Datos Intermedios a Complejidad Constante $O(1)$ en Code Mode

Bajo la arquitectura programática:
- El modelo realiza **1 solo viaje WAN al LLM** (o 2 si requiere `search()` previo).
- Las observaciones intermedias ($T_{\text{obs}, i}$) se almacenan exclusivamente en la memoria RAM heap del sandbox y se reducen mediante sentencias de código (`filter`, `slice`, `map`).
- La complejidad atencional respecto a las observaciones intermedias colapsa a **$O(1)$**.
- La latencia teórica en flujos multipaso intensivos en datos cae según:

$$L_{\text{CodeMode}} = 2 \cdot t_{\text{WAN\_LLM}} + t_{\text{TTFT}}(P) + t_{\text{decode}}(C) + \sum_{k=1}^{N} \left( t_{\text{LAN\_Tool}, k} + t_{\text{exec}, k} \right) + t_{\text{eval\_final}}$$

Cuando se cumplen simultáneamente tres condiciones ($N \ge 6$ llamadas colapsadas, cargas intermedias dinámicas $>10\text{K}$ tokens / $>50\text{ KB}$ y orquestación sobre $\le 2$ servidores con $t_{\text{LAN\_Tool}} < 2\text{ ms}$), el tiempo reloj puede descender a **1.800 ms – 3.200 ms** (reducción de 65%–80%). Fuera de ese régimen (flujos de 1–2 pasos, catálogos <15 tools o síntesis compleja de 3+ servidores), la matriz táctica de [`SKILL.md`](../SKILL.md) mantiene **MCP Clásico** o **Tool Search** para evitar la Paradoja de Latencia y el sobrecosto por asimetría de salida (ver §3).

---

## 2. Evidencia Empírica Contrastada (2025–2026)

Evaluar Code Mode con rigor exige separar las demostraciones seleccionadas por fabricantes (donde se reportan ahorros de 98,7%–99,9%), los benchmarks independientes reproducibles (37%–78,5% en flujos acotados, hasta 99,6% en auditorías encadenadas) y los estudios académicos pre-registrados:

| Fuente y Fecha | Tipo de Evidencia | Configuración Evaluada | Impacto en Tokens | Impacto en Latencia / Turnos | Impacto en Precisión / Éxito | Limitaciones y Matices Críticos |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Anthropic** (nov 2025) | Proveedor (ejemplo ilustrativo) | Google Drive → Salesforce (transcripción ~50K tokens), patrón File-Tree | **-98,7%** (150.000 → 2.000 tokens) | Menos turnos y menor TTFT reportado | Sin degradación reportada | Un único flujo de ejemplo; no publica metodología, modelo ni conteo total de herramientas |
| **Anthropic Docs** (nov 2025–2026) | Proveedor (eval. interna) | Programmatic Tool Calling (investigación, 75-tool y `tau-squared-bench`) | **-37%** investigación (43.588 → 27.297); ~-38% facturados en 75-tool; **+8% costo** en secuencial (1–2 pasos) | Elimina 19+ pases de inferencia en lotes de 20+ llamadas | Recuperación interna: 25,6%→28,5%; GIA: 46,5%→51,2%; 75-tool: sin cambios | Documenta explícitamente el encarecimiento (+8%) en tareas secuenciales simples |
| **Cloudflare** (feb 2026) | Proveedor (API propia) | 2.594 endpoints API Cloudflare, `search()` + `execute()` | **-99,9%** vs. esquemas completos (1.170.523 → ~1.069); **-99,5%** vs. solo obligatorios (244.047) | Turnos reducidos en encadenamiento | Alta cobertura reportada en API compleja | Muy sensible a la línea base (OpenAPI crudo ~2M vs. obligatorios 244K; prueba independiente midió 1.264 tokens) |
| **Block / Goose** (dic 2025) | Proveedor (demo controlada) | Claude Opus 4.5, 8 extensiones MCP, generación de `LOG.md` | **~-81%** uso de contexto (16% → 3% de ventana) | 5 llamadas → 1 script; ligera latencia inicial extra por descubrimiento | 100% en la prueba | El equipo de Goose advierte que no acelera tareas individuales simples |
| **Bifrost Gateway** (2026) | Proveedor (benchmark controlado) | Intérprete Starlark, niveles de 96 y 508 herramientas | **-58%** (96 tools); **-92%** (508 tools) | Multipaso: 6–10 → 3–4 turnos; *one-shot* más lento que MCP clásico | **100%** constante en todos los niveles (ON y OFF) | Evaluación realizada por el fabricante del gateway |
| **Arize Phoenix** (sep 2026) | Proveedor (producción UI) | PXI en navegador: 58 tools → 2 tools (Playground: 33 tools) | **~-84%** por petición (~14.700 → ~2.300 tokens) | 10–15 turnos → 1 script en flujos iterativos | Mejora en bucles de evaluación | Sobrecarga real en consultas triviales (ej. fijar un filtro en una tabla) |
| **Jahanzaib Ahmed** (oct–nov 2026) | Independiente (`tiktoken` `o200k_base`) | 4 servidores MCP reales (9 a 26 tools; 62 total) + auditoría de 140 archivos | **+4% a +33%** (texto, +17% total) y **+23% a +53%** (JSON escapado, +35% total); **-99,6%** en auditoría 140 archivos (484.956 → 2.112) | 1 script frente a bucle de 140 lecturas | Sin pérdida en auditoría | Demuestra que el wrapper de una sola herramienta de código encarece servidores pequeños |
| **AIMultiple** (oct 2026) | Independiente (con nota comercial) | GPT-4.1, 63 tools (Bright Data MCP), 100 corridas/modo (2 tareas × 50) | Entrada **-78,5%** (15.417→3.310); **Salida +120%** (87→192); Total -77,4%; costo est. ~-70% | Latencia **+7%** (9,66 s → 10,37 s) | **100%** en ambos modos | Solo 2 consultas y 1 modelo; Bright Data es suscriptor de los servicios de benchmarking de AIMultiple |
| **Wavect** (nov 2026) | Independiente (campo) | Claude Code Code Mode, Opus 5.5, análisis de 40 archivos de pedidos | Entrada **-37%** (-55.705 tokens, incl. caché) | 4 turnos en ambos; latencia **+147%** (37 s ON vs. 15 s OFF) | **100%** idéntica (3/3 clientes) | Confirma que reducir tokens de entrada no garantiza menor tiempo reloj |
| **Felendler et al.** (`arXiv:2602.15945`, feb 2026) | Académico (MCP-Bench) | 10 servidores MCP (94 tools), modelos GPT, 3 jueces GPT-4o | Reducción sustancial creciente con complejidad (sin % impreso en texto) | Menor latencia media (1 turno vs. decenas); picos altos en descubrimiento | Igual/superior en 1–2 servidores; **menor cumplimiento en tareas complejas de 3 servidores** | Preprint (métricas en gráficos sin tabla porcentual); caída en 3 servidores por errores de orquestación global |
| **Abhishek Rai** (`arXiv:2611.19123`, nov 2026) | Académico (pre-registrado) | 119 tareas selladas (1.785 corridas), 12 servidores, 42 tools + hasta 1.958 distractoras; Qwen3.8-27B, Gemma-4, Nemotron-3 | **-84%** Qwen (26.602→4.362), **-70%** Gemma (16.779→5.112), **-90%** Nemotron (74.608) | Latencia serial medida | Qwen **85,7%→99,2%**; Gemma 86,6%→89,1%; Nemotron **36,1%→55,5%**; sin `return-shape` cae **-22,7 pts (Gemma)** y **-39,5 pts (Nemotron)** (Holm) | Un enrutador delante de Code Mode no logró confirmación estadística (238 instancias) y resultó secuestrable por herramientas envenenadas |
| **Benchmark comunitario r/ClaudeAI** (Claude Code `v2.1.326`, nov 2026) | Comunitario (192 corridas, 4 modelos) | Tareas intensivas en MCP (120 registros) frente a trabajo en archivos locales | MCP totalización: **-62% a -77%** (**-73%** costo real); MCP lectura/juicio: **-40% a -68%** (**-62%** costo); 1 archivo local: **-29%** tokens (solo caché) | Sesión ~13.000 tokens más grande al inicio en directo | **0% ahorro en costo facturado** en archivo local único | Demuestra que la ventaja se concentra en tráfico MCP intensivo y colapsa en lectura local de un solo archivo |
| **`saybackend.com` / `desarrollomcp.com`** (nov 2026) | Independiente (`@cloudflare/codemode` 0.5.6) | GitHub MCP (46 tools) y servidor local de logística (2 tools) | GitHub `codeMcpServer`: **18.362 tok (+65%)** vs. 11.132 JSON (`openApiMcpServer`: 1.264 tok); Logística: 1.547 B defs + 116 B res = 1.663 B vs. 2.212 B | Carga única frente a 2 turnos | Funcional en ambos; `outputSchema` en `codeMcpServer` 0.5.6 arrojó HTTP 500 `EvalError` | Confirma que herramienta única `code` encarece catálogos medianos sin descubrimiento progresivo |
| **`AgentsRoom` (`v2.1.331`) y `MindStudio`** (nov 2026) | Independiente (campo, archivos locales) | Revisión de enlaces rotos y tareas de repositorio sin servidores MCP | `AgentsRoom`: **-29%** entrada (159.927→112.905); `MindStudio`: ~-35% brutos (**~-17%** costo ponderado) | `AgentsRoom`: **31 s vs. 14 s** (193 llamadas en serie); `MindStudio`: **~3 min vs. 27 s** (**2x a ~7x más lento**) | Equivalente en hallazgos | Penalización severa de latencia cuando el modelo emite decenas de subcomandos secuenciales |
| **AWS Bedrock AgentCore vs. LangChain MCP** (2026) | Independiente (comparativa) | Ejecución de código en Code Interpreter vs. MCP tradicional | **~-75%** tokens totales; **-69%** costo ($0,109 vs. $0,357) | Latencia **+42,6%** (**53,49 s vs. 37,51 s**) | Equivalente | El arranque/orquestación de sandboxes pesados puede empeorar la latencia pese al ahorro de costo |
| **Kartikay Dhar / Pydantic Case Studies** (nov 2026) | Independiente / Proveedor | Conteo con modelo pequeño; AIOps en **Silex Data** y rutinas en **Elumynt** (Monty) | ~1/7 tokens de entrada en conteo; **>-80%** costo LLM en Elumynt | Reducción de turnos | Conteo: **3/3 éxito vs. 0/3 directo**; Silex Data: **10/10 incidentes** (2 fallidos en directo) | El cómputo determinista en sandbox elimina fallos de conteo y filtrado de modelos pequeños; ojo con bucles erróneos (ej. Haiku disparando **344 comandos fallidos** en un script) |

---

## 3. Las Cuatro Leyes Operativas de TCO y Límites Reales

La evidencia combinada corrige el optimismo lineal alrededor del recorte de tokens mediante cuatro leyes:

### 3.1 Ley 1: Asimetría de Precios Input/Output y *Prompt Caching*
Generar código produce más tokens de salida que una llamada JSON concisa (ej. **+120%** en AIMultiple: 87 → 192 tokens promedio). Como los tokens de salida cuestan entre **3x y 8x** más que los de entrada (4:1 a 2 USD/M y 8 USD/M en clase GPT-4.1; 5:1 a 3 USD/M y 15 USD/M en clase Sonnet), el ahorro neto exige cumplir la condición económica:

$$\Delta T_{\text{in}} \cdot P_{\text{in}} > \Delta T_{\text{out}} \cdot P_{\text{out}} + C_{\text{sandbox}}$$

donde $\Delta T_{\text{in}}$ son los tokens de entrada ahorrados, $\Delta T_{\text{out}}$ el incremento de salida y $C_{\text{sandbox}}$ el costo marginal de aislamiento.
- **Punto de Equilibrio:** A relación 5:1, sumar 105 tokens de salida obliga a recortar al menos **525 tokens de entrada** solo para empatar el gasto de inferencia.
- **Efecto *Prompt Caching* en Servidores Pequeños:** Aplicando tarifas clase Sonnet (3 USD/M entrada, 15 USD/M salida, 0,30 USD/M entrada cacheada) más un costo estimado de sandbox de 2 a 10 USD por cada 10.000 tareas, un servidor pequeño de 9 herramientas en consultas de un paso cuesta **+51,0% más sin caché** (72,50 USD vs. 48,00 USD) y **+86,5% más con 80% de acierto en *prompt caching*** (41,18 USD vs. 22,08 USD), porque el caché abarata drásticamente los esquemas estáticos de MCP clásico.
- **Cargas Intermedias Dinámicas:** Cuando dominan datos intermedios no cacheables entre sesiones (Drive → Salesforce o auditoría de 140 archivos), el ahorro total supera **98%–99%** aun contemplando el sandbox (ej. 0,002 USD por Dynamic Worker único/día en Cloudflare tras los primeros 1.000 gratuitos mensuales más CPU/peticiones estándar de Workers, o **0 USD marginales** en intérpretes *in-process* como Pydantic Monty).

### 3.2 Ley 2: Paradoja de Latencia
El tiempo reloj mejora sustancialmente al colapsar entre 6 y 20 idas y vueltas secuenciales en un pase (Bifrost, Arize, 1–2 servidores en MCP-Bench). En tareas de pocos pasos donde el modelo descubre esquemas, redacta código extenso y aguarda inicialización de entorno, la latencia empeora: **+7%** en AIMultiple (9,66 s → 10,37 s) y **+147%** en Wavect sobre Claude Code (37 s vs. 15 s). Medir solo tokens sin tiempo total de resolución y reintentos distorsiona el ROI real.

### 3.3 Ley 3: Criticidad del `return-shape` y Fragilidad de Enrutadores por Prompt
Según el estudio pre-registrado de Abhishek Rai (`arXiv:2611.19123`), omitir la forma de retorno (`return-shape` / `outputSchema`) en los stubs reduce el éxito en **-22,7 puntos porcentuales en Gemma** y **-39,5 puntos en Nemotron**, porque el modelo alucina propiedades o falla al desempaquetar estructuras como `.content`. Adicionalmente, anteponer una capa enrutadora (*decision layer*) no alcanzó significancia estadística en 238 instancias, fue innecesaria para el agente más capaz y resultó completamente secuestrable mediante descripciones de herramientas envenenadas.

### 3.4 Ley 4: Degradación de Síntesis de Un Paso en Orquestaciones Multi-Servidor Complejas
En MCP-Bench (`arXiv:2602.15945`), CE-MCP igualó o superó a MCP tradicional en 1–2 servidores, pero obtuvo menor cumplimiento en tareas complejas de **3 servidores**: forzar al modelo a codificar toda la lógica global por adelantado provoca que una rama condicional omitida o una suposición errónea sobre datos no inspeccionados invalide el script completo, mientras el bucle iterativo permite reaccionar paso a paso.

---

## 4. Benchmarks de Compresión BPE de Catálogo y Respuestas

Mediciones empíricas sobre 255 herramientas (50 servidores MCP) con tokenizadores `cl100k_base` (OpenAI / Claude) y `o200k_base` (GPT-4o):

| Formato / Modo | Tokens Consumidos (`cl100k`) | Tokens Consumidos (`o200k`) | Ahorro vs. JSON Schema | Impacto Operativo |
| :--- | :---: | :---: | :---: | :--- |
| **JSON Schema Estándar** | 71.929 | 73.410 | Baseline (0%) | Context rot severo; diluye la atención del LLM. |
| **Modo SLIM** | 8.282 | 8.415 | **-88.5%** | Preserva nombres y tipos básicos sin descripciones verbosas. |
| **Modo COMPACT** | 581 | 592 | **-99.2%** | Huella mínima constante (~2.2 tokens por herramienta). |
| **Search & Execute (.d.ts)** | ~1.000 (fijo) | ~1.050 (fijo) | **-98.6%** | Solo entrega signaturas TypeScript de herramientas bajo demanda. |

---

## 5. Especificación Formal de TOON v1.1 (Token-Oriented Object Notation)

Cuando los datos estructurados **deben ingresar** a la ventana de contexto para cognición semántica, TOON v1.1 elimina la sobrecarga sintáctica de llaves, comillas y comas.

### 5.1 Sintaxis Tabular de Arrays Homogéneos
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

### 5.2 Reglas Inmutables de Decodificación y Escape
1. **Garantía Round-Trip Bidireccional:** Para cualquier estructura serializable en JSON:  
   $$\text{decode}(\text{encode}(x)) == x$$
2. **Escalares Canónicos:** Literales `true`, `false` y `null` siempre en minúsculas para preservar tokens únicos de vocabulario.
3. **Comillas de Escape Obligatorias:** Si una cadena contiene dos puntos seguidos de espacio (`: `), comas, saltos de línea o coincide literalmente con `"true"`, `"false"`, `"null"` o dígitos numéricos, se encierra entre comillas dobles para preservar el tipo primitivo `str`.
