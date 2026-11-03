# Referencia SSOT: Corpus de Investigación y Trazabilidad de Implementación

Esta referencia compila el inventario completo de las **20 dimensiones de investigación académica**, las **38 citas científicas autoritativas** y la **matriz de trazabilidad empírica** que conecta cada hallazgo teórico con su implementación física en el código y reglas del sistema.

---

## 1. Mapa de las 20 Dimensiones de Investigación

| Cat. | Dimensión Temática | Lente Primaria de Análisis | Hallazgo / Métrica Cuantitativa Clave |
|:---:|:---|:---|:---|
| **01** | **Prompt Engineering & Humanización** | Técnicas subtractivas | DIPPER reduce la detección de DetectGPT del 70.3% al 4.6%. Reducción de slop de $\sim 90\%$. |
| **02** | **RLHF y Alineación de Recompensas** | Causa raíz de los AI-isms | Singhal et al.: la longitud explica la mayor parte del sesgo de RLHF. LIMA: 1.000 ejemplos de calidad $\approx$ GPT-4 en 43% de casos. |
| **03** | **Diseño de Personas y Carácter** | Estabilidad del tono | La personalidad se degrada en $\sim 8$ turnos. CoSER-70B: 75.8% en carácter. |
| **04** | **Calidad del Lenguaje Natural** | Métricas generativas | $\sigma$ de longitud de oración humana $\sim 8.2$ vs. GPT-4o $\sim 4.1$. Sampler Min-P (ICLR 2025 Oral). |
| **05** | **Detección y Evasión de Texto** | Carrera armamentista | StealthRL: 97.6% ASR; caída de AUROC de 0.79 a 0.43. Liang et al.: $>50\%$ falsos positivos en TOEFL. |
| **06** | **Razonamiento Chain-of-Thought** | Trazas cognitivas | DeepSeek-R1-Zero (AIME 71.0%). Disociación entre pensamiento interno y prosa pública (*"Reason privately, humanize publicly"*). |
| **07** | **Inteligencia Emocional y Empatía** | Calibración afectiva | Oxford Internet Institute 2025: La inducción de calidez genera un $+8\%\text{ a }+13\%$ de tasa de error fáctico. |
| **08** | **Sistemas de Diálogo Conversacional** | Latencia y turnos | Meta de $\sim 200\text{ ms}$ entre turnos (Stivers et al.). Caída del 39% en rendimiento tras diálogos multi-turno. |
| **09** | **Sesgo, Ética y Regulación** | Marco jurídico | EU AI Act Art. 50 (sanciones de €15M o 3% facturación). California SB 243 sobre agentes sintéticos. |
| **10** | **Transferencia de Estilo y Voz** | Replicación autoral | TinyStyler (800M) supera a GPT-4 en transferencia de autoría. Los perfiles de rechazo superan a los de preferencia. |
| **11** | **Teoría de la Mente (ToM)** | Cognición social | GPT-4o en FANToM All*: 0.8% acierto (humanos 87.5%). Scaffolding SimpleToM eleva de 49.5% a 93.5%. |
| **12** | **Arquitecturas Cognitivas** | Memoria y reflexión | Reflexion (NeurIPS 2023): 91% en HumanEval vs. GPT-4 80%. CoALA: taxonomía de memoria en 4 estratos. |
| **13** | **Antropomorfismo y Percepción** | Reacción del usuario | HumT/DumT: los usuarios prefieren respuestas menos humanas en tareas técnicas. Crolic et al.: la empatía simulada irrita al usuario enojado. |
| **14** | **Escritura Creativa y Narrativa** | Estructuras expresivas | Las historias de LLMs muestran de 3 a 10 veces menor creatividad divergente. Instruction-tuning como cuello de botella. |
| **15** | **Papers Académicos de Humanización** | Benchmarks y auditorías | Adversarial Paraphrasing: caída de 98.96% en TPR de Fast-DetectGPT. DivEye (TMLR 2026): varianza de surprisal. |
| **16** | **Herramientas de Código Abierto (OSS)** | Ecosistema GitHub | `blader/humanizer` (14.5k stars), `antislop-sampler`, `GradEscape` (139M supera a DIPPER 11B). |
| **17** | **Casos de Estudio de la Industria** | Resultados reales | Reversión de Klarna; Brynjolfsson: $+34\%$ en productividad para agentes novatos pero $\sim 0\%$ para expertos. |
| **18** | **Herramientas Comerciales de Evasión** | Paisaje de producto | Mercado de $\sim 150$ herramientas. Auditoría DAMAGE: disparidad brutal entre publicidad y realidad. |
| **19** | **Pensamiento Agéntico Autónomo** | Slop en razonamiento | Project Vend; HumanLLM. Identificación de los 6 patrones de slop en cadenas de descomposición lógica. |
| **20** | **Memoria y Personalización Continua** | Persistencia | LongMemEval: caída de 30–60% en precisión con historiales largos. MIT/Penn State: perfiles de texto libre disparan sycophancy. |

