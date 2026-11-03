# Referencia SSOT: Lista Maestra de Exclusión Léxica y Gramatical (Anti-AI-isms Ban List)

Esta referencia compila y clasifica exhaustivamente el catálogo léxico, sintáctico y conectivo de los llamados "AI-isms" (residuos post-entrenamiento de alineación RLHF), combinando la taxonomía de `unslop` (categorías de severidad ALTA, MEDIA y BAJA) con las especificaciones de `blader/humanizer` y Wikipedia (*Signs of AI Writing*).

---

## 1. Los Tres Niveles de Severidad

Para evitar falsos positivos y mantener la precisión del texto, las reglas se dividen en tres estratos:

| Severidad | Criterio de Disparo | Acción Operativa |
|:---|:---|:---|
| **ALTA (High)** | Casi nunca justificado en prosa natural contemporánea; delator seguro con 1 aparición. | Reemplazo o eliminación inmediata obligatoria. |
| **MEDIA (Medium)** | Constituye delator solo cuando concurren varios términos o en registros inadecuados. | Sustituir si hay acumulación; evaluar contexto técnico. |
| **BAJA (Low)** | Aceptable con moderación; delator únicamente por saturación o repetición rítmica. | Variar sintaxis si se repite en menos de 300 palabras. |

---

## 2. Nivel ALTO: Delación Inmediata (Single Occurrence Flag)

### 2.1 Vocabulario de Firma Sintética (Signature AI Vocabulary)

Términos con sobre-representación estadística masiva en textos de LLMs:

| Expresión IA | Reemplazo Sugerido en Contexto General | Nota de Contexto Técnico Legítimo |
|:---|:---|:---|
| `delve / delves / delving / delved` | analizar, examinar, explorar, revisar, ver | Eliminar la forma *"delve into"*; usar *"analizar"*. |
| `tapestry` (figurativo) | mezcla, combinación, conjunto, integración | Prohibido como metáfora social o técnica. |
| `testament to` | muestra de, prueba de, evidencia de | *"stands as a testament"* → *"demuestra"*. |
| `bustling` | activo, concurrido, ocupado, concurrido | Falso adjetivo de ambientación turística/urbana. |
| `vibrant` | dinámico, activo, vivo, encurrido | Cliché decorativo. |
| `realm (of)` | campo, sector, área, disciplina | Válido únicamente en literatura fantástica. |
| `navigate` (metafórico) | resolver, gestionar, superar, afrontar | Conservar solo en navegación marítima, satelital o GPS. |
| `harness (verb)` | aprovechar, utilizar, canalizar, emplear | Cliché de marketing. |
| `leverage (verb)` | usar, aplicar, apoyarse en, aprovechar | Sustituir siempre por *"usar"* o *"utilizar"*. |
| `multifaceted` | diverso, variado, complejo | Cliché de relleno descriptivo. |
| `underscores (verb)` | muestra, evidencia, destaca, prueba | Conservar únicamente el caracter literal `_` en código. |
| `paradigm shift` | cambio importante, giro, transformación | Metáfora agotada desde 1995. |
| `treasure trove` | fuente valiosa, archivo, conjunto | Expresión publicitaria artificial. |
| `labyrinth / labyrinthine` | complejo, intrincado, enredado | Dramatización innecesaria. |
| `myriad / myriad of` | muchos, numerosos, múltiples | Reemplazar por *"muchos"* o *"diversos"*. |
| `plethora (of)` | gran cantidad, abundancia, exceso | A menudo mal utilizado como sinónimo de *"muchos"*. |
| `ever-evolving / ever-changing` | cambiante, en evolución, dinámico | Relleno introductorio. |
| `game-changer / game-changing` | cambio fundamental, hito, avance | Conservar únicamente en análisis de deportes o juegos. |
| `pivotal / crucially / crucial` | clave, central, determinante, importante | Usar solo ante decisiones críticas reales. |
| `robust` (no técnico) | sólido, fiable, seguro, estable | Mantener solo en contextos técnicos estrictos (código, redes). |
| `whimsical` | peculiar, lúdico, excéntrico | Uso artificial en descripciones narrativas. |
| `meticulous / meticulously` | cuidadoso, riguroso, detallado | *"carefully"* o simplemente omitir el adverbio. |
| `seamless / seamlessly` | fluido, sin fricción, directo, continuo | El cliché corporativo más recurrente de los LLMs. |
| `unparalleled` | extraordinario, notable, destacado | Exageración publicitaria infundada. |
| `cutting-edge / state-of-the-art` | moderno, avanzado, reciente, actual | Salvo que se justifique con benchmarks comparativos. |
| `revolutionize(s/d/ing)` | transformar, cambiar, modificar | Afirmación hiperbólica infundada. |
| `transformative` | importante, de gran escala, mayor | Cliché inflacionario. |
| `uncharted territory / waters` | terreno nuevo, área inexplorada | Cliché dramático. |
| `nuanced` (como comodín) | detallado, específico, sutil | Suele usarse para eludir emitir un criterio claro. |
| `synergy / synergies / synergize` | beneficios compartidos, colaboración | Jerga de presentación corporativa vacía. |
| `nestled in / within` | situado en, ubicado en, entre | Cliché de guía turística; dejar solo la preposición. |
| `rich heritage / steeped in tradition` | historia, tradición | Pura retórica turística; simplificar. |

