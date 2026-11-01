# Dimensión 07: Metodología Forense de Migración y Mejores Prácticas de Ingeniería

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Definir el plan de migración sistemática en 4 fases desde el Tool Calling atómico hacia Code Mode, establecer los principios de diseño de interfaces concurrentes, formalizar la taxonomía forense de fallos y detallar la observabilidad FinOps desacoplada.

---

## 1. Metodología Forense de Migración en 4 Fases

La transición desde una arquitectura atómica tradicional hacia un esquema de Programmatic Tool Calling debe articularse en cuatro fases sucesivas para garantizar la continuidad operativa, prevenir regresiones funcionales y contener riesgos de seguridad.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   PIPELINE DE MIGRACIÓN SISTEMÁTICA EN 4 FASES         │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ FASE 1: PARTICIÓN FUNCIONAL DEL INVENTARIO                             │
│ • Lectura, búsqueda, cálculo y agregaciones ──► Code Mode inmediato   │
│ • Mutaciones destructivas y transaccionales  ──► Atómico / HITL estricto│
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ FASE 2: ENRIQUECIMIENTO DE CONTRATOS Y TIPADO ESTRICTO                │
│ • Incorporar output_schema explícito con nombres y tipos exactos       │
│ • Documentar métodos de parseo (ej. json.loads() vs objeto nativo)     │
│ • Suministrar ejemplos con datos semánticamente realistas             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ FASE 3: APROVISIONAMIENTO DE SANDBOXING Y GOBERNANZA                   │
│ • V8 Isolates / Wasm (<5 ms cold start) para JS/TS en el borde         │
│ • Micro-contenedores optimizados para Python                           │
│ • Egress Proxy con Domain Allowlist y bloqueo RFC 1918                 │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ FASE 4: DESPLIEGUE HÍBRIDO CANARIO Y CONFINAMIENTO                     │
│ • Habilitar modo dual: allowed_callers: ["direct", "code_execution_..."]│
│ • Monitorear First-Try Success Rate, latencia E2E y gasto de tokens    │
│ • Confinamiento final a allowed_callers: ["code_execution_..."]        │
└────────────────────────────────────────────────────────────────────────┘
```

### 1.1 Fase 1: Partición Funcional del Inventario de Herramientas
La migración no debe concebirse como un reemplazo universal indiscriminado, sino como una segmentación de responsabilidades:
- **Herramientas de Lectura, Búsqueda, Cálculo y Agregación:** Se migran de inmediato a Code Mode. Deben ser inherentemente idempotentes y seguras para su invocación repetitiva dentro de bucles o llamadas concurrentes en el sandbox.
- **Herramientas de Mutación Crítica o Efectos Secundarios Irreversibles:** Eliminación de recursos (`DELETE`), mutaciones financieras o envío de comunicaciones a clientes deben preservarse prioritariamente bajo Tool Calling atómico o condicionarse a conectores con compuertas de suspensión asíncrona (`requiresApproval: true`).

### 1.2 Fase 2: Enriquecimiento de Contratos de Interfaz y Tipado Estricto
En Code Mode, el modelo necesita escribir algoritmos capaces de inspeccionar, recorrer y transformar los objetos retornados sin ver previamente su contenido en el contexto:
- **Esquema de Salida Explícito (`output_schema`):** Definir la estructura exacta, nombres de propiedades y tipos de retorno (JSON Schema / TypeScript interfaces).
- **Especificación de Parseo:** La documentación de la herramienta debe clarificar explícitamente cómo procesar el resultado (por ejemplo, si retorna una cadena JSON que requiere `json.loads()` o un objeto deserializado nativo).
- **Ejemplos Semánticamente Realistas:** Proveer fragmentos de código concisos con estructuras de datos idénticas a producción para guiar la síntesis algorítmica del script.

### 1.3 Fase 3: Aprovisionamiento de Infraestructura de Sandboxing y Gobernanza
- **Plano de Ejecución para JS/TS:** Desplegar aisladores V8 (*Workers Isolates* / Deno Core) o motores WebAssembly (*Wasmtime*) con latencias de arranque en frío inferiores a 5 ms.
- **Plano de Ejecución para Python:** Configurar micro-contenedores Docker con tiempos de arranque optimizados o sandboxes especializados desacoplados.
- **Gobernanza de Conectividad:** Deshabilitar red pública directa en el sandbox; canalizar el tráfico saliente mediante interceptores del host que verifiquen políticas corporativas y gestionen la autenticación.

### 1.4 Fase 4: Despliegue Híbrido, Validación Canario y Confinamiento
- **Modo Dual Inicial:** Configurar las herramientas con `allowed_callers: ["direct", "code_execution_..."]`, otorgando al modelo la flexibilidad de alternar entre la invocación atómica y la síntesis de código según la complejidad de la tarea.
- **Telemetría de Validación:** Medir continuamente:
  1. Tasa de éxito en el primer intento (*First-Try Success Rate*).
  2. Consumo consolidado de tokens (ahorro neto vs. sobrecosto de salida).
  3. Latencia extremo a extremo (E2E).
- **Confinamiento Definitivo:** Una vez validada la estabilidad para flujos específicos, confinar las herramientas analíticas a `allowed_callers: ["code_execution_..."]`, eliminando de forma permanente la inyección de cargas útiles pesadas en el contexto del LLM.

---

## 2. Principios de Diseño Funcional y Concurrencia

Para operar sistemas basados en Code Mode de manera sostenible en producción:

### 2.1 Granularidad Coherente de Interfaces
- **Anti-Patrón:** Interfaces hiper-granulares (exponer un método por cada micro-campo de una base de datos) obligan al modelo a sintetizar scripts excesivamente largos y propensos a fallos sintácticos.
- **Buenas Prácticas:** Diseñar utilidades de dominio cohesivas que acepten parámetros de filtrado previos o exponer módulos SDK consolidados donde las dependencias comunes estén resueltas.

### 2.2 Patrones Asíncronos Concurrentes
- Las interfaces expuestas deben implementar patrones no bloqueantes y asíncronos.
- Los prompts de sistema deben instruir explícitamente al modelo a emplear constructos de concurrencia nativos:
  - En Python: `asyncio.gather(*tasks)`.
  - En TypeScript / JavaScript: `Promise.all(tasks)` o `Promise.allSettled(tasks)` (envolviendo con limitadores de concurrencia para evitar saturación de conexiones).
- Maximiza la eficiencia temporal al paralelizar consultas independientes en la memoria del sandbox.

### 2.3 Límites de Tamaño y Truncamiento Automático
- El runtime debe establecer cuotas estrictas para la salida de los scripts (`stdout` / valor de retorno).
- Implementar **truncamiento automático** (por ejemplo, cota estándar de **~6.000 tokens** en MCP / Cloudflare) para impedir que impresiones masivas accidentales desborden la ventana de contexto del LLM.

---

## 3. Telemetría Desacoplada, FinOps y Taxonomía Forense de Fallos

La gestión de costos y estabilidad en Code Mode exige una observabilidad desacoplada que distinga entre costos de inferencia y costos de infraestructura:

### 3.1 Desagregación FinOps: Tokens de Inferencia vs. Cómputo de Sandbox
La instrumentación de observabilidad distribuida (OpenTelemetry GenAI) debe monitorear por separado:
1. **Facturación por Tokens:** Registro detallado de tokens de entrada (*prefill* y observaciones consolidadas) y tokens de salida (sintaxis procedural generada).
2. **Facturación por Cómputo de Sandbox:** Consumo de microsegundos de CPU, ciclos de ejecución y memoria heap asignada en los aisladores o contenedores.

### 3.2 Taxonomía Forense de Errores en Tres Dominios Excluyentes

Toda falla registrada en producción debe clasificarse de forma unívoca en uno de estos tres dominios:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   TAXONOMÍA FORENSE DE ERRORES EN CODE MODE            │
├────────────────────────────────────────────────────────────────────────┤
│ 1. ERRORES SINTÁCTICOS Y DE TIPADO (Generación del Modelo)             │
│    • SyntaxError, ReferenceError, TypeError por desalineación de tipos │
│    • Importación de módulos no permitidos o inexistentes               │
│    • CAUSA RAÍZ: Deficiencias en el modelo o documentación de interfaz │
├────────────────────────────────────────────────────────────────────────┤
│ 2. EXPIRACIÓN DE TIEMPOS DE ESPERA (Servicios Externos / Latencia)    │
│    • TimeoutError por APIs lentas o no disponibles (>4 min en Anthropic)│
│    • Deadlines de CPU agotados por bucles infinitos en el script       │
│    • CAUSA RAÍZ: Inestabilidad de red o falta de condición de parada   │
├────────────────────────────────────────────────────────────────────────┤
│ 3. VIOLACIONES DE SEGURIDAD Y PERMISOS (Gobernanza y Políticas)        │
│    • Intento de acceso a sockets directos o dominios fuera de allowlist│
│    • Invocación de métodos bloqueados por RBAC o análisis AST          │
│    • CAUSA RAÍZ: Inyección de prompts o desalineación de permisos      │
└────────────────────────────────────────────────────────────────────────┘
```

