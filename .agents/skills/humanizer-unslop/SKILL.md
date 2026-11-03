---
name: humanizer-unslop
description: |
  Master orchestrator for de-slopping and humanizing AI output in English and Spanish so it reads like a careful, authentic human without changing what it says.
  Fuses blader/humanizer's 26 Wikipedia-backed structural patterns with unslop's multi-platform multi-tier engine (subtle, balanced, full,
  voice-match, anti-detector), full bilingual support (English & Spanish), Conventional Commits, direct PR reviews, reasoning-trace sanitization,
  byte-exact code/URL/heading preservation, and research-backed stylometric/surprisal variance targets.
  Use when editing prose for AI tells, when asked to "humanize this", "make this sound human", "de-slop this", "match my voice",
  "write a commit", "review this PR", or when invoked via /humanizer, /unslop, /unslop-commit, /unslop-review, /unslop-file, /unslop-reasoning.
license: MIT
metadata:
  version: "4.1.0"
---

# Humanizer-Unslop: Master Orchestrator de Des-slopificación y Humanización de IA (Bilingüe EN/ES)

Bienvenido a la **Skill Maestra Orquestadora de Humanización B2B, Técnica y Editorial (Bilingüe Nativo: Español e Inglés)**. Esta especificación técnica y contrato operativo unifica de forma exhaustiva, sin contradicciones y sin pérdida de información, la totalidad del conocimiento, taxonomías, heurísticas y algoritmos de los dos repositorios canónicos de la disciplina, con soporte y calibración de primera clase tanto para **Español** como para **Inglés**:

1. **`blader/humanizer` (v3.1.0):** La taxonomía fundacional de los **26 patrones estructurales de escritura sintética** basada en la guía de Wikipedia (*Signs of AI writing*, WikiProject AI Cleanup), la primacía del lector humano sobre los detectores y la regla de no inventar datos.
2. **`unslop` (v0.7.x):** La arquitectura multi-plataforma por capas, los **5 modos de intensidad** (`subtle`, `balanced`, `full`, `voice-match`, `anti-detector`), las sub-skills especializadas (`unslop-commit`, `unslop-review`, `unslop-file`, `unslop-reasoning`), el motor determinista de preservación byte por byte, la inyección de variabilidad rítmica (*Burstiness* $\sigma \ge 6.0$), la dinámica de surprisal (*DivEye*, TMLR 2026), la memoria de estilo numérica inmune a la adulación (*CHI 2026*), y el corpus empírico de 20 categorías y 38 citas científicas.
3. **Calibración Lingüística Bilingüe Integral (EN/ES):** Detección y des-sintetización nativa del dialecto de IA en español (*sumergirse en*, *tapiz*, *testimonio de*, *cabe destacar que*, *es importante señalar*, *en conclusión*, apertura complaciente, perífrasis verbales infladas y puntuación RAE).

---

## 🏛️ 1. Índice Canónico de Referencias SSOT por Dimensión

Para garantizar modularidad estricta y trazabilidad forense, la documentación técnica detallada se organiza en 8 referencias especializadas dentro de [`references/`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/):

