# Anti-Slop: Especificación de Redacción, Copywriting e Higiene de Textos

> Especificación autoritativa para detectar, puntuar y reescribir patrones de escritura generados por IA (slop). Parte del Sistema Definitivo Anti-Slop.
> Integra investigación empírica lingüística, el proyecto Wikipedia AI Cleanup y detección estructural avanzada de patrones.

---

## 1. La Prueba de Oro: La Prueba del Horóscopo

Antes de publicar cualquier texto, aplica la **Prueba del Horóscopo de 30 Segundos**:

> *"¿Podría cualquiera haber escrito esto, para cualquiera?"*

Si la respuesta es afirmativa, es slop. Al igual que un horóscopo, es técnicamente aplicable a todo el mundo, pero no conecta con nadie en concreto.

- **Reprueba la Prueba:**
  - Afirmaciones vagas y rimbombantes sin hechos concretos ni herramientas reales.
  - Consejos universales que suenan profundos pero carecen de contexto operativo.
  - Prosa intercambiable donde cualquier marca o autor podría estampar su firma.
- **Supera la Prueba:**
  - Detalles concretos, cifras reales, fechas, herramientas, limitaciones y fallos documentados.
  - Perspectiva técnica genuina fundamentada en la experiencia de primera mano.
  - Opiniones técnicas con compensaciones (trade-offs) con las que no todo el mundo coincidirá.

---

## 2. Las 6 Categorías de Patrones y Más de 50 Dejos de IA

### Categoría 1: Densidad de Vocabulario de IA (Nivel 1 / 2 / 3)
Los modelos de frontera actuales han sido ajustados para evitar palabras aisladas obvias; la detección opera sobre **cúmulos de densidad** en lugar de palabras sueltas.

#### Nivel 1: Dejos de IA de Alta Densidad (3+ en un pasaje = slop evidente)
- **Señales clásicas:** *delve (profundizar), game-changer (revolucionario), unlock potential (desbloquear potencial), leverage (apalancar/aprovechar como verbo), it's worth noting (vale la pena señalar), tapestry (tapiz metafórico), vibrant (vibrante), interplay (interacción abstracta), garner (cosechar atención), cutting-edge (vanguardia), in today's digital landscape (en el panorama digital actual).*
- **Señales de modelos actuales:** *underscore / underscores (subraya), testament to (testimonio de), stands as / serves as (se erige como / sirve como), boasts (hace gala de / presume de), navigate (navegar metafóricamente), realm (en el reino de), foster (fomentar abstractamente), ever-evolving / ever-changing (en constante evolución), seamless / seamlessly (sin fisuras / perfectamente).*
- **Remedio:** Sustituye por verbos activos directos (*es, tiene, muestra, usa, construye*) o expón el hecho empírico directamente.

#### Nivel 2: Sospechoso al Repetirse
- *here's the thing (el caso es que), at the end of the day (al fin y al cabo), the bottom line (en resumidas cuentas), let's dive in (vamos a sumergirnos).*
- Adjetivos redundantes emparejados: *"exhaustivo y completo"*, *"simple y directo"*.
- Aperturas de plantilla: *"En este post cubriremos..."*, *"Al final de este artículo..."*.

#### Nivel 3: Transiciones en Cúmulo y Palabras de Moda
- Párrafos que comienzan invariablemente con *Sin embargo*, *Además*, *Por otra parte*, *Adicionalmente*.
- Relleno corporativo: *robusto, escalable, stakeholder, sinergia, sin fricción*.

---

### Categoría 2: Contenido y Autoridad Fingida
1. **Inflación de Significado:**
   - *Slop:* "marcando un hito fundamental en la evolución del software..."
   - *Corrección:* "se desplegó en 2024 para automatizar migraciones de esquemas."
2. **Precisión Fabricada (Dejo Clave en Modelos Modernos):**
   - Cifras sospechosamente exactas y sin citar (*"aumentó la velocidad de desarrollo un 47.3%"*, *"ahorró más de 10,000 horas"*).
   - *Regla:* Si una cifra exacta no cuenta con una cita comprobable, elimínala o exprésala como un rango honesto.
3. **Atribuciones Difusas:**
   - *Slop:* "Los expertos coinciden en que...", "Observadores de la industria afirman..."
   - *Corrección:* Nombra al investigador específico, empresa u organización real.
4. **Análisis Superficiales Basados en Gerundios:**
   - Acumulación de participios para aparentar profundidad: *"simbolizando..., reflejando..., demostrando..."*.

---

### Categoría 3: Lenguaje y Gramática
1. **Evitación de la Cópula:** Reemplazar "es" o "tiene" con rodeos floridos (*sirve como, se presenta como, hace gala de*).
2. **Paralelismo Negativo ("No se trata de X, sino de Y"):**
   - *Slop:* "No se trata de la sintaxis. Se trata de la experiencia del desarrollador."
   - *Corrección:* "La experiencia del desarrollador depende directamente de una sintaxis clara."
3. **La Regla de Tres Forzada:**
   - Forzar cada concepto en una lista de tres elementos: *"innovación, inspiración y conocimiento"*.
   - *Corrección:* Utiliza el número exacto de elementos que existen en la realidad (uno, dos, cuatro, etc.).
4. **Rotación Cíclica de Sinónimos:** Alternar mecánicamente sinónimos (*el usuario, el desarrollador, el operador, el profesional*) para eludir la repetición natural.
5. **Voz Pasiva Sin Sujeto:**
   - *Slop:* "Se tomó la decisión de dar de baja el endpoint."
   - *Corrección:* "Dimos de baja el endpoint porque..."