### 3.3 Métrica de Acierto: *First-Try Success Rate*
Monitorear de forma continua el porcentaje de scripts que se ejecutan exitosamente en el primer intento sin requerir regeneración por parte del LLM. Un *First-Try Success Rate* inferior al **70% – 75%** indica que los esquemas de las herramientas son ambiguos o que el modelo seleccionado carece de capacidad técnica suficiente para ese flujo de orquestación.

---

## 4. Ciclo de Vida Efímero y Principio de Privilegio Mínimo

1. **Gestión Efímera de Sesiones:**
   - En escenarios donde no se requiera almacenar archivos intermedios, la inicialización de **runtimes completamente efímeros para cada bloque de ejecución** representa el estándar de máxima seguridad.
   - En plataformas que retienen estado entre turnos de conversación, deben aplicarse políticas estrictas de recolección de procesos inactivos para prevenir fugas de memoria o retención indeseada de artefactos transaccionales.
2. **Autorización basada en OAuth 2.1 con Privilegio Mínimo:**
   - Las identidades de acceso hacia servicios externos deben gestionarse mediante mecanismos conformes a **OAuth 2.1** con tokens de alcance mínimo (*least privilege*) vinculados estrictamente a la identidad autenticada del usuario final.
   - La desvinculación total entre el entorno de síntesis de código y la tenencia directa de credenciales maestras de infraestructura constituye la salvaguarda definitiva para impedir que eventos de inyección indirecta de prompts comprometan los sistemas empresariales subyacentes.
