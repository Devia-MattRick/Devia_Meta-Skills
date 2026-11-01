# Dimensión 01: Fundamentos Arquitectónicos y Protocolos de Descubrimiento

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Analizar las diferencias estructurales entre la serialización declarativa tradicional (OpenAPI / JSON Schema) y los catálogos fuertemente tipados en TypeScript (`.d.ts`), la economía de la ventana de contexto, el modelo de descubrimiento progresivo (*Progressive Disclosure*) y los algoritmos de búsqueda para catálogos dinámicos a hiper-escala.

---

## 1. Fundamentos Arquitectónicos y Crisis del Paradigma Declarativo

La interacción entre modelos de lenguaje grande (LLM) y sistemas externos atraviesa una transición estructural crítica. Históricamente, la arquitectura dominante ha sido el **Tool Calling Atómico Tradicional**, estandarizado por las interfaces de llamadas a funciones de los principales proveedores de modelos y consolidado a través del *Model Context Protocol* (MCP). No obstante, las limitaciones intrínsecas de este modelo conversacional frente a catálogos empresariales masivos han propiciado el surgimiento de **Code Mode**, conceptualizado formalmente por Anthropic bajo la denominación de **Programmatic Tool Calling** (PTC) e implementado en entornos de borde distribuido por plataformas como Cloudflare (*Workers Dynamic Isolates*).

### 1.1 Mecánica del Tool Calling Atómico Tradicional

El Tool Calling Atómico modela la integración externa como un diálogo por turnos estructurado mediante JSON-RPC:
1. El anfitrión serializa el catálogo completo de herramientas disponibles utilizando esquemas declarativos (JSON Schema o especificaciones OpenAPI v3.0/v3.1) y los incorpora de manera estática en el contexto inicial del modelo.
2. Cuando el LLM infiere que se requiere una acción externa, emite delimitadores sintácticos específicos acompañados de una carga útil JSON que representa la función y sus argumentos.
3. El software anfitrión interrumpe la generación, extrae y valida el bloque JSON, ejecuta la operación en el sistema de destino y devuelve la respuesta externa completa dentro de un mensaje con rol de herramienta (`tool_result`).
4. Este ciclo obliga al modelo a iniciar una nueva inferencia autorregresiva para procesar los datos devueltos antes de determinar el paso subsiguiente, convirtiendo al LLM en un despachador iterativo de bajo nivel.

### 1.2 Mecánica de Code Mode y Programmatic Tool Calling

Code Mode reconfigura el rol computacional del modelo, transformándolo de un enrutador de mensajes JSON a un sintetizador de lógica procedimental ejecutable:
1. Las herramientas externas se exponen dentro de un entorno de ejecución seguro (*sandbox*) como interfaces de programación estructuradas en lenguajes de alto nivel (TypeScript, JavaScript o Python).
2. En lugar de generar un comando aislado para cada acción externa, el LLM escribe un programa orquestador capaz de gobernar secuencias condicionales, iteraciones, filtrado de datos y paralelismo en un único artefacto ejecutable.
3. La ejecución del script se delega a un runtime desacoplado (V8 Isolate o sandbox seguro), garantizando que el flujo masivo de datos intermedios se procese exclusivamente en la memoria del intérprete y no contamine la ventana de contexto de la red neuronal.
4. Se preserva el principio de separación entre razonamiento y cómputo: el mecanismo de atención del LLM se reserva para la deducción semántica, mientras que las operaciones de almacenamiento temporal, manipulación de arreglos y cálculos aritméticos se delegan a runtimes deterministas.

---

## 2. Definición de Interfaz y Sobrecarga de la Ventana de Contexto

La serialización de interfaces de programación de aplicaciones para el consumo directo por parte de modelos de lenguaje presenta diferencias de escala críticas entre los esquemas declarativos en JSON Schema (OpenAPI v3.0/v3.1) y los catálogos fuertemente tipados en TypeScript (`.d.ts`).

La especificación OpenAPI tradicional introduce una sobrecarga estructural sistemática debido a:
- La repetición obligatoria de claves de metadatos (`type`, `properties`, `required`, `description`, `in`).
- La resolución expansiva de punteros `$ref` que suelen duplicar estructuras anidadas para evitar ciclos de desreferenciación en clientes de inferencia.