---

## 2. Matriz de Trazabilidad: Hallazgo Científico ➔ Implementación de Código

| # | Hallazgo Científico | Fuente Primaria | Mecanismo de Implementación | Ubicación en el Código / Reglas |
|:---:|:---|:---|:---|:---|
| **1** | La condescendencia (*sycophancy*) es el fallo primario de RLHF; la humanización debe restar, no añadir calidez. | Sharma et al. (ICLR 2024), SycEval (AIES 2025). | Lista `SYCOPHANCY` en bucle hasta convergencia (elimina aperturas apiladas). | `scripts/humanize_core.py` (función `humanize_deterministic`). |
| **2** | La acumulación de guiones largos (`—`) es un delator estilométrico de primer orden. | Cat 04, Cat 05. | Límite estricto de 2 em-dashes por párrafo con cómputo separado para listas. | `scripts/humanize_core.py` (`_cap_em_dashes_per_paragraph`). |
| **3** | Conectores como *"Furthermore"*, *"Moreover"* son pegamento sintético de ensayo escolar. | Cat 01, Cat 04. | Lista `TRANSITION_TICS` anclada a inicio de línea o tras puntuación final. | `scripts/humanize_core.py` (`TRANSITION_TICS`). |
| **4** | El vocabulario cliché (*delve, tapestry, testament*) es universal en todos los LLMs. | Wikipedia *Signs of AI Writing*, Cat 18. | Diccionario `STOCK_VOCAB` con guardas de contexto para preservar usos literales. | `scripts/humanize_core.py` (`STOCK_VOCAB`). |
| **5** | Los preámbulos dubitativos (*"It's important to note"*) son relleno post-entrenamiento. | Cat 02, Cat 15. | Expresiones regulares `HEDGING_OPENERS` que podan la frase y su coma acompañante. | `scripts/humanize_core.py` (`HEDGING_OPENERS`). |
| **6** | El balance performativo (*", however,"* tras cada afirmación) simula falsa neutralidad. | Cat 02, Cat 04. | `PERFORMATIVE`: colapsa `", however,"` en punto y seguido; suprime `"However, "` inicial. | `scripts/humanize_core.py` (`PERFORMATIVE`). |
| **7** | La uniformidad en la longitud de oraciones es la señal #1 que leen los detectores. | Cat 04, Cat 05 (Binoculars, Fast-DetectGPT). | Métrica de Burstiness ($\sigma$) en validador y división de oraciones $\ge 30$ palabras. | `scripts/humanize_core.py` (`structural.py`, `validate.py`). |
| **8** | Entrenar o inducir calidez eleva la tasa de error fáctico en un $+8\%\text{ a }+13\%$. | Ibrahim, Hafner & Rocher (2025, arXiv:2507.21919). | Principio #3 (Tradeoff calidez-fiabilidad) y protocolo **Auto-Clarity** para seguridad. | `SKILL.md` (Principio #3), `references/03-...md`. |
| **9** | El parafraseo entre diferentes familias de modelos neutraliza el 82.5% de detectores. | TempParaphraser (EMNLP 2025), Cheng (NeurIPS 2025). | Recomendación explícita de segundo pase entre familias al agotar la escalera de modos. | `SKILL.md` (Modo Anti-Detector Paso 6). |
| **10** | Los detectores tienen $>50\%$ de falsos positivos en autores no nativos (TOEFL). | Liang et al. (*Patterns* 2023, arXiv:2304.02819). | Declaración de propósito defensivo en Boundaries y prohibición de fraude académico. | `SKILL.md` (Boundaries), `references/06-...md`. |
| **11** | La distinción entre uso y mención lingüística debe preservarse (*"delve"* en comillas). | Cat 04 (Lógica analítica). | Regex `QUOTED_PROSE` y protección mediante placeholders opacos antes del filtrado. | `scripts/humanize_core.py` (`_protect`, `_restore`). |
| **12** | El código cercado, inline, comandos, URLs y tablas deben ser byte-idénticos. | Requisito de fidelidad técnica. | Sistema de protección por capas: YAML ➔ fences ➔ tablas ➔ citas ➔ enlaces ➔ URLs. | `scripts/humanize_core.py` (`_protect`, `_restore`). |
| **13** | La humanización jamás debe incrementar los AI-isms respecto al texto de entrada. | Cat 04, Cat 18. | Validador bidireccional que aborta si el recuento residual aumenta tras el proceso. | `scripts/humanize_core.py` (`validate.py`). |
| **14** | Las fórmulas de autoridad (*"Fundamentally"*, *"At its core"*) simulan gravedad sin dato. | Cat 02, Cat 05. | Regex `AUTHORITY_TROPES` activadas en modos `balanced` y `full`. | `scripts/humanize_core.py` (`AUTHORITY_TROPES`). |
| **15** | La narración del propio documento (*"Let's dive in"*) es metaprocesal. | Cat 04 (Slop Evader). | Regex `SIGNPOSTING` que suprime la introducción y deja actuar al contenido. | `scripts/humanize_core.py` (`SIGNPOSTING`). |
| **16** | Las frases de relleno (*"in order to"*, *"due to the fact that"*) inflan el registro. | Cat 04, Cat 14. | Reemplazos en `FILLER_PHRASES` activados en modo `full` (`in order to` ➔ `to`). | `scripts/humanize_core.py` (`FILLER_PHRASES`). |
| **17** | Las negaciones triples (*"No guesswork, no bloat, no surprises"*) son clichés de IA. | Cat 05. | Regex `NEGATIVE_PARALLELISM` que suprime el tricolon de negaciones sin verbo. | `scripts/humanize_core.py` (`NEGATIVE_PARALLELISM`). |
| **18** | La frecuencia de contracciones en IA es 0.00 vs. 0.17 en humanos. | Paneru (arXiv:2604.11687, 2026). | Inyección de 18 contracciones auxiliares y 12 cópulas en `soul.py`. | `scripts/humanize_core.py` (`humanize_soul`). |
| **19** | Las revisiones con LLMs neutralizan en un $\sim 70\%$ la voz del autor (*Blandification*). | arXiv:2603.18161, Rallapalli et al. (2026). | Cláusula directiva obligatoria **ANTI-BLANDIFICATION** en los prompts de reescritura. | `references/08-...md` (Templates). |
| **20** | Las preferencias en texto libre en memoria incrementan la adulación y sycophancy. | MIT / Penn State (CHI 2026, Barcelona). | `style_memory.py` almacena única y exclusivamente 17 métricas numéricas cerradas. | `scripts/stylometry_tool.py`, `references/05-...md`. |
| **21** | La persistencia de memoria es un riesgo de seguridad de primer nivel (OWASP 2026). | OWASP Agentic Top 10 (2026), Rehberger. | Rechazo de enlaces simbólicos, tope de 64 KB y permisos `0600` en archivos de perfil. | `scripts/stylometry_tool.py`. |
| **22** | La consistencia de tono se degrada en $>30\%$ tras 8 a 12 turnos conversacionales. | HorizonBench (arXiv:2604.17283), RMTBench. | Disparo de recordatorios de re-anclaje a los turnos 8, 16, 24 y 32 de la sesión. | `SKILL.md` (Anti-Detector Paso 7). |
| **23** | La varianza de surprisal intra-documental es la señal primaria de humanidad (DivEye). | Ganapathi et al. (TMLR 2026, arXiv:2509.18880). | Cálculo del vector DivEye de 10 señales vía distilgpt2 y proxies deterministas. | `references/04-...md`, `scripts/stylometry_tool.py`. |
| **24** | Las trazas de pensamiento de razonadores (CoT) contienen su propio catálogo de slop. | Turpin et al. (NeurIPS 2023), s1 (EMNLP 2025). | Poda de 6 formas de envoltorios XML y secciones markdown con exportación a `.reasoning.md`. | `scripts/humanize_core.py` (`strip_reasoning_traces`). |
| **25** | La supresión de marcas de agua vulnera las obligaciones de transparencia legal. | EU AI Act Art. 50 (agosto 2026), California SB 243. | Rechazo explícito de funciones de eliminación de marcas; aviso de estampar marca post-unslop. | `SKILL.md` (Boundaries), `references/06-...md`. |

---

## 3. Brechas Honestas y Fronteras Futuras de Investigación

El sistema documenta transparentemente lo que **NO** intenta resolver en la capa de post-procesamiento:

1. **Manipulación del Decodificador en Tiempo de Inferencia:** Técnicas a nivel de sampler como Min-P, XTC, DRY, top-n$\sigma$ o contrastive decoding son inaccesibles desde un plugin de post-procesamiento o API externa; requieren control del motor de inferencia (vLLM / llama.cpp).
2. **LoRAs de Estilo Hiper-Específicas:** Modelos estilo TinyStyler o PEFT-LoRA ad-hoc superan a los prompts en imitación fina de autor, pero demandan pipelines de entrenamiento GPU no aptos para ejecuciones instantáneas sin costo ($0.00).
3. **Control del Presupuesto de Razonamiento Oculto:** El presupuesto de tokens latentes (Latent CoT) pertenece al motor del proveedor; aquí solo se sanitizan las trazas expuestas en texto visible.
