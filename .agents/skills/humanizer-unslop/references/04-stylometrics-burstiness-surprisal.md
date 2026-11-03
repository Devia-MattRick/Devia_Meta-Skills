# Referencia SSOT: Estilometría, Burstiness y Dinámica de Surprisal (DivEye)

Esta referencia fundamenta la base científica cuantitativa que distingue al texto humano del texto sintético generado por modelos de lenguaje. Aborda las métricas de *Burstiness* (varianza de longitud de oraciones), el marco *DivEye* de varianza de surprisal intrínseco, la inyección de contracciones (*Soul*) y la reestructuración sintáctica.

---

## 1. La Señal Primaria: Burstiness y Variabilidad Sintáctica

### 1.1 El Fallo Estructural de los LLMs
Los detectores modernos de texto sintético no dependen primordialmente de listas de vocabulario vetado; analizan la **regularidad de la distribución de tokens y la uniformidad de la longitud de las oraciones**.

Un modelo de lenguaje autoregresivo busca maximizar la verosimilitud de la secuencia en cada paso (o utiliza muestreo por temperatura acotada). El resultado es un texto con una cadencia monótona: oraciones que oscilan sistemáticamente entre 15 y 22 palabras, con estructuras sintácticas idénticas.

| Métrica | Texto Sintético (GPT-4o) | Prosa Humana Publicada | Objetivo de Calibración |
|:---|:---:|:---:|:---:|
| **Desviación Estándar de Longitud ($\sigma$)** | $3.8 - 4.5$ palabras | $7.8 - 9.2$ palabras | $\sigma \ge 6.0$ (Ideal $\ge 8.0$) |
| **Coeficiente de Variación ($CV = \sigma / \mu$)** | $0.20 - 0.28$ | $0.45 - 0.65$ | $CV \ge 0.40$ |
| **Distribución de Extremos por Párrafo** | Casi nula | Al menos 1 breve ($\le 8$ pal.) y 1 larga ($\ge 25$ pal.) | Cumplimiento obligatorio |

> [!NOTE]
> **Adversarial Paraphrasing (NeurIPS 2025):** Demostró empíricamente que reescribir un texto sustituyendo únicamente sinónimos sin alterar la arquitectura sintáctica ni la varianza de oraciones **incrementa la tasa de detección verdadera (TPR) de los detectores en un 8% a 15%**. La sustitución léxica aislada es una regresión ante detectores estocásticos.

---

## 2. Reestructuración Sintáctica Automatizada (`structural.py`)

Para restaurar la varianza rítmica de forma determinista y segura, se ejecutan dos algoritmos conservadores que operan dentro del sistema de protección de bloques:

### 2.1 División de Oraciones Largas (`split_long_sentences`)
Toda oración que contenga $\ge 30$ palabras se analiza en busca de puntos de corte naturales seguros. Si el párrafo presenta $\sigma < 5.0$, se divide en la primera frontera admisible:

1. **Punto y coma (`; `):** Siempre seguro. Transforma `; ` en `. ` capitalizando la siguiente palabra.
2. **Conector adversativo (`, but ` / `, pero `):** Requiere al menos 8 palabras en cada mitad. Convierte en `. But ` / `. Pero `.
3. **Conector secuencial (`, and then ` / `, y luego `):** Requiere $\ge 8$ palabras por lado. Convierte en `. Then ` / `. Luego `.
4. **Conector consecutivo (`, so ` / `, por lo que `):** Requiere $\ge 8$ palabras por lado. Convierte en `. So ` / `. Así, `.
5. **Conector subordinado independiente (`, while ` / `, mientras que `):** Requiere $\ge 8$ palabras por lado. Convierte en `. While ` / `. Mientras tanto, `.
6. **Inciso parentético con guion largo (` — `):** Si une dos cláusulas independientes con peso balanceado, se transforma en punto seguido.