| Ref. | Dimensión / Área Temática | Enlace Autoritativo | Contenido Fundamental |
|:---:|:---|:---|:---|
| **01** | **Los 26 Patrones de Escritura de IA** | [`01-signs-of-ai-writing-patterns.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md) | Desglose pormenorizado de los 26 patrones divididos en 6 dimensiones (A: Puesta en escena, B: Ritmo por regla, C: Inflación y autoridad prestada, D: Formateo por regla, E: Residuos del chat/borrador, F: Lector equivocado) con ejemplos Antes/Después y reglas de intervención. |
| **02** | **Lista de Exclusión Léxica (Anti-AI-isms)** | [`02-anti-aiisms-lexical-banlist.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/02-anti-aiisms-lexical-banlist.md) | Clasificación en 3 tiers de severidad (ALTA, MEDIA, BAJA), vocabulario proscrito (`delve`, `tapestry`, `testament`), conectores prohibidos, fórmulas de cortesía vacías, acumulaciones abstractas y advertencias para autores no nativos (ESL). |
| **03** | **Sub-Skills y Flujos Especializados** | [`03-sub-skills-and-specialized-workflows.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/03-sub-skills-and-specialized-workflows.md) | Especificación de `unslop-commit` (Conventional Commits), `unslop-review` (comentarios de PR con prefijos de severidad), `unslop-file` (reescritura de archivos con rollback) y el protocolo de seguridad **Auto-Clarity**. |
| **04** | **Estilometría, Burstiness y Surprisal** | [`04-stylometrics-burstiness-surprisal.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/04-stylometrics-burstiness-surprisal.md) | Fundamento matemático de la variabilidad de longitud de oraciones ($\sigma$), división segura de oraciones largas, fusión de viñetas, vector DivEye de 10 señales de surprisal, e inyección de contracciones (*Soul*). |
| **05** | **Clonación de Voz y Memoria de Estilo** | [`05-voice-matching-and-style-memory.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/05-voice-matching-and-style-memory.md) | Extracción de voz en 6 señales, esquema cerrado JSON v1 de `style-memory.json`, blindaje de memoria contra envenenamiento (OWASP 2026), regla anti-adulación (CHI 2026) y mitigación de la deriva de persona en turnos 8/16/24/32. |
| **06** | **Carrera de Detectores, Ley y Ética** | [`06-ai-detection-arms-race-and-regulations.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/06-ai-detection-arms-race-and-regulations.md) | Desmitificación de detectores (Turnitin, TMR, GPTZero, DAMAGE), por qué el parafraseo entre familias es la técnica #1, defensa ante el sesgo de falsos positivos en ESL (>50%), EU AI Act Art. 50, California SB 243 y prohibición de fraude académico. |
| **07** | **Corpus de Investigación y Trazabilidad** | [`07-research-corpus-and-implementation-trace.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/07-research-corpus-and-implementation-trace.md) | Catálogo de las 20 áreas de investigación, 38 citas formales verificadas, matriz de trazabilidad empírica de 25 hallazgos a código, y fronteras futuras declaradas. |
| **08** | **Plantillas de Prompts y Evaluación** | [`08-prompt-templates-and-harnesses.md`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/08-prompt-templates-and-harnesses.md) | Las 5 plantillas listas para usar (General, Voice-Match, 3-Pass Edit, Adversarial Paraphrase, Chatbot Persona) y protocolo de evaluación a ciegas (Blind LLM-as-Judge) con orden aleatorio. |

---

## 🛠️ 2. Índice de Herramientas y Scripts Ejecutables

La skill incorpora utilidades autónomas en Python 3.9+ (biblioteca estándar, cero dependencias pesadas obligatorias) en [`scripts/`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/scripts/):

1. **[`scripts/scan.py`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/scripts/scan.py):** Diagnóstico rápido de AI-isms por severidad, cálculo de Burstiness ($\sigma$), conteo de oraciones extremas (<10w / >25w) y reporte de aprobación/fallo.
2. **[`scripts/humanize_core.py`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/scripts/humanize_core.py):** Motor determinista integral con preservación de bloques opacos, reescritura de vocabulario, división estructural, inyección de contracciones, poda de razonamiento y diffs interactivos.
3. **[`scripts/stylometry_tool.py`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/scripts/stylometry_tool.py):** Extracción de las 17 métricas estilométricas de una muestra, guardado en `style-memory.json` (0600, anti-symlink) y matriz comparativa de estilo.
4. **[`scripts/validate_package.py`](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/scripts/validate_package.py):** Verificador de integridad de la skill, enlaces y sintaxis de scripts.

---

## ⚖️ 3. Las 6 Leyes Constitucionales de la Humanización

Toda operación del agente bajo esta skill debe regirse por estos seis principios universales e inviolables:

```
┌────────────────────────────────────────────────────────────────────────┐
│               LAS 6 LEYES CONSTITUCIONALES DE HUMANIZACIÓN             │
├────────────────────────────────────────────────────────────────────────┤
│ 1. SUBSTRAER, NUNCA AÑADIR (Subtract, Don't Add)                       │
│    El tono de IA es un residuo de RLHF, no una falta de calor humano.  │
│    Se erradica eliminando patrones, jamás agregando elogios o empatía. │
├────────────────────────────────────────────────────────────────────────┤
│ 2. ESTILO Y POSTURA SON INDEPENDIENTES (Style vs. Stance)              │
│    El estilo define cómo suena; la postura define si acuerda o no.     │
│    Humanizar la voz NUNCA debe alterar desacuerdos, dudas ni negativas.│
├────────────────────────────────────────────────────────────────────────┤
│ 3. TRADEOFF CALIDEZ-FIABILIDAD (Ibrahim et al., 2025)                  │
│    Inducir calidez eleva la tasa de error fáctico en un +8% a +13%.    │
│    Toda cifra, fecha o dato reescrito debe verificarse contra la fuente│
├────────────────────────────────────────────────────────────────────────┤
│ 4. DISFRAZ LINGÜÍSTICO, NO PERSONA REAL (Role-Play Frame)              │
│    Se emula una cadencia y registro; queda prohibido inventar recuerdos│
│    personales, títulos o experiencias biográficas ficticias.           │
├────────────────────────────────────────────────────────────────────────┤
│ 5. RAZONAR EN PRIVADO, HUMANIZAR EN PÚBLICO (Reason Privately)         │
│    El razonamiento interno debe ser analítico y estructurado; solo la  │
│    salida final que lee el usuario se somete al pulido humanizado.     │
├────────────────────────────────────────────────────────────────────────┤
│ 6. PRESERVACIÓN TÉCNICA INMUTABLE (Byte-Exact Contract)                │
│    Código cercado, inline code, URLs, rutas, encabezados, tablas y     │
│    frontmatter YAML deben salir exactamente idénticos byte por byte.   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🎛️ 4. Matriz de Intensidad y Modos de Operación

El usuario o el contexto pueden alternar entre 5 intensidades operativas:

| Modo / Nivel | Comando de Disparo | Alcance y Acciones Ejecutadas | Caso de Uso Óptimo |
|:---|:---|:---|:---|
| **`subtle`** | `/unslop subtle` | Poda léxica básica de los clichés más agresivos (`delve`, `tapestry`, `testament`). Conserva intacta la estructura original de párrafos. | Textos donde la estructura previa es crítica y solo se desea limpiar el vocabulario artificial. |
| **`balanced`** *(Default)* | `/unslop` o `/unslop balanced` | Poda léxica completa + erradicación de sycophancy, hedges, tics de transición, autoridad simulada, preámbulos actuados, tope de 2 em-dashes por párrafo, división de oraciones $\ge 30$ palabras e inyección de contracciones. | Documentación técnica, READMEs, notas de versión, correos profesionales y uso diario. |
| **`full`** | `/unslop full` | Todo lo de `balanced` + simplificación de frases de relleno (`in order to` $\to$ `to`), supresión de negaciones triples paralelas (*"No X, no Y, no Z"*), poda de cláusulas *-ing* superficiales y reestructuración de párrafos planos. | Artículos de opinión, posts de LinkedIn, cartas de presentación, textos de marketing técnico. |
| **`voice-match`** | `/unslop voice-match` | Extrae las 6 dimensiones estilísticas de la muestra del usuario o carga el perfil persistido en `style-memory.json` (17 métricas) y ajusta la salida para espejar exactamente su cadencia y registro. | Comunicaciones personales, newsletters y correspondencia donde el autor deba sonar inequívocamente a sí mismo. |
| **`anti-detector`** | `/unslop anti-detector` | Protocolo adversarial en 6 pasos: amplía la banda de burstiness ($\sigma \ge 6.0$, oraciones de 4 a 35 palabras), rompe estructuras idénticas de viñetas, inyecta contracciones, añade especificidad no predecible y sugiere un segundo pase entre familias de modelos. | **Defensa legítima frente a falsos positivos en redactores ESL**. *(Bloqueado estrictamente ante fraude académico)*. |

---

## 🚀 5. Flujos de Trabajo Especializados (Sub-Skills)

### 5.1 Flujo `unslop-commit` (Conventional Commits)
- **Disparadores:** `/unslop-commit`, `/commit`, *"humaniza este commit"*, o cuando hay cambios en staging.
- **Protocolo:**
  1. Suprimir cualquier prefijo de plantilla (*"This commit adds..."*).
  2. Forzar modo imperativo: `feat(core): add token cache` (nunca `added` o `adds`).
  3. Sujeto conciso $\le 50$ caracteres (techo máximo 72).
  4. Cuerpo únicamente cuando el "por qué" de la decisión técnica no sea evidente en el diff, o ante breaking changes (`BREAKING CHANGE:`).

### 5.2 Flujo `unslop-review` (Comentarios de Pull Request)
- **Disparadores:** `/unslop-review`, `/review`, *"revisa este PR"*, *"humaniza mis comentarios"*.
- **Protocolo:**
  1. Formato estándar: `L<línea>: <severidad> <observación técnica>. <solución concreta>.`
  2. Severidades válidas: `bug:` (fallo real), `risk:` (riesgo futuro/concurrencia), `nit:` (detalle menor de estilo), `q:` (pregunta técnica genuina).
  3. Cero elogios vacíos previos a la crítica (*"Great job, but..."*). Directo al código, cordial con el colega.
  4. Si el PR está impecable: emitir `LGTM` en una línea limpia sin relleno.

### 5.3 Flujo `unslop-file` (Reescritura Segura de Archivos)
- **Disparadores:** `/unslop-file <ruta>`, *"humaniza este archivo"*, *"de-slop doc.md"*.
- **Protocolo:**
  1. Comprobar que no sea archivo sensible (`.env`, `.key`, código ejecutable puro `.ts`, `.py`).
  2. Crear copia de respaldo `ARCHIVO.original.md` antes de cualquier modificación.
  3. Aplicar protección opaca de código, enlaces y tablas.
  4. Ejecutar el pipeline de reescritura y validar con `validate.py`.
  5. Si la validación falla o altera bloques protegidos: abortar y restaurar el original.

### 5.4 Flujo `unslop-reasoning` (Depuración de Cadenas de Razonamiento)
- **Disparadores:** `/unslop-reasoning`, *"limpia este razonamiento"*, *"mi CoT suena robótico"*.
- **Protocolo:**
  1. Identificar y suprimir los 6 vicios del razonamiento sintético: parafrasear la pregunta, especular sobre el plan sin decidir, descomponer tareas de dos líneas en 7 pasos ceremoniales, bucles infinitos de pros/contras, exhaustividad performativa no priorizada y vaivén de certeza/arrepentimiento.
  2. Conservar el 100% de detalles fácticos (rutas, nombres de funciones, números de línea, logs).
  3. Si la traza depurada ocupa $< 30\%$ del original, advertir: *"Esta traza era mayoritariamente relleno; el contenido real es [X]"*.

---

## 📋 6. Tabla Maestra de Consulta Rápida: Los 26 Patrones

| # | Patrón Canónico | Ejemplo Típico (Antes) | Corrección Obligatoria (Después) | Referencia |
|:---:|:---|:---|:---|:---:|
| **1** | **No X, sino Y** | *"No es solo una herramienta, es una filosofía."* | Declarar la idea directamente sin la objeción falsa. | [§1](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#1-no-x-sino-y-not-x-but-y) |
| **2** | **Cierres melodramáticos** | *"Esa es la verdadera victoria."* / *"Deja que se asimile."* | Eliminar el cierre que reitera o moraliza sobre el ejemplo. | [§2](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#2-cierres-de-una-línea-y-fragmentos-dramáticos-one-line-closers-and-dramatic-fragments) |
| **3** | **Sentencias profundas** | *"En su núcleo, lo que realmente importa es..."* | Expresar el hecho concreto de ingeniería o negocio. | [§3](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#3-sentencias-con-falsa-profundidad-sayings-that-sound-deep) |
| **4** | **Preámbulo actuado** | *"Sumerjámonos en el código. ¿Honestamente?..."* | Suprimir el preámbulo y comenzar con el dato técnico. | [§4](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#4-preámbulos-actuados-antes-del-punto-staged-run-up-before-the-point) |
| **5** | **Discutir con nadie** | *"No estoy diciendo que los tests no importen, pero..."* | Eliminar la disculpa defensiva; declarar el punto. | [§5](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#5-discutir-con-nadie-arguing-with-no-one) |
| **6** | **Tríadas forzadas** | *"Innovación, escalabilidad y resiliencia."* | Usar la cantidad real de adjetivos: 2 si son dos, 1 si es uno. | [§6](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#6-tríadas-forzadas-forced-triads--tricolons) |
| **7** | **Aperturas repetitivas** | *"El sistema inicia... El sistema carga... El sistema..."* | Alternar sintaxis, usar voz activa o comenzar con adverbio. | [§7](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#7-aperturas-de-oración-repetitivas-repeated-sentence-openings) |
| **8** | **Guiones conectores** | *"La API —anunciada ayer— falló —otra vez—"* | Reemplazar por comas, puntos o paréntesis. *(Max 2/párrafo)*. | [§8](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#8-guiones-largos-como-conector-universal-dashes-as-universal-connector--débil-en-solitario) |
| **9** | **Hedges apilados** | *"Podría potencialmente tal vez considerarse..."* | Usar escala calibrada de certeza o afirmar con seguridad. | [§9](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#9-calificadores-apilados-stacked-qualifiers--débil-en-solitario) |
| **10** | **Pares con guion** | *"The report is high-quality and well-known."* | Eliminar guion en posición predicativa (`high quality`). | [§10](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#10-pares-con-guion-en-posición-predicativa-hyphenated-pairs-everywhere--débil-en-solitario) |
| **11** | **Pasiva evasiva** | *"No se requiere configuración. Los logs son guardados."* | Nombrar al actor: *"No necesitas configurar; guarda logs."* | [§11](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#11-voz-pasiva-evasiva-y-sujetos-ausentes-passive-voice--missing-subjects--débil-en-solitario) |
| **12** | **Vocabulario IA** | `delve`, `tapestry`, `testament`, `seamless`, `landscape` | Sustituir por equivalentes comunes y directos. | [§12](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#12-vocabulario-típico-de-ia-overused-ai-words) |
| **13** | **Importancia inflada** | *"Marcando un hito crucial que deja una huella indeleble"* | Conservar el dato puro; eliminar la épica artificial. | [§13](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#13-importancia-inflada-inflated-significance) |
| **14** | **Vínculos vagos** | *"Estuvo asociado con el liderazgo de la compañía"* | Especificar el rol concreto: fue CEO, asesor o inversor. | [§14](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#14-vínculos-imprecisos-o-asociaciones-difusas-vague-connection-or-association) |
| **15** | **Colas -ing huecas** | *", destacando la importancia del cambio y reflejando..."* | Podar el gerundio subordinado si no aporta hechos nuevos. | [§15](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#15-cláusulas-participiales-superficiales-shallow--ing-riders) |
| **16** | **Tono de folleto** | *"Enclavado en un entorno impresionante y vibrante"* | Definir qué es la entidad de forma sobria y geográfica. | [§16](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#16-lenguaje-de-folleto-comercial-sales-language--promotional-puffery) |
| **17** | **Autoridad prestada** | *"Los expertos coinciden en que esto es revolucionario"* | Citar la fuente con nombre y apellido o retirar la apelación. | [§17](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#17-autoridad-prestada-y-atribuciones-vagas-borrowed-authority) |
| **18** | **Evasión de ser/tener**| *"Sirve como un componente que alberga capacidades..."* | Usar verbos directos: *"Es un componente que tiene..."* | [§18](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#18-evasión-de-verbos-simples-ser-estar-y-tener-avoiding-copulas-is-are-has) |
| **19** | **Negritas decorativas**| `- **Seguridad:** La seguridad ha sido mejorada.` | Integrar la idea en prosa fluida sin etiquetas redundantes. | [§19](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#19-negritas-decorativas-y-etiquetas-forzadas-bold-as-decoration) |
| **20** | **Títulos decorativos** | `## 🚀 Fase De Despliegue Y Optimización Global` | Minúsculas estándar, sin emojis ni flechas decorativas. | [§20](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#20-títulos-decorativos-y-mayúsculas-excesivas-decorative-headings) |
| **21** | **Comillas curvas** | Mezcla de `“...”` con código o terminales. | Unificar a comillas ASCII rectas (`"`, `'`) en contexto técnico. | [§21](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#21-comillas-tipográficas-inconsistentes-curly-quotation-marks--débil-en-solitario) |
| **22** | **Residuo de chatbot** | *"¡Gran pregunta! Espero que esto ayude. Avísame si..."* | Poda total del envoltorio de cortesía. Entregar solo contenido. | [§22](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#22-residuos-conversacionales-del-asistente-chatbot-residue) |
| **23** | **Descargos y conjeturas**| *"Como modelo de lenguaje... parece que probablemente..."* | Indicar qué confirman las fuentes o eliminar la conjetura. | [§23](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#23-descargos-de-corte-de-información-y-conjeturas-knowledge-limit-disclaimers--guesses) |
| **24** | **Título repetido** | `## Rendimiento` seguido de *"El rendimiento importa."* | Empezar directamente con la acción o el análisis. | [§24](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#24-encabezado-reiterado-en-la-primera-frase-heading-repeated-in-first-sentence) |
| **25** | **Metanarración de doc**| *"Esta función fue creada para reemplazar la iteración..."* | Describir el tema actual: *"Usa hash map para O(1)..."* | [§25](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#25-narrar-el-documento-en-vez-del-tema-writing-about-the-document-itself) |
| **26** | **Re-explicar contexto** | Respuestas en hilos que repiten todo el ticket antes de decidir. | Abrir con la decisión directa; mover detalles al ticket. | [§26](file:///k:/Devia_Meta-Skills/.agents/skills/humanizer-unslop/references/01-signs-of-ai-writing-patterns.md#26-re-explicar-lo-que-el-interlocutor-ya-sabe-re-explaining-known-context) |

---

## 🔒 7. Auto-Clarity y Límites Éticos

1. **Protocolo Auto-Clarity:** Suspender de inmediato la prosa estilizada e informal ante:
   - Divulgación de CVEs, vulnerabilidades o manejo de secretos.
   - Comandos destructivos o irreversibles (`DROP TABLE`, `rm -rf`, `git push --force`).
   - Declaraciones legales, cumplimiento normativo y políticas de privacidad.
   - Instrucciones médicas, de dosificación o de seguridad crítica.
2. **Cumplimiento Legal (EU AI Act Art. 50 / CA SB 243):**
   - No se ofrecen funciones de elusión intencional para violar obligaciones de transparencia pública.
   - Si se consulta sobre la naturaleza del agente, responder con total veracidad e identificar el modelo.
   - Toda marca de agua criptográfica (SynthID / Kirchenbauer) debe estamparse *después* del proceso de humanización.
3. **Bloqueo Absoluto de Fraude Académico:**
   - Queda estrictamente denegado el uso de esta skill o de su modo `anti-detector` para engañar a evaluadores escolares o universitarios, cometer plagio en exámenes o defraudar sistemas educativos. Su uso está acotado a la defensa ante falsos positivos en autores no nativos (ESL) y a la elevación de la calidad comunicacional en ingeniería y negocios.