### 2.1 Comparación Volumétrica Rigurosa (Superficie de 2.500 Endpoints)

Al proyectar una superficie empresarial extensa de 2.500 endpoints representativos (por ejemplo, el catálogo integral de APIs de infraestructura como Cloudflare), las divergencias volumétricas tanto en bytes como en tokens procesados mediante algoritmos de compresión de pares de bytes (BPE, tales como `cl100k_base` u `o200k_base`) evidencian la inviabilidad operativa del enfoque declarativo estático:

| Dimensión Métrica | JSON Schema OpenAPI (Identado) | JSON Schema OpenAPI (Minificado) | Catálogo Tipado TypeScript (`.d.ts`) | Delta Porcentual (Minificado vs. `.d.ts`) |
|:---|:---|:---|:---|:---|
| **Bytes promedio por endpoint** | ~1.525 bytes | ~1.093 bytes | ~460 – 695 bytes | -36,4% a -57,9% |
| **Tokens BPE promedio por endpoint** | ~450 – 480 tokens | ~390 – 425 tokens | ~190 – 290 tokens | -31,7% a -55,2% |
| **Volumen acumulado (2.500 endpoints)** | ~3,64 MB | ~2,61 MB | ~1,15 – 1,66 MB | Reducción neta de ~1,0 a 1,5 MB |
| **Tokens acumulados (2.500 endpoints)** | ~1.125.000 – 1.200.000 tokens | ~975.000 – 1.060.000 tokens | ~475.000 – 725.000 tokens | **Ahorro neto de ~500.000 a 585.000 tokens** |

### 2.2 Impacto Cognitivo y "Context Rot"

En una arquitectura de Tool Calling atómico tradicional sobre MCP, inyectar un catálogo de 2.500 herramientas saturaría entre 975.000 y 1.200.000 tokens únicamente en la inicialización del prompt de sistema:
- Supera la capacidad física de procesamiento de la mayoría de los modelos de frontera o agota prematuramente el presupuesto de cómputo.
- Provoca una degradación severa de la atención (*context rot*) sobre las instrucciones del sistema y el historial de la conversación.
- Incluso en formato tipado `.d.ts`, ~600.000 tokens continuos representan una penalización inasumible en costos de prellenado (*prefill*) y latencia de inferencia.

---

## 3. Protocolos de Descubrimiento Progresivo (Progressive Disclosure)

Frente a la saturación de contexto, Code Mode implementa un modelo de **Descubrimiento Progresivo** que sustituye la precarga global por dos herramientas primitivas: `search()` y `execute()`. El catálogo completo de operaciones permanece indexado fuera de la ventana de contexto del LLM, y el agente explora la superficie de la API exclusivamente bajo demanda.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   MODELO DE DESCUBRIMIENTO PROGRESIVO                  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
                 ┌──────────────────────────────────────┐
                 │       ÍNDICE DE CATÁLOGO FUERA       │
                 │         DE LA VENTANA DEL LLM        │
                 │  (OpenAPI pre-resoluto / BM25 / HNSW)│
                 └──────────────────┬───────────────────┘
                                    │
         ┌──────────────────────────┴──────────────────────────┐
         ▼                                                     ▼
