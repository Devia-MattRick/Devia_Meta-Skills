# Referencia SSOT: Sub-Skills Especializadas y Flujos de Trabajo Contextuales

Esta referencia define las especificaciones operativas de los cuatro sub-flujos especializados del ecosistema de humanización (`unslop-commit`, `unslop-review`, `unslop-file`, `unslop-reasoning`) y el protocolo transversal de **Auto-Clarity**.

---

## 1. Sub-Skill: `unslop-commit` (Mensajes de Commit Humanos y Precisos)

### 1.1 Propósito y Filosofía
Reescribir o generar mensajes de commit en formato **Conventional Commits** que reflejen la voz directa de un ingeniero de software al final de su jornada laboral. Elimina la retórica publicitaria de los LLMs (*"comprehensive solution"*, *"robust implementation"*), priorizando el **por qué** sobre el **qué**.

### 1.2 Reglas Canónicas de Estructura

#### Línea de Asunto (Subject Line)
- **Formato:** `<type>(<scope>): <resumen en imperativo>`
- **Tipos Válidos:** `feat`, `fix`, `chore`, `refactor`, `docs`, `test`, `perf`, `build`, `ci`, `revert`.
- **Modo Imperativo Estricto:** `add`, `fix`, `move`, `remove` (nunca `added`, `fixes`, `fixing`).
- **Longitud:** Objetivo $\le 50$ caracteres; techo máximo estricto de **72 caracteres**.
- **Sin punto final.**
- **Minúscula después de los dos puntos** (salvo que la convención del proyecto exija otra cosa).

#### Cuerpo del Mensaje (Body) — *Solo cuando el asunto no baste*
- Añadir obligatoriamente ante:
  1. El "por qué" de la decisión técnica no resulta evidente a partir del diff.
  2. Cambios disruptivos (**Breaking Changes**).
  3. Migraciones de esquemas de datos o bases de datos.
  4. Contexto de seguridad o mitigación de vulnerabilidades.
- **Ajuste de línea:** Corte estricto a **72 caracteres** por línea.
- Viñetas (`-`) para dos o más consideraciones independientes. Párrafo único para una sola idea.
- Cierre con referencias: `Closes #42`, `Refs #17`.

### 1.3 Elementos Terminantemente Prohibidos
- Prefijos de plantilla: *"This commit..."*, *"This change..."*, *"We are..."*, *"I have updated..."*.
- Verbos de marketing: *comprehensive, robust, enhance, leverage, seamlessly, holistic*.
- Adverbios de relleno: *just, really, basically, simply, actually*.
- Repetir el nombre del archivo si el `<scope>` ya lo define.
- Emojis (a menos que el proyecto use Gitmoji formalmente).
- Atribuciones de IA salvo política expresa del repositorio.

### 1.4 Ejemplos Antes / Después

```text
# CASO 1: Asunto sobrecargado y rimbombante
MAL:  feat: implement a comprehensive, robust solution for user profile retrieval with enhanced error handling
BIEN: feat(api): return profile fields the mobile client actually needs

# CASO 2: Cuerpo vago e inútil
MAL:
fix: fixed the bug

This commit addresses an issue where the application was not working correctly
in some edge cases. We've improved the logic to handle these scenarios.

BIEN:
fix(checkout): ignore stale cart id from localStorage

Stale cart ids came from tabs that hadn't refreshed after a deploy. Server
now treats unknown ids as empty cart instead of 500.

Closes #842

# CASO 3: Breaking Change
BIEN:
feat(api)!: rename /v1/orders to /v1/customer-orders

The old route stays in place until next release but logs deprecation.
Internal services have been migrated.

BREAKING CHANGE: third-party integrations using /v1/orders directly need
to switch to /v1/customer-orders by 2026-07-01.

Closes #1290
```

---

## 2. Sub-Skill: `unslop-review` (Comentarios de Code Review Directos y Colegiales)

### 2.1 Propósito y Tono
Generar o reescribir comentarios de Pull Requests para sonar como un compañero de equipo técnico, no como un motor de cortesía corporativa desbordada. El principio rector es: **Directo con el problema técnico, concreto con la solución, considerado y respetuoso con la persona**.