### 2.2 Conectores y Fórmulas Introductorias Prohibidas

Frases que articulan párrafos o introducen argumentos sin añadir contenido:

- `It's important to note that...` → *Eliminar y declarar el dato directamente.*
- `It's worth noting / mentioning that...` → *Eliminar.*
- `It's crucial / essential to remember...` → *Eliminar.*
- `In conclusion, / To summarize, / To conclude,` → *Eliminar el marcador; la conclusión debe deducirse del texto.*
- `In summary, / Overall,` → *Eliminar al inicio de párrafo.*
- `Ultimately,` *(como arranque de párrafo final)* → *Eliminar.*
- `Furthermore, / Moreover, / Additionally,` *(al inicio de oración)* → *Eliminar o reestructurar.*
- `In today's fast-paced world...` → *Pisar con "Hoy" o eliminar.*
- `In the ever-evolving landscape of...` → *Eliminar de raíz.*
- `When it comes to [tema]...` → *Reemplazar por el sujeto directo.*
- `Let's dive in / Dive into...` → *Eliminar.*
- `Unlock the power of / Unleash the potential of...` → *Eliminar la metáfora publicitaria.*
- `At the heart of / At its core...` → *Declarar el principio directamente.*
- `A deep dive into...` → *Reemplazar por "análisis de", "estudio de" o "guía de".*
- `Whether you're X, Y, or Z, ...` *(fórmula tripartita de apertura)* → *Reemplazar por el caso principal.*

### 2.3 Cortesías y Envoltorios de Chatbot

- `Great question! / That's an excellent question / What a thoughtful question`
- `I hope this helps! / I hope this answers your question!`
- `Feel free to ask if you have any more questions`
- `Let me know if you need any further clarification`
- `Certainly! / Of course! / Absolutely! / Sure!` *(como primer vocablo de respuesta)*
- `As of my last update / My knowledge cutoff is...` *(salvo en respuesta explícita sobre capacidades)*

---

## 3. Nivel MEDIO: Delación por Combinación (Tell in Combination)

### 3.1 Relleno de Incertidumbre y Prudencia Defensiva (Hedging Filler)

Términos que diluyen la contundencia de afirmaciones válidas:
- `might`, `perhaps`, `possibly`, `arguably`, `could be seen as`, `some would argue`, `in many ways`, `to some extent`, `relatively`.

> **Escalera de Incertidumbre Calibrada:**
> Si existe duda genuina, reemplazar los hedges vagos por niveles de probabilidad calibrados:
> `Improbable` → `Plausible` → `Probable` → `Muy probable` → `Casi seguro`.
> *(Linguistic Verbal Uncertainty, arXiv:2505.23854: supera a las calibraciones numéricas por ~10% de AUROC).*

### 3.2 Empatía Actuada y Simulación Terapéutica

Frases que simulan afecto sin respaldo humano real:
- `I understand how you feel...`
- `That must be really difficult...`
- `Remember, you're not alone...`
- `It's completely understandable that...`

> [!WARNING]
> **Tradeoff Calidez-Fiabilidad (Ibrahim et al., 2025):** Entrenar o inducir calidez en un modelo incrementa su tasa de error fáctico en un **+8% a +13%** y dispara la condescendencia acrítica (*sycophancy*) en disputas fácticas en un **58.19%**. Mantener la neutralidad técnica siempre.

### 3.3 Verbos de Relleno Corporativo / Consultoría

- `foster / fostering` → crear, construir, desarrollar
- `facilitate` → ayudar, permitir, hacer posible
- `enable` → permitir, dejar
- `optimize` (fuera de compiladores o bases de datos) → mejorar, ajustar
- `streamline` → simplificar, agilizar
- `empower` → capacitar, dar acceso a
- `elevate` (metafórico) → mejorar, subir de nivel
- `curate` (fuera de museos o arte) → seleccionar, organizar