6. **Sujeto Inanimado con Verbo Humano:**
   - *Slop:* "La arquitectura entiende tu intención."
   - *Corrección:* "El analizador procesa la configuración."

---

### Categoría 4: Estilo y Formato
1. **El Guion Largo (`—`):** Prohibido en textos generados por el agente por la regla R-02. Sustitúyelo por comas, puntos, dos puntos o paréntesis.
2. **Abuso de Negritas:** Resaltar en negrita cada segundo sustantivo (*"Nuestra **base de datos**, **caché** y **trabajadores**..."*).
3. **Encabezados con Emojis:** Comenzar secciones con 🚀, 💡, ✅, 🔥.
4. **Listas Verticales con Cabecera en Línea:**
   - *Slop:* `**El problema:** X. **La causa:** Y. **La solución:** Z.`
   - *Corrección:* Redacta párrafos coherentes en prosa fluida.
5. **Vacilación Excesiva (Hedging):** Apilar calificadores que transmiten inseguridad (*"podría potencialmente quizás indicar..."*).

---

### Categoría 5: Estructura y Cadencia (Crítico)
1. **Ráfagas de Oraciones Staccato:** Tres o más oraciones declarativas cortas consecutivas fingiendo dinamismo:
   - *Slop:* "El motor es veloz. El código es limpio. Los resultados hablan por sí solos."
   - *Corrección:* "El motor procesa a 60 fps, emitiendo ensamblador limpio sin sobrecarga en ejecución."
2. **Uniformidad en la Longitud de Oraciones:** Frases idénticas de 10 a 15 palabras. La escritura humana real varía dinámicamente: una frase de 5 palabras fija un concepto, seguida de una de 30 palabras que desarrolla sus matices.
3. **Oraciones Comparadoras:**
   - *Slop:* "Esto no es solo una API. Es una revolución."
   - *Corrección:* Describe de manera concreta qué endpoints expone la API.
4. **Secciones con Equilibrio Artificial:** Cada sección formateada de forma idéntica (3 párrafos de exactamente 4 frases cada uno).

---

### Categoría 6: Personalidad Fingida y Comunicación
1. **Personalidad Técnica Impostada:** Cinismo o dramatismo artificial de desarrollador:
   - *Slop:* "Cinco microservicios. Cinco repositorios. Cinco dolores de cabeza diarios. Eso se volvió insoportable muy rápido."
   - *Corrección:* "Administrar cinco repositorios independientes generaba cuellos de botella en los despliegues continuos."
2. **Encuadre Egocéntrico del Autor:** Poner los logros del autor como el titular en vez del problema técnico del lector:
   - *Slop:* "Publiqué 14 librerías de código abierto este fin de semana. Aquí te cuento mi secreto."
   - *Corrección:* "La automatización del etiquetado de versiones reduce la carga de revisión en repositorios monorepo."
3. **Artefactos de Chatbot:** Cierres conversacionales como *"¡Espero que esto te sirva! ¡Avísame si necesitas algo más!"*.
4. **Afirmaciones Finales Complacientes:** Añadir frases de autoaprobación al final de una oración:
   - *Slop:* "El sistema reintenta peticiones automáticamente — y eso es exactamente lo que buscas."
   - *Corrección:* "El sistema reintenta peticiones automáticamente."

---

## 3. Sistema Cuantificable de Puntuación de Slop

Al operar en **Modo Auditoría**, calcula el puntaje de Slop acumulado:

| Patrón Identificado | Puntos de Penalización |
| :--- | :--- |
| Prueba del Horóscopo Reprobada | **+5** |
| Encuadre Egocéntrico del Autor | **+5** |
| Cúmulo de Dejos de Nivel 1 (3+ palabras) | **+4** |
| Ráfagas de Oraciones Staccato (por incidente) | **+4** |
| Personalidad Impostada | **+4** |
| Comparador / Paralelismo Negativo | **+3** |
| Uniformidad en Longitud de Frases | **+3** |
| Lista Vertical con Cabeceras en Línea | **+3** |
| Precisión Fabricada (estadística no citada) | **+2** |
| Frase de Nivel 2 Repetida | **+2** |
| Cúmulo de Transiciones de Nivel 3 | **+2** |
| Apertura con Gancho Sensacionalista | **+2** |
| Palabra Aislada de Nivel 1 | **+1** |
| Afirmación Final Complaciente | **+1** |

### Interpretación del Puntaje
- **0 – 5 (Riesgo Bajo):** Voz humana auténtica; correcciones mínimas requeridas.
- **6 – 12 (Riesgo Medio):** Estructura evidente de IA; requiere reescritura sustancial.
- **13+ (Riesgo Alto / Slop Severo):** Texto de IA sin editar; requiere reconstrucción completa.

---

## 4. Modos de Operación: Editor frente a Auditoría

- **Modo Editor (Predeterminado):** Aplica remediación directa. Reescribe cúmulos de palabras Nivel 1, corrige la cadencia staccato, restablece sujetos activos, elimina guiones largos y presenta comparativas antes/después.
- **Modo Auditoría:** No modifica archivos. Emite un informe de diagnóstico estructurado con el veredicto del Test del Horóscopo, puntaje de Slop inicial y lista numerada de hallazgos.

---

## 5. Protocolo de Actualización de Patrones

Los dejos lingüísticos mutan conforme surgen nuevas generaciones de LLMs. Ejecuta `scripts/pattern-refresh.py` periódicamente para consultar nuevos patrones identificados por la comunidad de Wikipedia AI Cleanup y mantener la detección al día.