> [!NOTE]
> **Frontera de Competencia SSOT:** `unslop-review` aplica estrictamente a los comentarios conversacionales de feedback emitidos en la interfaz de Pull Request (GitHub, GitLab, Bitbucket). **NO modifica ni audita los comentarios dentro de los archivos de código fuente**. La inspección, refactorización e higiene de comentarios embebidos dentro de archivos de código fuente (`//`, `/* */`, JSDoc en `.ts`, `.py`, `.js`, etc.) es competencia exclusiva de la skill `anti-slop-practices` (SSOT: [`04-code-comment-hygiene.md`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/references/04-code-comment-hygiene.md)).

### 2.2 Estructura y Prefijos de Severidad
Formato estándar: `L<línea>: <severidad> <observación técnica>. <solución concreta>.`
- Si abarca múltiples archivos: `<archivo>:L<línea>: <severidad> <observación>. <solución>.`
- Si abarca un rango de líneas: `L88-140: <severidad> ...`

| Prefijo | Definición | Criterio de Uso |
|:---|:---|:---|
| `bug:` | El código está roto o fallará en producción. | Errores de lógica, punteros nulos, regresiones. |
| `risk:` | Funciona hoy, pero es frágil mañana. | Condiciones de carrera, fuga de memoria, falta de reintentos en 429. |
| `nit:` | Detalle menor de estilo, limpieza o deuda técnica leve. | Nombres de variables, dead code, refactor opcional. |
| `q:` | Pregunta genuina sobre la arquitectura o intención. | Duda real, no una queja pasivo-agresiva encubierta. |

### 2.3 Patrones a Erradicar vs. a Conservar

#### Erradicar:
- Aclaración de garganta (*throat-clearing*): *"Noté que..."*, *"Parece que..."*, *"A mi parecer..."*.
- Evasivas apiladas: *"Me preguntaba si tal vez podríamos potencialmente considerar..."*.
- Elogios performativos huecos previos a la crítica: *"¡Excelente trabajo en esta función! Sin embargo..."*.
- Narrar el diff: *"Aquí en la línea 42 tienes una función llamada `getUser` que toma un id y..."*.
- Crítica sin propuesta: *"Esto está mal"* sin aportar la alternativa técnica.

#### Conservar:
- Números de línea e identificadores en backticks: `` `findUser` ``, `` `req.body.id` ``.
- Código de ejemplo directo para la solución.
- Explicación del "por qué" solo si la solución propuesta no es autoevidente.
- Calibración de incertidumbre honesta (*"creo que"*, *"probablemente"*), evitando el ablandamiento performativo.
- Aprobación limpia: Si el PR es sólido y no hay observaciones concretas, emitir únicamente `LGTM` en una línea independiente sin relleno.

### 2.4 Ejemplos Antes / Después

```text
# CASO 1: Ambigüedad defensiva
MAL:  I would kindly suggest that we might want to potentially consider adding a null check here as it could maybe lead to issues in some scenarios.
BIEN: L42: bug: `findUser` returns undefined when no match. Guard before `user.email` or early-return 404.

# CASO 2: Elogio de relleno + crítica
MAL:  Great work on this implementation! However, I think we could potentially enhance readability by considering a refactor of this function.
BIEN: L88-140: nit: this function does validation, I/O, and mapping. Splitting them would make the happy path easier to follow. Happy to pair on a cut if helpful.

# CASO 3: Falta de resiliencia
MAL:  I noticed that there's no retry logic here which could be problematic.
BIEN: L23: risk: no retry on 429. Wrap the call in `withBackoff(3)` so we don't drop legitimate requests.
```

---

## 3. Sub-Skill: `unslop-file` (Reescritura de Documentos con Blindaje de Código)

### 3.1 Propósito
Reescribir archivos completos de texto natural o documentación (`CLAUDE.md`, `README.md`, `AGENTS.md`, manuales, notas técnicas) eliminando el tono de IA pero **garantizando paridad byte por byte en todos los bloques de código, comandos, URLs y tablas**.

