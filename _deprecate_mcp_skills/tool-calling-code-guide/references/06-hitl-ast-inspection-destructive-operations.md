# Dimensión 06: Human-in-the-Loop, Inspección AST y Operaciones Destructivas

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Formalizar los mecanismos de control preventivo para operaciones mutativas y destructivas en Code Mode, instrumentar el análisis sintáctico previo mediante Árboles de Sintaxis Abstracta (AST), detallar la suspensión asíncrona de promesas en tiempo de ejecución, comparar los 7 ejes de compensación y definir los 6 requisitos arquitectónicos mandatorios para entornos SaaS.

---

## 1. El Desafío de Human-in-the-Loop (HITL) en Bloques de Código

En los sistemas basados en Tool Calling atómico, el flujo de confirmación humana (Human-in-the-Loop o HITL) opera de forma trivial: el software anfitrión intercepta el objeto JSON emitido por el modelo antes de su ejecución; si el método corresponde a una operación sensible (como `eliminarContacto()` o `cancelarSuscripcion()`), un middleware detiene la llamada y solicita confirmación al usuario de manera nativa.

En Code Mode, dado que el modelo genera un programa completo en TypeScript o JavaScript con múltiples invocaciones encadenadas dentro de bucles o funciones asíncronas, la gobernanza preventiva exige una combinación de:
1. **Inspección Sintáctica Pre-Flight basada en AST** (análisis estático previo antes de compilar o arrancar el sandbox).
2. **Suspensión Asíncrona de Promesas en Tiempo de Ejecución** (puntos de control en el conector del host).