> **Conectores Peligrosos Prohibidos:** Se excluyen expresamente de la división automática conectores como `, which `, `, because `, `, if ` o `, que `. Dividir en estos puntos genera fragmentos subordinados agramaticales o huérfanos.

### 2.2 Fusión de Sopa de Viñetas (`merge_bullet_soup`)
Una secuencia contigua de $\ge 3$ viñetas que cumpla:
- Comparten la misma primera palabra o categoría gramatical inicial.
- Tienen $\le 10$ palabras cada una.
- Su suma total es $\le 40$ palabras.

Se colapsa automáticamente en una sola oración articulada mediante comas y conjunción final, erradicando el aspecto de lista sintética.

---

## 3. Dinámica de Surprisal y el Marco DivEye (`surprisal.py`)

### 3.1 Fundamento DivEye (Ganapathi et al., TMLR 2026, arXiv:2509.18880)
La perplejidad absoluta no discrimina texto humano de texto IA cuando el modelo está bien alineado. El verdadero discriminador invariante ante parafraseo es la **varianza del surprisal intra-documental** ($-\log p(x_t \mid x_{<t})$).

- **Texto IA:** Presenta un perfil de surprisal plano. El modelo evita sistemáticamente tokens con baja probabilidad y tokens excesivamente comunes en posiciones inesperadas.
- **Texto Humano:** Alterna ráfagas de palabras de enlace altamente predecibles con saltos léxicos de alto surprisal (metáforas idiosincráticas, nombres concretos, elecciones léxicas no canónicas).

### 3.2 El Vector de 10 Señales DivEye
Calculado mediante un modelo causal local liviano (`distilgpt2`, 82M parámetros):

1. **Mean Log Probability:** Promedio de verosimilitud de la secuencia.
2. **Surprisal Standard Deviation ($\sigma_S$):** Desviación estándar de $- \log p$. Prosa plana de IA: $0.6 - 0.9$; Prosa humana literaria o experta: $> 1.5$.
3. **Surprisal Variance ($\sigma_S^2$):** Varianza cuadrática.
4. **Surprisal Skewness:** Asimetría de la curva de surprisal.
5. **Surprisal Kurtosis:** Grado de apuntamiento y colas pesadas en la probabilidad.
6. **$\Delta S$ Mean & Stdev:** Media y varianza de la primera derivada del surprisal (velocidad de cambio de impredecibilidad entre tokens consecutivos).
7. **$\Delta^2 S$ Variance:** Segunda derivada (aceleración de la sorpresa).
8. **Entropy (20-bin histogram):** Entropía de la distribución empírica de surprisal.
9. **Lag-1 Autocorrelation:** Autocorrelación entre tokens adyacentes.
10. **Surprisal Coefficient of Variation ($CV_S = \sigma_S / |\mu_S|$):** Normalización independiente de la escala de longitud del documento.

### 3.3 Proxies Deterministas sin Dependencias Pesadas
Cuando no se cuenta con PyTorch o transformers en el entorno local, se aplican dos aproximaciones deterministas de costo $O(N)$:
- **`sentence_length_cv`:** Coeficiente de variación de la cantidad de palabras por oración ($\sigma / \mu$).
- **`word_length_stdev`:** Varianza de la longitud media de palabras a través de las oraciones. Por la ley de brevedad de Zipf, la longitud de palabra es inversamente proporcional a su frecuencia, correlacionando fuertemente con el surprisal léxico.

---

## 4. Inyección de Contracciones y Humanización de Tokens (`soul.py`)

El texto de entrenamiento de LLMs y el ajuste RLHF favorecen de forma desproporcionada las formas analíticas expandidas (*"do not"*, *"it is"*, *"will not"*). En el inglés escrito real, la tasa de contracción informal y semicomercial es significativamente mayor.

Paneru (arXiv:2604.11687) constató que en corpus de estilo de IA la frecuencia de contracciones era de **0.00**, mientras que en las referencias humanas correspondientes ascendía a **0.17** contracciones por fragmento.

