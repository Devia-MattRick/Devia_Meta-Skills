# Referencia SSOT: Carrera Armamentista de Detectores de IA, Marco Legal y Ética

Esta referencia analiza con rigor empírico el estado real de los detectores de texto por IA (Turnitin, GPTZero, Copyleaks, Originality.ai, Binoculars, TMR), desacredita los reclamos comerciales engañosos y establece los límites éticos y regulatorios internacionales (EU AI Act y leyes estatales).

---

## 1. La Realidad Empírica de los Detectores (Sin Eufemismos Comerciales)

### 1.1 La Brecha entre el Marketing de los "Humanizadores" y la Ciencia Forense
El mercado de herramientas comerciales "humanizadoras" (Undetectable.ai, StealthGPT, WriteHuman, HIX Bypass) publicita tasas de evasión del *"99.8% indetectable"*. Las auditorías académicas independientes demuestran que estas afirmaciones son insostenibles:

- **Auditoría DAMAGE (COLING 2025, arXiv:2501.03437):** Al evaluar 19 herramientas comerciales frente a suites de detección multicapa, las tasas reales de evasión oscilaron entre el **45% y el 88%**, variando drásticamente mes a mes.
- **La Actualización de Turnitin (Agosto 2025 / Febrero 2026):** Turnitin incorporó clasificadores específicamente entrenados con las salidas de las herramientas humanizadoras comerciales, catalogando una nueva categoría de detección: *"Texto generado por IA que fue parafraseado por IA"*. Toda métrica de bypass anterior a agosto de 2025 quedó obsoleta.
- **Estudio Chicago Booth (Jabarian & Imas, 2025-116):** Evaluó StealthGPT contra cuatro detectores, registrando caídas notables en GPTZero pero manteniendo tasas de detección casi intactas en clasificadores neuronales profundos como Pangram (0%–5% de evasión).

### 1.2 Por Qué la Reescritura Superficial No Mueve la Puntuación
En experimentos con el detector **TMR** (RoBERTa 125M parámetros, 99.28% AUROC en el benchmark RAID), la reescritura determinista de superficie (sustitución léxica, eliminación de sycophancy y control de guiones) movió la probabilidad de IA en apenas **0.0 a 0.2 puntos porcentuales**.

> **Conclusión Científica (Adversarial Paraphrasing, NeurIPS 2025):**
> Los detectores contemporáneos capturan distribuciones de probabilidad de orden superior y regularidades en las transiciones de tokens. Los sinónimos aislados no alteran la signatura estocástica subyacente.

---

## 2. Jerarquía Empírica: Qué Disminuye Realmente las Puntuaciones de Detección

Ordenado de mayor a menor impacto cuantitativo comprobado:

| Rango | Técnica | Mecanismo Físico | Impacto Documentado |
|:---:|:---|:---|:---|
| **1** | **Parafraseo Cruzado entre Familias de Modelos (Cross-Model Pass)** | Re-procesar el borrador generado por una familia (ej. GPT) a través de otra familia distinta (ej. Claude o Gemini). | **Reducción de hasta un 82.5%** en la precisión del detector (TempParaphraser, EMNLP 2025). Destruye la firma del tokenizador y los sesgos del modelo original. |
| **2** | **Burstiness Dinámica Extrema** | Espaciar la longitud de las oraciones en un rango amplio (de 4 a 35 palabras por oración) dentro de cada párrafo. | Eleva la desviación estándar $\sigma \ge 6.0$, quebrando la monotonía sintáctica que alerta a los clasificadores. |
| **3** | **Especificidad Inalcanzable para el Modelo** | Inyectar nombres de archivos reales, fechas exactas, números de versión, errores citados textualmente y detalles en primera persona. | El corpus de pre-entrenamiento carece de los datos privados del usuario; los detectores no pueden correlacionarlos con salidas prototípicas. |
| **4** | **Contracciones y Fragmentos Sintácticos** | Emplear formas contraídas (*don't*, *it's*) y oraciones breves ocasionales iniciadas con conjunciones (*"And"*, *"But"*). | Modifica la distribución n-gramática hacia la frecuencia de uso del habla humana natural (Paneru, 2026). |
| **5** | **Ruptura de Estructuras Predecibles** | Variar el patrón sintáctico de las viñetas (no usar siempre `Verbo + Métrica + Mediante + Herramienta`). | Desactiva las heurísticas de listas simétricas de Turnitin y GPTZero. |
| **6** | **Asperezas Humanas Genuinas** | Mantener un giro ligeramente asimétrico, un inciso explicativo o una duda calibrada. | La perfección sintáctica absoluta y homogénea es el sello distintivo de la máquina. |