```
┌────────────────────────────────────────────────────────────────────────┐
│              DOBLE BARRERA PREVENTIVA PARA OPERACIONES HITL            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 1: INSPECCIÓN ESTÁTICA AST PRE-FLIGHT                          │
│ • Analizador ultra-rápido en Rust (oxc_parser / acorn)                 │
│ • Inspecciona CallExpression y MemberExpression en microsegundos       │
│ • Veta métodos dinámicos computados: obj[userString]()                 │
│ • Si detecta mutación en contexto no interactivo: CANCELA EJECUCIÓN    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Pasa validación sintáctica
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 2: SUSPENSIÓN ASÍNCRONA EN RUNTIME                             │
│ • Conector declara requiresApproval: true                              │
│ • En llamada crítica: congela promesa y asigna executionId             │
│ • Devuelve al host status: paused + blast radius estimado              │
│ • Aprobación (runtime.approve) ──► Reanuda ejecución de la promesa     │
│ • Rechazo (runtime.reject)    ──► Inyecta PermissionDeniedError        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Inspección Sintáctica Pre-Flight basada en AST

Antes de entregar el código al motor de ejecución, el bloque textual se procesa mediante un analizador sintáctico de alto rendimiento (como el motor `oxc_parser` desarrollado en Rust dentro del proyecto *Oxidation Compiler*, o parseadores formales como `acorn`).

El analizador compila el código en un Árbol de Sintaxis Abstracta (AST) e inspecciona los nodos funcionales (`CallExpression`, `MemberExpression` e `Identifier`) para validar la estructura sintáctica en microsegundos:

1. **Validación de Identificadores Autorizados:** Comprueba que no existan llamadas a métodos o identificadores fuera del catálogo de SDKs declarados en la fase de descubrimiento.
2. **Detección de Ofuscación Dinámica:** Detecta y bloquea accesos a propiedades computadas dinámicamente (por ejemplo, `obj[userProvidedString]()`) que pretendan ocultar métodos vetados o evadir filtros estáticos.
3. **Clasificación de Superficie de Impacto:** Extrae el grafo de dependencias de llamadas y determina si el script incluye invocaciones a funciones clasificadas como mutativas o destructivas. Si el script viola políticas restrictivas en un entorno sin interactividad, se cancela la ejecución antes de inicializar el sandbox.

---

## 3. Suspensión Asíncrona y Puntos de Control en el Runtime

Dado que el análisis estático no puede resolver predicados dinámicos complejos o valores condicionales en tiempo de ejecución, el control definitivo reside en la capa de intercepción del conector.

Frameworks como `@cloudflare/codemode` instrumentan esta capacidad mediante la propiedad declarativa `requiresApproval: true` en las definiciones del conector. Cuando el script en ejecución alcanza una llamada clasificada como crítica (por ejemplo, `await stripe.transfers.create({ amount: 50000 })` o `await cloudDb.records.bulkDelete({ ids })`):

1. **Intercepción del Proxy:** El Proxy de enlace intercepta los parámetros y detecta el requisito de aprobación previa (`requiresApproval: true`).
2. **Congelación de Estado:** El runtime congela la ejecución de la promesa asíncrona, captura el estado transaccional y asigna un identificador inmutable de ejecución (`executionId`) junto con el número de secuencia de la instrucción.
3. **Emisión de Estado Pausado:** La ejecución se suspende y devuelve al host un estado `status: paused`, remitiendo al panel de control del usuario:
   - Descripción semántica legible de la acción.
   - Parámetros exactos de la invocación.
   - Superficie de impacto estimada (*blast radius*).
4. **Resolución Interactiva:**
   - **Aprobación Humana:** Si el operador humano concede el acceso mediante la instrucción `runtime.approve({ executionId })`, el motor de ejecución restaura la secuencia mediante técnicas de repetición determinista o reanudación de corrutinas.
   - **Rechazo Humano:** Si el usuario cancela la acción mediante `runtime.reject({ executionId })`, el conector inyecta una excepción tipada (`PermissionDeniedError`) que el script puede capturar en un bloque `try/catch` para ejecutar tareas de limpieza sin haber comprometido la integridad del sistema.

---

## 4. Matriz de Compensaciones Arquitectónicas (7 Ejes)

| Eje Arquitectónico | Tool Calling Atómico Tradicional (ReAct / JSON-RPC MCP) | Code Mode (Programmatic Tool Calling) |
|:---|:---|:---|
| **1. Consumo de Tokens (Input / Output)** | **Crítico e inflacionario.** Escalamiento cuadrático $O(N^2)$ en tareas encadenadas. Las respuestas intermedias saturan el contexto. Riesgo inminente de desbordamiento en librerías extensas. | **Ultra-eficiente.** Escalamiento plano $O(1)$ sobre observaciones intermedias. Reducción empírica de 98,7% a 99,9% en tokens de entrada mediante esquemas progresivos y filtrado en memoria. |
| **2. Latencia E2E en Tareas Multi-Paso** | **Deficiente.** Induce $N$ roundtrips completos cliente-LLM a través de redes WAN. Cada paso demanda inferencia autorregresiva completa, acumulando latencias de 10 a 30 segundos en cadenas complejas. | **Óptima.** Un único ciclo de inferencia y generación de código. La orquestación corre a velocidad nativa en sandbox sobre red troncal (<2 ms por llamada de I/O). Reduce la latencia global en un 60% – 80%. |
| **3. Complejidad de Infraestructura** | **Baja.** Arquitectura sin estado del lado del host de agentes. Requiere únicamente transporte de red y serialización JSON hacia servidores MCP remotos. Sin motores de ejecución locales. | **Muy Elevada.** Exige aprovisionar sandboxes seguros de alto rendimiento (V8 Isolates o Wasmtime) con tiempos de arranque <5 ms. Demanda gateways sidecar de secretos y motores durables. |
| **4. Robustez ante Errores y Depuración** | **Alta tolerancia cognitiva.** El modelo evalúa cada respuesta anómala paso a paso en lenguaje natural, adaptando la siguiente decisión o ramificando dinámicamente sin fallos fatales. | **Frágil ante excepciones no capturadas.** Errores de sintaxis o promesas rechazadas detienen el script. Exige implementar patrones de rollback, idempotencia y buffers transaccionales de mutación. |
| **5. Seguridad y Superficie de Ataque** | **Acotada.** El modelo únicamente emite payloads JSON estructurados. Riesgo nulo de inyección de código nativo en el cliente (salvo vulnerabilidades puntuales en las herramientas remotas). | **Crítica.** Ejecución dinámica de código arbitrario. Elevada exposición a vectores de RCE, fugas de sandbox, bucles DoS y exfiltración de red ante ataques de Indirect Prompt Injection. |
| **6. Facilidad de Auditoría y Observabilidad** | **Fragmentada.** Genera múltiples trazas asíncronas independientes. La pérdida de contexto en interacciones largas dificulta la reconstrucción de la causalidad entre pasos. | **Centralizada y Determinista.** El script generado compila formalmente la intención algorítmica completa antes de ejecutarse. Inspeccionable mediante AST, firmas de código y métricas de CPU/RAM. |
| **7. Flexibilidad Semántica vs. Algorítmica** | **Superior en Juicios Semánticos.** Cada dato intermedio es procesado por el transformador, facilitando evaluaciones subjetivas, visión multimodal y clasificación cualitativa paso a paso. | **Superior en Operaciones Algorítmicas.** Óptimo para agregaciones masivas, uniones relacionales, bucles y paralelismo asíncrono. Requiere re-inferencia explícita para evaluar datos semánticos. |

---

## 5. Veredicto Técnico y Requisitos de Adopción en SaaS

### 5.1 Juicio Crítico: El Patrón Agéntico Híbrido

Code Mode **no constituye un reemplazo terminal del paradigma de Tool Calling atómico**, sino su evolución hacia un **Patrón Agéntico Híbrido (*Hybrid Agentic Pattern*)**:

- **Modo Atómico Reactivo:** Debe preservarse en:
  - Flujos exploratorios de alta entropía donde los pasos sucesivos no son anticipables.
  - Flujos de 1 o 2 pasos con cargas de respuesta ligeras (<500 tokens).
  - Decisiones que demandan razonamiento cualitativo continuo sobre lenguaje no estructurado o imágenes.
  - Procesos que exigen confirmación humana granular obligatoria en cada transición de estado.
- **Code Mode (Programmatic Execution):** Es imperativo en:
  - Flujos de trabajo con **más de 3 pasos interdependientes**.
  - Operaciones sobre APIs que devuelven volúmenes de datos superiores a **50 KB**.
  - Tareas que requieran paralelismo concurrente (`Promise.all` / `asyncio.gather`).
  - Pipelines que ejecuten transformaciones matemáticas, agrupaciones relacionales y agregaciones deterministas.

### 5.2 Los 6 Requisitos Arquitectónicos Mandatorios para Producción

Ninguna organización debe habilitar Code Mode en un entorno de producción orientado a clientes sin implementar previamente seis controles arquitectónicos fundamentales:

1. **Motor de Sandboxing Aislado con Cold Start Sub-5ms:**
   - Despliegue de un runtime basado en V8 Isolates (Deno Core o Cloudflare Workers Dynamic Loader) o motores WebAssembly (Wasmtime).
   - Arranque en frío garantizado inferior a 5 ms.
   - Cuotas estrictas de asignación de memoria heap (máximo 128 MB a 256 MB) y límites de interrupción por tiempo de CPU (deadlines de 1.000 ms a 5.000 ms) para prevenir ataques DoS.
2. **Perímetro de Red Zero-Trust con Egress Filtering:**
   - Neutralización de la conectividad de red nativa (`globalOutbound: null` a nivel de motor).
   - Toda llamada de red debe canalizarse mediante adaptadores locales a través de un proxy de salida con denegación por defecto, resolución de dominios en listas blancas y rechazo explícito de rangos de direcciones IP privadas (anti-SSRF RFC 1918).
3. **Gateway Perimetral con Inyección Opaca de Credenciales:**
   - Erradicación total de credenciales o secretos en variables de entorno accesibles por el código (`process.env`).
   - Claves maestras custodiadas en un Gateway perimetral (Sidecar) que intercepta las llamadas RPC del sandbox e inyecta cabeceras de autorización de forma transparente hacia los servicios de destino.
4. **Validador Sintáctico AST Pre-Flight:**
   - Integración de un compilador de análisis estático (`oxc_parser` o `acorn`) en la ruta crítica previa a la ejecución para vetar constructores dinámicos prohibidos (`eval`, `new Function`), bloquear métodos no autorizados y clasificar llamadas mutativas.
5. **Capa de Runtime Durable con Reversibilidad Transaccional:**
   - Arnés de orquestación capaz de pausar la ejecución de promesas ante métodos sensibles marcados con `requiresApproval`, transferir el reto de autorización a un operador humano y proporcionar capacidades declarativas de compensación (`rollback` / Rollback Hooks) para deshacer mutaciones parciales.
6. **Trazabilidad y Observabilidad Unificada:**
   - Infraestructura de telemetría distribuida (OpenTelemetry GenAI) que correlacione en una única entidad inmutable de auditoría el identificador del usuario, el código fuente generado por el modelo, el hash del árbol AST validado y los registros de ejecución emitidos por el sandbox.