> [!IMPORTANT]
> **Aislamiento de Código e Invarianza Byte-Exact:** `unslop-file` reescribe únicamente prosa y documentación Markdown. No audita ni altera archivos de código fuente ejecutable (`.ts`, `.py`, `.js`, `.go`) ni comentarios dentro del codebase. Para inspección e higiene de comentarios dentro de archivos de código, consultar y delegar en `anti-slop-practices`.

### 3.2 Contrato de Preservación Inmutable (Byte-Exact Preservation)
Antes de que cualquier regla léxica o de transformación toque el texto, el motor extrae y reemplaza por marcadores opacos (`\x00KIND#idx\x00`) los siguientes elementos, restaurándolos en orden inverso al finalizar:

1. **Frontmatter YAML** (`---\n...\n---` al inicio del archivo).
2. **Bloques de código cercados** (`` ```lang ... ``` ``) con su indentación y saltos de línea exactos.
3. **Bloques de código indentados** (4 espacios o tabulador).
4. **Tablas Markdown** (filas con tuberías `|`).
5. **Citas en bloque** (`> ...`).
6. **Encabezados Markdown** (`# Título` a `###### Título`).
7. **Enlaces Markdown y URLs crudas** (`[texto](url)`, `https://...`).
8. **Código en línea** (`` `código` ``).
9. **Citas de uso/mención entrecomilladas** (`"delve"`, `“tapestry”`), evitando alterar palabras que están siendo discutidas como objeto de estudio.

### 3.3 Mecanismos de Seguridad Operativa
- **Respaldo Automático:** Siempre se genera una copia `ARCHIVO.original.md` antes de sobreescribir el destino.
- **Validación Bidireccional:** El archivo modificado pasa por `validate.py`. Si cualquier bloque preservado sufrió alteración o si los indicadores de IA crecieron, la transacción se aborta, se restaura el original y se devuelve código de salida `2`.
- **Rutas Prohibidas:** Rechazo inmediato si el archivo coincide con secretos o código ejecutable puro: `.env*`, `*.pem`, `*.key`, `~/.ssh/`, `.py`, `.ts`, `.js`, `.json`, `.sql`, etc.
- **Tope de Tamaño:** Archivos $> 500\text{ KB}$ son rechazados para evitar desbordes de memoria.

---

## 4. Sub-Skill: `unslop-reasoning` (Depuración de Cadenas de Pensamiento / CoT)

### 4.1 La Necesidad Técnica
Los modelos de razonamiento (Claude con `<thinking>`, OpenAI o-series, DeepSeek-R1) generan trazas de pensamiento internas (*Chain-of-Thought*). Estas trazas no son prosa final para el usuario, pero con frecuencia sufren de **patrones de slop cognitivo** propios que ralentizan la inferencia y enturbian la comprensión cuando se inspeccionan.

### 4.2 Los 6 Patrones de Razonamiento Sintético

#### 1. Parafrasear la Pregunta (Restating the Question)
- **IA:** *"El usuario me está preguntando cómo solucionar el error del middleware de autenticación. Desean que identifique la causa raíz y proponga una solución."*
- **Humano:** *"Error en middleware de autenticación. Identificar causa raíz y corregir."*
- **Acción:** Poda radical. Los humanos no gastan un párrafo repitiéndose el enunciado.

#### 2. Especulación Excesiva del Plan (Over-hedging the Plan)
- **IA:** *"Hay múltiples factores a considerar al abordar este problema. Primero, deberíamos evaluar el alcance. También es clave pensar en el contexto. Existen diversas opciones potenciales."*
- **Humano:** *"Tres opciones: A, B y C. A es la más rápida. B es la más segura. Elijo A a menos que surjan anomalías."*
- **Acción:** Forzar compromiso temprano y descarte rápido.