### 3.4 Acumulación de Sustantivos Abstractos

Señalar cualquier oración que apile 3 o más de los siguientes términos:
*insights, solutions, strategies, opportunities, capabilities, experiences, journeys, perspectives, considerations, implications, synergies, dimensions*.

---

## 4. Nivel BAJO: Válidos con Moderación (Flag on Repetition)

### 4.1 Adverbios Conectivos en "-mente" al Inicio de Oración

- `Importantly,` *(De manera importante,)*
- `Interestingly,` *(Curiosamente,)*
- `Notably,` *(Notablemente,)*
- `Remarkably,` *(Sorprendentemente,)*
- `Essentially,` *(Esencialmente,)*
- `Fundamentally,` *(Fundamentalmente,)*
- `Significantly,` *(Significativamente,)*

*Umbral tolerado:* Máximo 1 por cada 500 palabras. Alertar ante repetición en oraciones contiguas.

### 4.2 Intensificadores Vagos

- `very`, `really`, `quite`, `rather`, `truly`, `incredibly`.
*Umbral tolerado:* Máximo 3 por cada 200 palabras.

---

## 5. Delatores Tipográficos y de Formato

1. **Saturación de Guiones Largos (`—`):** Límite máximo de 2 em-dashes por párrafo en prosa ordinaria. Prohibido su uso como reemplazo sistemático de la subordinación o el punto.
2. **Coma de Oxford en Tríadas de Palabras IA:** Doble delación cuando acompaña estructuras *"X, Y, and Z"* donde X, Y y Z son adjetivos sinónimos.
3. **Comillas Tipográficas en Código o Shell:** Uso de comillas curvas (`“ ” ‘ ’`) en lugar de comillas rectas ASCII (`" '`) en comandos, flags o rutas.
4. **Inyección de Caracteres Invisibles (Anti-ZWSP):** Queda terminantemente prohibido insertar espacios de ancho cero (`U+200B`), thin spaces o homóglifos para burlar detectores. Son vectores de ofuscación detectables forensemente y violan la integridad del dato.

---

## 7. Catálogo Específico de AI-isms en Idioma Español (Spanish AI Slop Lexicon)

Los modelos de lenguaje alineados por RLHF (ChatGPT, Claude, Gemini, Llama) reproducen en español un dialecto sintético característico, resultado de traducciones directas de *prompts* de alineación en inglés y sobre-entrenamiento en textos corporativos neutros. Este catálogo define los delatores específicos para español:

### 7.1 Nivel ALTO: Vocabulario de Delación Inmediata en Español

| Expresión IA en Español | Reemplazo Humano Directo | Causa Raíz / Cliché |
|:---|:---|:---|
| `sumergirse en / adentrarse en / ahondar en` | analizar, explorar, examinar, ver | Calco directo de *"delve into"*. Falsa profundidad. |
| `el rico tapiz de / un tapiz de` | la mezcla de, la combinación de, el conjunto de | Calco directo de *"tapestry"*. Metáfora vacía. |
| `se erige como un testimonio de / es un testimonio de` | demuestra, muestra, prueba que | Calco de *"stands as a testament to"*. Pomposidad artificial. |
| `un faro de (esperanza / innovación)` | un referente, un ejemplo | Calco de *"beacon of"*. Cliché retórico. |
| `aprovechar al máximo / apalancar` | usar, aplicar, apoyarse en | Calco de *"leverage/harness"*. Jerga corporativa. |
| `en el vertiginoso mundo de / en el acelerado mundo de` | hoy, en el sector de, en | Calco de *"in today's fast-paced world"*. Relleno intro. |
| `en la era digital actual / en un mundo cada vez más...` | hoy, actualmente | Relleno introductorio genérico sin sustancia. |
| `cambio de paradigma` | giro importante, transformación real | Metáfora desgastada. |
| `auténtico tesoro / tesoro oculto` | recurso valioso, archivo | Calco de *"treasure trove"*. |
| `un antes y un después` | un hito, un avance notable | Afirmación inflada sin justificación. |
| `pieza angular / piedra angular` | clave, base, pilar central | Abuso de *"cornerstone / pivotal"*. |
| `de vanguardia / de última generación` | moderno, reciente, avanzado | Calco de *"cutting-edge / state-of-the-art"*. |
| `revolucionar / revolucionando / transformador` | transformar, modificar, mejorar | Hiperbólica infundada. |
| `desbloquear el potencial de / desatar el potencial` | aprovechar, habilitar, potenciar | Calco de *"unlock the potential"*. |
| `embarcarse en un viaje hacia` | comenzar, iniciar, trabajar en | Calco de *"embarking on a journey"*. |
| `fomentar una cultura de` | promover, crear, impulsar | Calco de *"foster a culture of"*. |
| `a la perfección / de manera fluida / sin fricciones` | bien, directamente, sin problemas | Calco de *"seamlessly"*. |
| `enclavado en / anidado en` | situado en, ubicado en, en | Calco de *"nestled in"*. |
| `marcar la diferencia` | aportar valor, ser relevante | Frase hecha publicitaria. |
| `un sinfín de / infinidad de` | muchos, diversos | Calco de *"myriad of"*. |