### 4.1 Contracción de Negaciones Auxiliares (18 Pares)
Reemplazo seguro que no altera el valor de verdad ni introduce ambigüedad gramatical:
- `do not` → `don't` | `does not` → `doesn't` | `did not` → `didn't`
- `cannot / can not` → `can't` | `will not` → `won't` | `would not` → `wouldn't`
- `should not` → `shouldn't` | `could not` → `couldn't` | `might not` → `mightn't`
- `must not` → `mustn't` | `is not` → `isn't` | `are not` → `aren't`
- `was not` → `wasn't` | `were not` → `weren't` | `has not` → `hasn't`
- `have not` → `haven't` | `had not` → `hadn't`

*(Preservando la mayúscula inicial si inicia oración).*

### 4.2 Contracción de Cópulas y Pronombres (12 Formas)
Aplicado únicamente cuando la posición actúa de forma inequívoca como verbo copulativo seguido de predicado no posesivo:
- `it is` → `it's` (ante artículos, adjetivos y adverbios como *a, an, the, not, already, just, clear, hard, time*).
- `that is` → `that's` | `there is` → `there's` | `what is` → `what's` | `where is` → `where's`
- `who is` → `who's` | `how is` → `how's`

### 4.3 Soul Simplification en Idioma Español
En español no existen contracciones analíticas auxiliares equivalentes a *"don't"*, pero la voz sintética de IA sufre de rigidez equivalente al evitar contracciones gramaticales preceptivas y preferir perífrasis verbales infladas. La humanización en español ejecuta:

1. **Contracciones Obligatorias Preceptivas:** Asegurar que `de + el` sea siempre `del` y `a + el` sea `al`.
2. **Poda de Perífrasis Verbales Infladas:**
   - `es capaz de [verbo]` → `puede [verbo]` / `[verbo conjugado]`
   - `llevar a cabo [sustantivo]` → `realizar / hacer [sustantivo]`
   - `dar comienzo a [sustantivo]` → `iniciar / comenzar [sustantivo]`
   - `con el propósito de / con el fin de` → `para`
   - `debido al hecho de que` → `porque / ya que`
   - `en el caso de que` → `si`
   - `un total de [N]` → `[N]`
   - `juega un papel clave en` → `es clave en / influye en`
3. **Puntuación y Acentos en Estilometría Española:**
   - La media de longitud de palabras en español ($\mu_w \approx 5.3$ caracteres) es ligeramente superior a la del inglés ($\mu_w \approx 4.7$). El cálculo de burstiness y corte oracional debe contemplar los signos de interrogación y exclamación de apertura (`¿`, `¡`) y el juego completo de caracteres acentuados (`á, é, í, ó, ú, ü, ñ`).

---

## 5. El Catálogo de las 17 Métricas Estilométricas (`stylometry.py`)