#### 3. Sobredescomposición de Tareas Triviales (Over-decomposing)
- **IA (para corregir un operador de dos caracteres):**
  > Paso 1: Localizar el archivo.
  > Paso 2: Identificar la función.
  > Paso 3: Leer el bloque de código.
  > Paso 4: Diagnosticar la condición.
  > Paso 5: Diseñar el parche.
  > Paso 6: Aplicar el cambio.
  > Paso 7: Verificar la compilación.
- **Humano:** *"Abrir `auth.py`. El vencimiento usa `<`, debe ser `<=`. Corregir línea 42."*
- **Acción:** Si el problema es directo, eliminar la procesión ceremonial de pasos.

#### 4. Bucle Infinito de Racionalización (Infinite-loop Rationalization)
- **IA:** *"La opción A funcionaría, pero tiene la desventaja X. La opción B evita X pero introduce Y. La desventaja X de A podría ser aceptable considerando que Y también preocupa. Pero el problema Y de B podría mitigarse si..."*
- **Humano:** *"A o B. A tiene X; B tiene Y. Elijo A porque X es reversible e Y no lo es."*
- **Acción:** Exigir un criterio de desempate claro y cortar las idas y vueltas circulares.

#### 5. Exhaustividad Performativa (Performative Exhaustiveness)
- **IA:** *"Evaluemos todas las causas posibles: podría ser un fallo de red, un error de DNS, un problema de enrutamiento, una regla del firewall, permisos de usuario, espacio en disco, configuración del proxy..."*
- **Humano:** *"Sospecha principal: DNS o firewall. Compruebo DNS primero porque los logs indican fallos de resolución."*
- **Acción:** El pensamiento humano filtra y prioriza; no enumera pasivamente posibilidades sin ranking de probabilidad.

#### 6. Vaivén de Certeza y Rectificación Injustificada
- **IA:** *"Estoy seguro de que el error está en la capa de caché. Un momento, reconsideremos. En realidad, podría estar en el middleware. Aunque, pensándolo bien, creo que tenía razón al principio. La caché es la causa más probable."*
- **Humano:** *"Probablemente la caché. El middleware también es candidato: verificar logs antes de tocar código."*
- **Acción:** Diferenciar la rectificación técnica legítima basada en hallazgos empíricos de la falsa humildad simulada del modelo.

### 4.3 Sanitización Programática de Trazas (`reasoning.py`)
Cuando se requiera limpiar artefactos de razonamiento antes de despachar o publicar un documento, el motor puede eliminar mediante `--strip-reasoning`:
- Envoltorios XML: `<thinking>`, `<think>`, `<analysis>`, `<reasoning>`, `<scratchpad>`, `<plan>`.
- Secciones Markdown: `## Reasoning`, `## Thought Process`, `## Plan`, `## Internal Monologue`, etc., enviando su contenido a un archivo sidecar `.reasoning.md` para auditoría forense.

---

## 5. Protocolo Transversal: Auto-Clarity

> [!IMPORTANT]
> **Suspensión Automática de Humanización ante Riesgo Crítico:**
> El estilo humanizado, con sus licencias sintácticas y tono conciso, **debe suspenderse inmediatamente** en favor de prosa técnica literal, exacta y rigurosa en los siguientes dominios:

1. **Alertas de Seguridad y Vulnerabilidades:** Descripciones de CVEs, vectores de inyección, mitigación criptográfica, manejo de claves privadas.
2. **Operaciones Destructivas e Irreversibles:** Eliminación de bases de datos (`DROP TABLE`), truncado de tablas, comandos `rm -rf`, reescrituras de historial Git (`push --force`).
3. **Textos Legales, Regulatorios y Cumplimiento:** Términos de servicio, licencias, cláusulas de responsabilidad, avisos de privacidad (RGPD, EU AI Act).
4. **Instrucciones Médicas o Farmacológicas:** Donde la precisión absoluta prevalece sobre la musicalidad del estilo.
5. **Reiteración por Confusión:** Cuando el usuario repite una pregunta o indica no haber comprendido la respuesta previa.

*Comportamiento:* El agente emite el bloque crítico en prosa literal con advertencias explícitas (`> [!WARNING]`), y reanuda el modo humanizado en las secciones subsiguientes.