┌─────────────────────────────────┐           ┌─────────────────────────────────┐
│     PRIMITIVA 1: search()       │           │     PRIMITIVA 2: execute()      │
│  Explora catálogo bajo demanda  │           │  Ejecuta script procedural en   │
│  Retorna solo signaturas y tipos│           │  sandbox contra APIs filtradas  │
│  Huella estática: ~1.000 tokens │           │  Datos intermedios en RAM heap  │
└─────────────────────────────────┘           └─────────────────────────────────┘
```

### 3.1 Modalidades Arquitectónicas de la Primitiva `search()`

El funcionamiento interno de `search()` sobre catálogos dinámicos a gran escala se fundamenta en tres modalidades técnicas:

1. **Búsqueda Léxica y Filtro Invertido (BM25):**
   - Indexa identificadores, rutas de acceso (`paths`), etiquetas (`tags`) y comentarios JSDoc.
   - Proporciona respuestas deterministas en tiempos sub-4 ms para consultas donde el agente conoce términos exactos o identificadores canónicos (por ejemplo, `dns_records` o `purge_cache`).
   - Carga computacional en servidor prácticamente nula (reside en RAM).

2. **Filtrado Determinista por Namespace y Reflexión Dinámica en Sandbox:**
   - Implementado en motores avanzados como Cloudflare Agents SDK.
   - La búsqueda admite la ejecución de funciones flecha en JavaScript dentro del propio sandbox.
   - El agente emite un predicado evaluable sobre el árbol OpenAPI en memoria (cuyas referencias `$ref` se resuelven de forma lineal), explorando rutas o esquemas de manera programática sin ambigüedad probabilística.
   - Cómputo interno de 2 a 8 ms; latencia marginal de CPU en el Isolate.

3. **Búsqueda Vectorial por Similitud Semántica (Embeddings Densos / ANN HNSW):**
   - Emplea modelos de incrustación para mapear descripciones funcionales cuando la consulta del agente es conceptualmente difusa y carece de coincidencia exacta con la signatura del método (por ejemplo, "conciliación de balances" mapeado hacia `/v1/ledger/settlements`).
   - Cómputo interno de 12 a 45 ms; requiere búsqueda matricial moderada.

### 3.2 Tabla Comparativa de Estrategias de Descubrimiento

| Estrategia de Descubrimiento | Latencia de Cómputo Interno | Latencia E2E (con Turno de LLM) | Carga Computacional en Servidor | Casos de Uso Óptimos |
|:---|:---|:---|:---|:---|
| **BM25 / Índice Invertido** | 1 – 4 ms | 600 – 1.200 ms | Prácticamente nula (RAM) | Identificadores exactos, tags, rutas canónicas conocidas. |
| **Vector Search (ANN / HNSW)** | 12 – 45 ms | 650 – 1.350 ms | Moderada (búsqueda matricial) | Consultas conceptuales difusas, terminología no alineada. |
| **Filtrado por Sandbox (Código)** | 2 – 8 ms | 600 – 1.250 ms | Marginal (tiempo CPU Isolate) | Exploración jerárquica de namespaces y esquemas complejos. |

> **Nota Crítica de Latencia:** La latencia agregada por la fase de descubrimiento no procede del motor de búsqueda subyacente (el cual responde en 1 a 45 ms), sino del ciclo completo de red y generación del LLM (*Time to First Token* más tiempo de decodificación autorregresiva), sumando de 600 a 1.350 ms por cada turno interactivo.

---

## 4. Distribución Operativa en Producción: Single-Turn vs. Two-Turn

En entornos de producción reales, la interacción con la arquitectura de Code Mode no siempre demanda una ronda de búsqueda previa. La distribución empírica se segmenta en dos patrones operativos:

### 4.1 Resolución en Un Solo Viaje (Single-Turn: 65% a 70% de las Solicitudes)
- **Mecánica:** El modelo genera directamente la llamada a `execute()` prescindiendo de una búsqueda preliminar.
- **Factores Habilitadores:**
  1. El arnés inyecta previamente en el prompt de sistema un índice condensado de los espacios de nombres primarios más utilizados (tales como `github.*`, `salesforce.*`, `stripe.*` o `database.*`).
  2. La sesión reutiliza definiciones de tipos cacheadas en turnos interactivos precedentes dentro de la misma conversación.
- **Impacto:** Latencia mínima (un solo ciclo de inferencia y ejecución inmediata).

### 4.2 Resolución en Dos Viajes (Two-Turn: 30% a 35% de las Solicitudes)
- **Mecánica:** El agente ejecuta primero `search()`, inspecciona las signaturas y tipos devueltos, y en el segundo turno emite `execute()`.
- **Factores Desencadenantes:**
  1. Flujos de trabajo no habituales o llamadas a endpoints infrecuentes.
  2. APIs heterogéneas con esquemas dinámicos.
  3. Tareas donde el modelo requiere inspeccionar la firma completa de parámetros (`detail_level: "full"`) antes de codificar la lógica de orquestación procedural.
- **Impacto:** Añade un ciclo adicional de LLM (~600 a 1.350 ms), pero evita alucinaciones sintácticas al enlazar los parámetros de la API.