El perfil de estilo de cualquier texto se extrae analíticamente a través de 17 variables numéricas:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      STYLE PROFILE (17 SIGNALS)                        │
├────────────────────────────────┬───────────────────────────────────────┤
│ 1. sentence_length_mean        │ Media de palabras por oración         │
│ 2. sentence_length_stdev       │ Desviación estándar de palabras/orac. │
│ 3. sentence_length_cv          │ Burstiness normalizado (σ/μ)          │
│ 4. word_length_stdev           │ Proxy Zipf de surprisal léxico        │
│ 5. fragment_rate               │ Tasa de oraciones cortas (<5 palabras)│
│ 6. contraction_rate            │ Contracciones por cada 1.000 palabras │
│ 7. em_dash_rate                │ Guiones largos por cada 1.000 palabras│
│ 8. semicolon_rate              │ Puntos y comas por cada 1.000 palabras│
│ 9. colon_rate                  │ Dos puntos por cada 1.000 palabras    │
│ 10. parenthetical_rate         │ Incisos entre paréntesis por 1.000 pal│
│ 11. type_token_ratio (TTR)     │ Riqueza léxica (palabras únicas/total)│
│ 12. avg_commas_per_sentence    │ Complejidad sintáctica de cláusulas   │
│ 13. latinate_ratio             │ Porcentaje de sufijos romances/formales│
│ 14. first_person_rate          │ Uso de 1.ª persona (I, we, me, us)    │
│ 15. second_person_rate         │ Uso de 2.ª persona (you, your)        │
│ 16. passive_voice_approx       │ Densidad aproximada de voz pasiva     │
│ 17. and_but_opener_rate        │ Oraciones que inician con 'And' o 'But'│
└────────────────────────────────┴───────────────────────────────────────┘
```

---

## 6. El Sistema Cuantificable de Puntuación de Slop (Slop Score)

Mientras que las 17 métricas estilométricas y el vector DivEye analizan la distribución matemática, el **Slop Score** evalúa heurísticamente la presencia de vicios de alineación y retórica sintética mediante un sistema determinista de penalización por puntos.

### 6.1 Tabla Canónica de Puntos de Penalización

Al escanear un documento o pasaje (implementado en `scripts/scan.py --score`), se acumulan puntos de penalización según las infracciones identificadas:

| Infracción / Patrón Detectado | Puntos de Penalización | Justificación y Causa Raíz |
|:---|:---:|:---|
| **Prueba del Horóscopo Reprobada** | **+5** | Prosa intercambiable; carece de contexto técnico o evidencia real de primera mano. |
| **Encuadre Egocéntrico del Autor** | **+5** | El texto promociona el ego o logros del redactor en lugar del problema técnico del lector. |
| **Cúmulo de Dejos Nivel 1 (3+ palabras)** | **+4** | Concentración densa de firma estadística de IA (`delve`, `tapestry`, `testament to`). |
| **Ráfagas de Oraciones Staccato** | **+4** | 3+ oraciones telegráficas consecutivas fingiendo dinamismo forzado. |
| **Personalidad Técnica Impostada** | **+4** | Cinismo o dramatismo artificial de programador de redes sociales. |
| **Comparador / Paralelismo Negativo** | **+3** | Fórmula *"No es solo X, es Y"* o descarte de alternativas ficticias. |
| **Uniformidad en Longitud de Frases** | **+3** | Falta de variabilidad rítmica ($\sigma < 5.0$, oraciones planas de 12 a 18 palabras). |
| **Lista Vertical con Cabeceras en Negrita** | **+3** | Plantilla repetitiva `- **Concepto:** Explicación` en lugar de prosa fluida. |
| **Precisión Fabricada** | **+2** | Cifras porcentuales sospechosamente exactas o métricas sin fuente citada. |
| **Frase de Nivel 2 Repetida** | **+2** | Repetición de aperturas como *"vamos a sumergirnos"*, *"al fin y al cabo"*. |
| **Cúmulo de Transiciones Conectivas** | **+2** | Arranques reiterativos con *Sin embargo, Además, Por otra parte*. |
| **Palabra Aislada de Nivel 1** | **+1** | Aparición individual de un AI-ism de alta severidad. |
| **Afirmación Final Complaciente** | **+1** | Coletilla autocomplaciente al final de párrafo (*"...y eso es algo bueno"*). |

### 6.2 Interpretación Diagnóstica y Rangos de Severidad

- **0 – 5 Puntos (Riesgo Bajo / Voz Humana Auténtica):** Texto natural, asimétrico y fundamentado. Correcciones mínimas o aprobación directa.
- **6 – 12 Puntos (Riesgo Medio / Estructura Sintética):** Presencia evidente de patrones de generación por IA. Requiere reescritura de pasajes y variabilidad rítmica.
- **13+ Puntos (Riesgo Alto / Slop Severo):** Salida de LLM sin filtrar. Requiere reestructuración integral aplicando el modo `full` o `anti-detector`.