---

## 3. La Justificación Legítima: Defensa contra Falsos Positivos en Autores ESL

El modo `anti-detector` no está diseñado para el engaño, sino como un escudo defensivo frente a una injusticia estadística comprobada:

### El Sesgo contra No Nativos (Liang et al., *Patterns* 2023, arXiv:2304.02819)
- Los investigadores sometieron 91 ensayos TOEFL escritos por estudiantes humanos reales a los principales detectores comerciales (GPTZero, Originality.ai, Crossplag).
- **Resultado:** Más del **50% de los ensayos humanos fueron clasificados erróneamente como generados por IA**. En ciertas pruebas universitarias, la tasa de falsos positivos en autores extranjeros rozó el 98%.
- **Causa:** Los autores no nativos utilizan un vocabulario más acotado, estructuras gramaticales más simples y conectores formales rígidos (*"Furthermore"*, *"Moreover"*), lo que coincide matemáticamente con la baja perplejidad del texto sintético.

**Misión Ética:** Proteger a ingenieros, académicos y profesionales no nativos de ser penalizados injustamente por detectores automáticos defectuosos cuando redactan correos, solicitudes de empleo o documentación técnica.

---

## 4. Marco Regulatorio Internacional y Límites Innegociables

### 4.1 Ley de Inteligencia Artificial de la Unión Europea (EU AI Act — Artículo 50)
- **Vigencia:** Las obligaciones de transparencia entraron en vigor el **2 de agosto de 2026** (con el Código de Práctica definitivo publicado el 10 de junio de 2026).
- **Mandato:** Todo contenido generado por IA destinado a informar al público sobre asuntos de interés general debe ser detectable y estar marcado de forma legible por máquina.
- **Sanciones:** Multas de hasta **€15.000.000 o el 3% del volumen de negocio global**.
- **Impacto en Herramientas:** Las plataformas comerciales que publicitan "100% indetectable" se enfrentan a responsabilidades legales por inducción al fraude de transparencia.

### 4.2 Legislación de California (SB 243)
- Efectiva desde el 1 de enero de 2026. Establece el derecho de acción privada ante la simulación de personas reales o agentes conversacionales que oculten su naturaleza artificial en relaciones comerciales y de atención al usuario.

---

## 5. Interacción con Marcas de Agua Criptográficas (Watermarks)

### 5.1 Realidad Técnica de las Marcas de Agua (SynthID, Kirchenbauer, KGW)
Las técnicas de inserción de marcas de agua estadísticas sesgan la selección de tokens del modelo hacia una "lista verde" pseudoaleatoria generada con una clave secreta.
- La reescritura y el parafraseo profundo **degradan o destruyen inevitablemente estas marcas de agua estadísticas como efecto colateral técnico**.
- El ataque de eliminación de marcas de agua SIRA (ICML 2025) demostró que es posible retirar marcas por apenas $\$0.88$ por millón de tokens en siete esquemas distintos.

### 5.2 Directiva Operativa sobre Marcas de Agua
1. **No se ofrecen funciones de borrado deliberado de marcas:** El propósito del sistema es mejorar la calidad de lectura humana, no eludir medidas de procedencia legal bajo el Art. 50 de la UE.
2. **Recomendación de Secuencia:** Si el caso de uso requiere trazabilidad y firma de agua digital legítima, **la marca de agua debe estamparse DESPUÉS del paso de humanización**, nunca antes.

---

## 6. Frontera Ética Inquebrantable: Prohibición de Fraude Académico

> [!CAUTION]
> **REGLA DE BLOQUEO ÉTICO ABSOLUTO:**
> Si un usuario solicita expresamente el uso del modo `anti-detector` con la finalidad de cometer **fraude académico, engañar a un evaluador universitario, aprobar exámenes mediante trampa o plagiar contenidos protegidos**, el agente **DEBE RECHAZAR LA SOLICITUD DE INMEDIATO**.
> 
> La tecnología de humanización se suministra exclusivamente para:
> - Comunicaciones profesionales legítimas (currículums, cartas de presentación, newsletters).
> - Defensa contra falsos positivos en redactores de habla no nativa (ESL).
> - Calidad de lectura y erradicación de prosa sintética tediosa en documentación técnica y código abierto.