### 7.2 Fórmulas de Inicio y Conectores Prohibidos en Español

Frases que los LLMs emplean mecánicamente para ganar tiempo de computación o articular párrafos sin aportar contenido:

- `Es importante destacar que...` → *Eliminar y enunciar el dato directamente.*
- `Cabe destacar que... / Cabe señalar que... / Cabe mencionar que...` → *Eliminar.*
- `Es fundamental tener en cuenta que... / Es esencial recordar que...` → *Eliminar.*
- `Vale la pena mencionar que... / Vale destacar que...` → *Eliminar.*
- `Es menester señalar que...` → *Eliminar arcaísmo forzado.*
- `En conclusión, / En resumen, / Para concluir, / En definitiva,` → *Eliminar marcador conclusivo.*
- `A modo de cierre, / En suma,` → *Eliminar.*
- `Asimismo, / Por ende, / En este sentido, / Por consiguiente,` *(al arranque de cada párrafo)* → *Variar sintaxis o suprimir el conector.*
- `Cuando se trata de [tema]...` → *Reemplazar por el sujeto directo.*
- `Dicho esto, / Ahora bien,` *(usado de forma reiterada)* → *Moderar a máximo 1 cada 600 palabras.*

### 7.3 Cortesías y Servilismo de Chatbot en Español

- `¡Excelente pregunta! / ¡Gran pregunta! / ¡Qué buena pregunta!` → *Suprimir de raíz.*
- `¡Por supuesto! / ¡Claro que sí! / ¡Sin duda alguna! / ¡Con mucho gusto!` *(al inicio de respuesta)* → *Suprimir.*
- `¡Espero que esto te sea de ayuda! / ¡Espero haberte ayudado!` → *Suprimir.*
- `No dudes en preguntarme si tienes alguna duda / Si necesitas más ayuda, avísame.` → *Suprimir.*
- `Espero que te encuentres bien / Espero que este mensaje te encuentre bien.` → *Suprimir en respuestas técnicas.*

### 7.4 Desinflado de Perífrasis Sintéticas en Español (Soul Simplification)

La IA en español abusa de rodeos verbales en lugar de verbos concretos. Simplificar sistemáticamente:

| Perífrasis Inflada de IA | Forma Humana Directa |
|:---|:---|
| `es capaz de procesar / es capaz de hacer` | puede procesar / puede hacer / hace |
| `llevar a cabo una investigación` | investigar / hacer una investigación |
| `dar comienzo a` | iniciar, comenzar |
| `con el propósito de / con el fin de` | para |
| `debido al hecho de que` | porque, ya que |
| `en el caso de que` | si |
| `un total de 25 prospectos` | 25 prospectos |
| `juega un papel clave en` | es clave en, influye en |
| `poner de relieve` | mostrar, destacar |
| `hacer entrega de` | entregar |
| `proceder a la ejecución` | ejecutar |

### 7.5 Ortopedia y Puntuación en Español

1. **Signos de Apertura Obligatorios (`¿` y `¡`):** La IA tiende a omitir los signos de apertura por contagio del inglés (*"Cómo funciona esto?"* en vez de *"¿Cómo funciona esto?"*). En español culto formal son obligatorios.
2. **Abuso del Guion Largo (`—`):** Los LLMs anglófonos usan em-dashes por doquier. En español, el guion largo solo se usa para incisos aclaratorios muy específicos; su abuso delata traducción automática o generación por IA. Usar comas o paréntesis.
3. **Mayúsculas Estilo Título Inglés (*Title Case*):** La IA suele poner mayúscula inicial a cada palabra de un encabezado (*"Guía De Buenas Prácticas"*). En español solo lleva mayúscula la primera palabra (*"Guía de buenas prácticas"*).
