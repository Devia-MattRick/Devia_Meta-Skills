# Referencia SSOT: Los Patrones Canónicos de Escritura de IA ("Signs of AI Writing")

Esta referencia consolida la taxonomía autoritativa de los **27 patrones de escritura de IA** derivada de Wikipedia (*Signs of AI writing*, mantenido por WikiProject AI Cleanup), la implementación canónica de `blader/humanizer` (v3.1.0) y la integración cohesionada de heurísticas de ingeniería y producto.

---

## 1. Fundamento Teórico: ¿Por Qué el Texto de IA Suena Artificial?

Un modelo de lenguaje grande (LLM) genera la secuencia estadística más probable que responde a la solicitud. Por defecto, elige la formulación que satisface al **rango más amplio posible de lectores y contextos**. 

Un escritor humano, por el contrario, escribe para **un lector específico y sobre un tema específico**, generando elecciones léxicas y sintácticas asimétricas, directas e irregulares. Cada uno de los 26 patrones analizados es una manifestación de esta elección por defecto:

1. **Puesta en escena (Staging):** La oración enfatiza la importancia de una idea en lugar de aportar un dato concreto (falsos contrastes, oraciones de cierre melodramáticas).
2. **Ritmo por regla (Rhythm by rule):** Tríadas obligatorias, oraciones de longitud idéntica y guiones largos (*em-dashes*) aplicados como conectores universales sin justificación semántica.
3. **Inflación y autoridad prestada (Inflation & borrowed authority):** Hechos cotidianos disfrazados de eventos cruciales o respaldados por "expertos" anónimos.
4. **Formateo por plantilla (Formatting by rule):** Negritas decorativas en cada viñeta, títulos en Title Case y adornos de listas.
5. **Residuos conversacionales (Leftovers):** Fórmulas de cortesía del chatbot, aclaraciones sobre la fecha de corte del modelo y meta-narración del borrador.
6. **Lector equivocado (Wrong reader):** Explicación reiterativa de antecedentes que el interlocutor ya conoce, dejando la decisión o respuesta real para el final.

### Leyes de Intervención
- **Regla del Dato Nuevo:** Toda oración conservada debe aportar información no disponible previamente en el texto o en el contexto conversacional.
- **Jerarquía de Certeza:** Los patrones están ordenados por frecuencia e intensidad de delación. Los patrones **§1 a §5** justifican una edición inmediata con un único avistamiento. Los patrones marcados como *(Débil en solitario)* requieren la concurrencia de otros síntomas en el mismo pasaje antes de intervenir.

### 1.1 La Heurística Preliminar: La Prueba del Horóscopo (The Horoscope Test)

Antes de analizar patrones léxicos o sintácticos individuales, aplica la **Prueba del Horóscopo de 30 Segundos**:

> *"¿Podría cualquiera haber escrito esto, para cualquiera?"*

Si la respuesta es afirmativa, es slop. Al igual que un horóscopo, el texto resulta técnicamente plausible para cualquiera, pero no aporta valor ni contexto a nadie en particular.

- **Reprueba la Prueba:**
  - Afirmaciones intercambiables donde cualquier competidor o marca podría estampar su logotipo.
  - Consejos universales que suenan profundos pero carecen de restricciones operativas o herramientas reales.
  - Generalidades abstractas sin números medidos ni fechas.
- **Supera la Prueba:**
  - Detalles operativos específicos, herramientas concretas nombradas y cifras reales comprobables.
  - Perspectiva técnica genuina de primera mano que expone limitaciones y fallos documentados.
  - Criterios claros con compensaciones (*trade-offs*) con los que no todo el mundo coincidirá.

---

## 2. Los 5 Delatores Más Críticos (The Five Strongest Tells)

Cualquiera de estos cinco patrones constituye una señal inequívoca de texto sintético y debe reescribirse a primera vista:

1. **No X, sino Y ("Not X but Y"):** *"No es solo una funcionalidad; es un cambio de paradigma."*
2. **Cierres dramáticos de una línea ("One-line closers"):** *"Deja que eso se asimile."* / *"Esa es la verdadera victoria."*
3. **Sentencias con falsa profundidad ("Sayings that sound deep"):** *"En su núcleo, lo que realmente importa es..."*
4. **Preámbulos actuados ("Staged run-up"):** *"Entremos de lleno en esto."* / *"¿Siendo honestos? Depende..."*
5. **Discutir con nadie ("Arguing with no one"):** *"No estoy diciendo que X no importe, pero..."*

---

## 3. Catálogo Detallado de los 26 Patrones Canónicos

### Dimensión A: Puesta en Escena en vez de Declaración Directa (Staging Instead of Stating)

Los delatores más frecuentes y ruidosos de los modelos contemporáneos. Intervenir con una sola aparición.

#### 1. No X, sino Y (Not X but Y)
- **Manifestaciones:** `no solo X, sino Y`; `no simplemente X, sino Y`; `no se trata de X, se trata de Y`; la forma inversa `X en lugar de Y`; el contraste dividido en dos oraciones (*"Esto no significa X. Significa Y."*); colas negativas recortadas (*"..., sin adivinanzas"*).
- **Problema:** La mitad negativa introduce una objeción que nadie formuló para inflar artificialmente la mitad positiva. Añade peso retórico sin añadir información.
- **Acción:** Declarar el punto directamente. Mantener el contraste únicamente cuando la mitad negativa corrija un error preconcebido real del lector o cuando ambas mitades aporten datos fácticos.
- **Ejemplo Antes:**
  > No se trata solo del ritmo pesado bajo la voz; es parte de la agresión y la atmósfera. No es meramente una canción, es una declaración de principios.
- **Ejemplo Después:**
  > El ritmo pesado contribuye al tono agresivo.
- **Ejemplo Dividido Antes:**
  > Esto no significa que todas las opciones sean iguales. Significa que no existe un sistema externo que confirme cuál es la correcta.
- **Ejemplo Dividido Después:**
  > Ningún sistema externo confirma cuál es la opción correcta, aunque las alternativas tienen consecuencias distintas.
- **Ejemplo Cola Negativa Antes:**
  > Las opciones provienen del elemento seleccionado, sin adivinanzas.
- **Ejemplo Cola Negativa Después:**
  > Las opciones provienen del elemento seleccionado sin obligar al usuario a adivinar.

#### 2. Cierres de una Línea, Fragmentos Dramáticos y Afirmaciones Complacientes (One-line Closers, Dramatic Fragments & Smug Closers)
- **Manifestaciones:** Párrafos de una sola oración que repiten el párrafo previo (*"Esa es la verdadera victoria."*, *"Esa distinción importa."*, *"Lee eso de nuevo."*, *"Deja que eso se asimile."*); el mismo remate tras varias secciones; oraciones tras un ejemplo o dato que explican la lección moraleja (*"Esto demuestra la importancia de..."*, *"El mensaje fue claro:"*, *"Fue una lección de paciencia."*); ráfagas de fragmentos (*"Sin sesgo estético. Sin nostalgia."*); palabras con puntos entre letras (*"cada. maldito. día."*); **afirmaciones finales complacientes** donde el autor busca autoaprobarse o tranquilizar al lector al cierre (*"...y eso es algo bueno"*, *"...y eso es exactamente lo que buscas"*, *"...lo cual marca toda la diferencia"*).
- **Problema:** Exige al lector pausar para reflexionar o simula complicidad condescendiente en lugar de aportar contenido. 
- **Acción:** Eliminar el cierre que reitera, moraliza o busca autoaprobación sobre el ejemplo recién visto. Conservar una oración breve solo cuando introduzca un hecho nuevo o una consecuencia no evidente. Fusionar fragmentos en una afirmación concreta.
- **Ejemplo Antes:**
  > Entonces llegó AlphaEvolve. No tenía preferencia por la simetría. Sin sesgo estético. Sin nostalgia por el gusto humano. Las viejas reglas habían desaparecido.
- **Ejemplo Después:**
  > AlphaEvolve cambió la búsqueda al no favorecer la simetría ni los diseños de apariencia humana, restando utilidad a varios supuestos anteriores.
- **Ejemplo Complaciente Antes:**
  > El sistema reintenta peticiones automáticamente ante errores de red — y eso es exactamente lo que buscas.
- **Ejemplo Complaciente Después:**
  > El sistema reintenta peticiones automáticamente ante errores de red.
- **Ejemplo Repetido Antes:**
  > El almacenamiento en caché reduce el trabajo duplicado.
  > 
  > Esa es la verdadera victoria.
  > 
  > Los reintentos ocultan caídas breves del servicio.
  > 
  > Esa es la verdadera victoria.
- **Ejemplo Repetido Después:**
  > El almacenamiento en caché reduce el trabajo duplicado y los reintentos ocultan interrupciones breves del servicio.

#### 3. Sentencias con Falsa Profundidad (Sayings That Sound Deep)
- **Manifestaciones:** `la verdadera pregunta es`, `en su núcleo`, `en realidad`, `lo que realmente importa`, `fundamentalmente`, `el problema de fondo`, `el corazón del asunto`, `X es el Y de Z`, `X se convierte en una trampa`, `X no es una herramienta sino un espejo`, `el lenguaje de`, `la moneda de`, `la arquitectura de`.
- **Problema:** Un punto común se disfraza de aforismo o verdad oculta sin añadir detalle específico.
- **Acción:** Sustituir la sentencia grandilocuente por la afirmación fáctica concreta.
- **Ejemplo Antes:**
  > La verdadera pregunta es si los equipos pueden adaptarse. En su núcleo, lo que realmente importa es la preparación organizacional.
- **Ejemplo Después:**
  > La duda es si los equipos pueden adaptarse, lo que depende de si la organización está dispuesta a cambiar sus hábitos de trabajo.
- **Ejemplo Aforismo Antes:**
  > La simetría es el lenguaje de la confianza. La eficiencia se convierte en una trampa cuando los equipos olvidan la capa humana.
- **Ejemplo Después:**
  > Las interfaces simétricas suelen resultar más predecibles para el usuario. Sin embargo, optimizar en exceso los flujos puede hacer perder de vista el uso real de las personas.

#### 4. Preámbulos Actuados antes del Punto (Staged Run-up Before the Point)
- **Manifestaciones:** `Entremos de lleno`, `Exploremos`, `Vamos a desglosarlo`, `Esto es lo que necesitas saber`, `Ahora veamos`, `Sin más preámbulos`, `Aviso rápido`, `¿Honestamente?`, `Mira`, `El tema es este`, `Seamos sinceros`, `Hablando claro`, o fórmulas casuales como *"un detalle que me afectó, así que presta atención"*.
- **Problema:** El redactor anuncia la idea o simula un momento de complicidad/franqueza en vez de entregar el dato.
- **Acción:** Suprimir el preámbulo por completo y declarar el hecho directamente.
- **Ejemplo Antes:**
  > Sumerjámonos en cómo funciona el almacenamiento en caché en Next.js. Esto es lo que necesitas saber.
- **Ejemplo Después:**
  > Next.js almacena datos en caché en múltiples capas: memorización de solicitudes, caché de datos y caché del enrutador.
- **Ejemplo Franqueza Actuada Antes:**
  > ¿Vale la pena el precio? ¿Honestamente? Depende de la frecuencia con la que lo uses.
- **Ejemplo Después:**
  > Que valga la pena el precio depende de con qué frecuencia lo uses.

#### 5. Discutir con Nadie (Arguing with No One)
- **Manifestaciones:** `Esto no se trata (principalmente) de`, `No estoy diciendo que`, `Para que quede claro`, `No me malinterpretes`, `Esto no quiere decir que`, `Algunos podrían argumentar... pero`, `Un enfoque tentador sería`, `Uno podría caer en la tentación de`, `Podrías pensar que... pero`, `Sería fácil simplemente`.
- **Problema:** El texto refuta objeciones que nadie planteó o descarta alternativas irrelevantes (a menudo restos de borradores previos).
- **Acción:** Eliminar la defensa innecesaria; si contiene una afirmación real, expresarla directamente. Conservar una objeción solo si se atribuye a una fuente real o si representa una alternativa tangible que el lector sopesaría.
- **Ejemplo Antes:**
  > Esto no se trata principalmente de la longitud del prompt, ni estoy argumentando que la documentación no importe. Se podría categorizar el problema de otra forma, pero la cuestión clave es si el agente puede ejecutar la instrucción al actuar.
- **Ejemplo Después:**
  > La cuestión clave es si el agente puede ejecutar la instrucción al actuar.
- **Ejemplo Alternativa Falsa Antes:**
  > Los tokens de sesión se rotan cada 24 horas. Un enfoque tentador sería rotarlos reiniciando el servicio de autenticación con un cron job, pero eso cerraría todas las sesiones activas. La rotación se realiza en caliente y los clientes se actualizan de forma transparente.
- **Ejemplo Después:**
  > Los tokens de sesión se rotan cada 24 horas en caliente, permitiendo que los clientes se actualicen de forma transparente.

---

### Dimensión B: Ritmo por Regla (Rhythm by Rule)

Estructuras sintácticas y puntuación aplicadas mecánicamente por el modelo.

#### 6. Tríadas Forzadas (Forced Triads / Tricolons)
- **Manifestaciones:** Agrupaciones automáticas de 3 adjetivos o sustantivos (*"innovación, inspiración y conocimientos"*), 3 ejemplos paralelos o 3 hechos breves seguidos de una moraleja.
- **Problema:** Las ideas se fuerzan en grupos de tres para sonar equilibradas, independientemente del contenido real.
- **Acción:** Emplear la cantidad exacta de elementos que requiere el significado: dos si dos bastan, uno si uno basta. Desarrollar el elemento más relevante en vez de listar tres superficiales.
- **Ejemplo Antes:**
  > El evento ofrece conferencias magistrales, mesas redondas y oportunidades de networking. Los asistentes pueden esperar innovación, inspiración y perspectivas de la industria.
- **Ejemplo Después:**
  > El evento incluye conferencias y mesas de debate, además de espacios para networking informal entre sesiones.

#### 7. Aperturas de Oración Repetitivas y Ráfagas Staccato (Repeated Sentence Openings & Staccato Bursts)
- **Manifestaciones:** Múltiples oraciones seguidas que inician con el mismo sujeto o pronombre (*"Ella notó... Ella vio... Ella archivó..."*), o **ráfagas de oraciones staccato**: secuencias de 3 o más oraciones telegráficas cortas consecutivas fingiendo dinamismo y ritmo (*"El motor es veloz. El código es limpio. Los resultados hablan por sí solos."* / *"Corto. Contundente. Agotador."*).
- **Problema:** Falta de variación sintáctica y musicalidad natural. El staccato artificial intenta simular fuerza dramática pero genera fatiga de lectura y revela generación mecánica.
- **Acción:** Fusionar oraciones subordinadas, alternar la voz, comenzar por la acción o circunstancia y conectar cláusulas en una respiración rítmica natural.
- **Ejemplo Apertura Antes:**
  > Ella notó la puerta. Ella notó la cerradura rota. Ella archivó ambos detalles.
- **Ejemplo Apertura Después:**
  > Notó la puerta y su cerradura rota, y archivó ambos detalles en su memoria.
- **Ejemplo Staccato Antes:**
  > El motor es veloz. El código es limpio. Los resultados hablan por sí solos.
- **Ejemplo Staccato Después:**
  > El motor procesa a 60 fps y emite código ensamblador optimizado sin sobrecarga en tiempo de ejecución.

#### 8. Guiones Largos como Conector Universal (Dashes as Universal Connector) — *Débil en solitario*
- **Manifestaciones:** Abuso de em-dashes (`—`) o en-dashes (`–`) uniendo cláusulas que deberían resolverse con puntos, comas, dos puntos o paréntesis.
- **Problema:** El modelo recurre al guion para eludir la decisión sintáctica de cómo conectar dos ideas.
- **Regla Estricta:** El texto humanizado final no debe contener guiones largos (`—`) ni dobles guiones (`--`), salvo que la muestra de voz del usuario los utilice expresamente. Sustituir por punto, coma, dos puntos, paréntesis o reestructurar. *Respetar siempre guiones dentro de bloques de código, URLs, flags CLI o comandos.*
- **Ejemplo Antes:**
  > La nueva política —anunciada sin previo aviso— afecta a miles de trabajadores. Los cambios —reclamados hace tiempo por los críticos— entrarán en vigor de inmediato.
- **Ejemplo Después:**
  > La nueva política, anunciada sin previo aviso, afecta a miles de trabajadores. Los cambios, reclamados hace tiempo por los críticos, entrarán en vigor de inmediato.

#### 9. Calificadores Apilados (Stacked Qualifiers) — *Débil en solitario*
- **Manifestaciones:** `para ser justos`, `también es posible que`, `podría potencialmente`, `cabría argumentar`, `en algunos casos puede ser`, `esta es una inferencia`.
- **Problema:** Exceso de prudencia defensiva que debilita el texto y genera ambigüedad artificial.
- **Acción:** Mantener solo los matices respaldados por la fuente o requeridos por el dominio técnico/legal. Eliminar la acumulación de dudas.
- **Ejemplo Antes:**
  > Podría potencialmente argumentarse que la medida podría tal vez tener algún impacto en los resultados.
- **Ejemplo Después:**
  > La medida puede influir en los resultados.

#### 10. Pares con Guion en Posición Predicativa (Hyphenated Pairs Everywhere) — *Débil en solitario*
- **Manifestaciones:** Modificadores compuestos que conservan el guion después del sustantivo (`high-quality`, `well-known`, `real-time` usados como predicado).
- **Problema:** Error de aplicación mecánica de reglas ortográficas en inglés.
- **Acción:** Conservar el guion antes del sustantivo (`a high-quality report`); eliminarlo tras el sustantivo (`the report is high quality`). Mantener guiones en términos fijados por diccionario (`third-party`, `cross-functional`).
- **Ejemplo Antes:**
  > The report is high-quality, the process is well-documented, and the plan is long-term.
- **Ejemplo Después:**
  > The report is high quality, the process is well documented, and the plan is long term.

#### 11. Voz Pasiva Evasiva y Sujetos Ausentes (Passive Voice & Missing Subjects) — *Débil en solitario*
- **Manifestaciones:** Supresión del agente activo (*"No se requiere archivo de configuración"*, *"Los resultados se preservan automáticamente"*).
- **Problema:** Ambigüedad sobre quién ejecuta la acción o gestiona el proceso.
- **Acción:** Nombrar al actor explícitamente en voz activa cuando clarifique la arquitectura o el flujo.
- **Ejemplo Antes:**
  > No se necesita archivo de configuración. Los resultados son preservados de forma automática.
- **Ejemplo Después:**
  > No necesitas un archivo de configuración; el sistema guarda los resultados automáticamente.

---

### Dimensión C: Inflación y Autoridad Prestada (Inflation & Borrowed Authority)

El dato subyacente suele ser válido; la patología radica en el adorno publicitario o de falsa trascendencia.

#### 12. Vocabulario Típico de IA (Overused AI Words)
- **Watchlist Canónica:** `actually`, `additionally`, `align with`, `bolstered`, `crucial`, `deep dive`, `delve / delving`, `enduring`, `enhance`, `garner`, `highlight (verbo)`, `interplay`, `intricate / intricacies`, `key (adjetivo)`, `landscape (abstracto)`, `meticulous / meticulously`, `pivotal`, `quietly`, `robust (figurativo)`, `showcase`, `tapestry (abstracto)`, `testament`, `underscore (verbo)`, `valuable`, `vibrant`.
- **Problema:** Frecuencia estadística anómala respecto al habla humana natural.
- **Acción:** Sustituir por términos cotidianos precisos o reescribir la frase para eliminar el comodín.
- **Ejemplo Antes:**
  > Additionally, an enduring testament to Italian influence is the pasta in the local culinary landscape, showcasing how dishes integrated into the vibrant diet.
- **Ejemplo Después:**
  > Pasta dishes, introduced during Italian colonization, remain common in local cooking, especially in the south.

#### 13. Importancia Inflada (Inflated Significance)
- **Manifestaciones:** `se erige como un testimonio`, `un momento crucial o definitorio`, `desempeña un papel fundamental`, `marcando un antes y un después`, `refleja una tendencia más amplia`, `legado perdurable`, `sentando las bases para`, `paisaje en constante evolución`, `dejando una huella indeleble`; secciones tipo *"Desafíos y legado"*, *"Perspectivas futuras"*, *"El futuro parece brillante"*.
- **Problema:** Se atribuye trascendencia histórica o épica a hechos corrientes.
- **Acción:** Conservar el dato puro y suprimir la valoración inflada. Finalizar en el último hecho concreto.
- **Ejemplo Antes:**
  > El Instituto Estadístico de Cataluña fue creado en 1989, marcando un momento crucial en la evolución de las estadísticas regionales en España, sentando las bases para una gobernanza moderna.
- **Ejemplo Después:**
  > El Instituto Estadístico de Cataluña se creó en 1989, como parte de la descentralización administrativa en España.
- **Ejemplo Párrafo de Cierre Antes:**
  > El futuro se presenta prometedor para la compañía. Tiempos apasionantes aguardan en su camino hacia la excelencia.
- **Ejemplo Después:**
  > *(Eliminar el párrafo de cierre completo. Concluir con la última métrica o hito fáctico).*

#### 14. Vínculos Imprecisos o Asociaciones Difusas (Vague Connection or Association)
- **Manifestaciones:** `asociado con`, `en conexión con`, `vinculado a`, `ligado a`, `relacionado con el liderazgo de`.
- **Problema:** Indica relación entre dos entidades eludiendo explicar cuál es la relación real (¿era CEO, consultor, accionista o proveedor?).
- **Acción:** Declarar el rol preciso según la fuente. Si la fuente no lo aclara, conservar la ambigüedad mínima sin inventar cargos.
- **Ejemplo Antes:**
  > Estuvo asociado a la dirección de EjemploCorp durante las celebraciones organizadas en conexión con su aniversario.
- **Ejemplo Después:**
  > Dirigió EjemploCorp entre 2018 y 2022. Los conciertos formaron parte de los actos por el 50.º aniversario de la firma.

#### 15. Cláusulas Participiales Superficiales (Shallow -ing Riders)
- **Manifestaciones:** Colas adverbiales con participio de presente: `destacando`, `subrayando`, `enfatizando`, `asegurando`, `reflejando`, `simbolizando`, `contribuyendo a`, `fomentando`, `mostrando`.
- **Problema:** Se añade un gerundio subordinado al final de una afirmación simple para simular profundidad analítica.
- **Acción:** Mantener el hecho principal y podar la cola si no aporta datos nuevos respaldados por la fuente.
- **Ejemplo Antes:**
  > La paleta de azul y oro del templo resuena con la geografía texana, simbolizando las flores silvestres y el Golfo de México, reflejando la profunda conexión comunitaria con la tierra.
- **Ejemplo Después:**
  > El templo está pintado de azul y dorado, colores elegidos para evocar las flores silvestres locales y el Golfo de México.

#### 16. Lenguaje de Folleto Comercial (Sales Language / Promotional Puffery)
- **Manifestaciones:** `rico patrimonio`, `profundo`, `ejemplifica`, `compromiso inquebrantable con`, `belleza natural`, `enclavado en`, `en el corazón de`, `pionero`, `reconocido`, `cuenta con`, `diversa gama de`, `impresionante`, `de visita obligada`.
- **Problema:** Tono publicitario inapropiado en textos informativos, técnicos o de perfil profesional.
- **Acción:** Definir qué es la entidad de manera llana y objetiva.
- **Ejemplo Antes:**
  > Enclavado en la impresionante región de Gonder, Alamata se erige como un vibrante poblado con un rico patrimonio cultural.
- **Ejemplo Después:**
  > Alamata es un municipio ubicado en la región de Gonder, Etiopía.

#### 17. Autoridad Prestada, Precisión Fabricada y Atribuciones Vagas (Borrowed Authority & Fabricated Precision)
- **Manifestaciones:** `los expertos sostienen`, `los observadores coinciden`, `informes de la industria`, `varias publicaciones prestigiosas`; listas de medios prestigiosos (*"citada en NYT, BBC y FT"*); menciones de métricas de vanidad (*"cuenta con presencia activa en redes y más de 100k seguidores"*); y **precisión fabricada**: estadísticas o porcentajes sospechosamente exactos inventados sin citar (*"aumentó la velocidad de desarrollo un 47.3%"*, *"ahorró más de 10,000 horas de ingeniería"*), testimonios ficticios de clientes o certificaciones inventadas.
- **Problema:** Nombres genéricos, reputación inflada o números inventados como sustitutos de evidencia empírica real.
- **Acción:** Citar la fuente concreta con autor, fecha o estudio verificado. Si una cifra no cuenta con cita comprobable, exprésala como un rango honesto o utiliza marcadores explícitos (`[REAL DATA]`). Prohibido generar citas o testimonios ficticios.
- **Ejemplo Cita Antes:**
  > Debido a sus propiedades, el río es de alto interés. Los expertos creen que desempeña un rol crucial en el ecosistema regional.
- **Ejemplo Cita Después:**
  > Investigadores ambientales estudian el río por su inusual salinidad estacional.
- **Ejemplo Precisión Fabricada Antes:**
  > Nuestra arquitectura distribuida aumentó la resiliencia del equipo un 52.4% y ahorró 8,200 horas en el primer trimestre.
- **Ejemplo Precisión Fabricada Después:**
  > La arquitectura redujo la frecuencia de incidentes críticos en producción [REAL DATA].

#### 18. Evasión de Verbos Simples, Antropomorfismo y Rotación de Sinónimos (Avoiding Copulas, Anthropomorphism & Synonym Cycling)
- **Manifestaciones:**
  1. *Evasión de cópula:* `sirve como`, `opera como`, `actúa como`, `se erige como`, `funciona como`, `representa`, `alberga`, `cuenta con`, `hace gala de`, `presume de`.
  2. *Antropomorfización de sistemas inanimados:* Atribuir entendimiento, psicología o intencionalidad humana a componentes de software (*"La arquitectura entiende tu intención"*, *"El microservicio decide inteligentemente"*).
  3. *Rotación cíclica mecánica de sinónimos:* Alternar artificialmente sinónimos contiguos (*el usuario*, *el desarrollador*, *el operador*, *el profesional*, *el especialista*) únicamente para evitar la repetición natural, confundiendo los roles reales del sistema.
- **Problema:** Reemplazo innecesario de verbos nucleares por rodeos burocráticos, atribución mágica a sistemas y ambigüedad de actores.
- **Acción:** Utilizar verbos directos (`es`, `son`, `está`, `tiene`, `procesa`, `valida`), emplear verbos técnicos sobrios para software y fijar un término consistente para cada actor.
- **Ejemplo Cópula Antes:**
  > La Galería 825 sirve como el espacio de exposición principal y hace gala de más de 300 metros cuadrados.
- **Ejemplo Cópula Después:**
  > La Galería 825 es el espacio de exposiciones principal y tiene cuatro salas que suman 300 metros cuadrados.
- **Ejemplo Antropomorfismo Antes:**
  > Nuestra arquitectura comprende el estado de tu pipeline y decide cuál réplica lanzar.
- **Ejemplo Antropomorfismo Después:**
  > El balanceador consulta la telemetría de carga y enruta la petición a la réplica con menor latencia.

---

### Dimensión D: Formateo por Regla (Formatting by Rule)

Patrones visuales introducidos para simular orden visual sin necesidad semántica.

#### 19. Negritas Decorativas y Etiquetas Forzadas (Bold as Decoration)
- **Manifestaciones:** Palabras clave destacadas en negrita dentro de párrafos comunes; listas verticales donde cada viñeta comienza con una etiqueta en negrita seguida de dos puntos (`- **Rendimiento:** El rendimiento mejoró...`).
- **Problema:** Formateo redundante que interrumpe la lectura fluida.
- **Acción:** Retirar negritas innecesarias; convertir listas con etiquetas redundantes en prosa articulada.
- **Ejemplo Antes:**
  > - **Experiencia:** La experiencia de usuario fue mejorada con una nueva interfaz.
  > - **Rendimiento:** El rendimiento se optimizó mediante nuevos algoritmos.
  > - **Seguridad:** La seguridad se fortaleció con cifrado de extremo a extremo.
- **Ejemplo Después:**
  > La actualización renueva la interfaz, agiliza la carga con algoritmos más eficientes e incorpora cifrado de extremo a extremo.

#### 20. Títulos Decorativos y Mayúsculas Excesivas (Decorative Headings)
- **Manifestaciones:** Capitalización de cada palabra en títulos (Title Case en español); inclusión de emojis (🚀, 💡, 📌); flechas decorativas (`→`); líneas horizontales (`---`) separando cada sección; títulos con estilo de eslogan (*"La decisión, en una pantalla"*).
- **Problema:** Aspecto de diapositiva o post publicitario de LinkedIn en documentos de trabajo.
- **Acción:** Usar minúsculas según la ortografía estándar (Sentence case); suprimir emojis y líneas de adorno; nombrar la sección por su contenido descriptivo (*"Comparativa de las seis alternativas"*).
- **Ejemplo Antes:**
  > ## 🚀 Fase De Lanzamiento: Negociaciones Estratégicas Globales
- **Ejemplo Después:**
  > ## Fase de lanzamiento y acuerdos comerciales

#### 21. Comillas Tipográficas Inconsistentes (Curly Quotation Marks) — *Débil en solitario*
- **Manifestaciones:** Mezcla arbitraria de comillas curvas (`“...”`) y comillas rectas (`"..."`) o apóstrofos tipográficos (`’`) frente a rectos (`'`).
- **Problema:** Delator común cuando un modelo vuelca texto en entornos de código o documentación técnica.
- **Acción:** Unificar a comillas rectas ASCII (`"`, `'`) en documentación técnica y código; mantener tipográficas solo si el medio editorial lo exige consistentemente.

---

### Dimensión E: Residuos del Chat y del Borrador (Leftovers from Chat & Draft)

Elementos parásitos del proceso de generación que jamás debieron llegar al lector final. Eliminar sin contemplaciones.

#### 22. Residuos Conversacionales del Asistente (Chatbot Residue)
- **Manifestaciones:** `¡Buena pregunta!`, `¡Por supuesto!`, `¡Ciertamente!`, `¡Con gusto!`, `Tienes toda la razón`, `Espero que esto te ayude`, `Avísame si deseas que profundice`, `¿Te gustaría que continúe?`, `Aquí tienes una descripción general de...`.
- **Problema:** Envoltorios de interacción conversacional incrustados en un texto que debe ser autosuficiente.
- **Acción:** Poda radical del envoltorio; conservar únicamente el contenido nuclear.
- **Ejemplo Antes:**
  > ¡Excelente pregunta! Aquí tienes un resumen de la Revolución Francesa. Comenzó en 1789 cuando la crisis financiera provocó disturbios. ¡Espero que esto te sea de utilidad! Hazme saber si necesitas más detalles.
- **Ejemplo Después:**
  > La Revolución Francesa comenzó en 1789 tras una severa crisis financiera y escasez de alimentos que desató protestas sociales.

#### 23. Descargos de Corte de Información y Conjeturas (Knowledge-limit Disclaimers & Guesses)
- **Manifestaciones:** `hasta donde alcanza mi información`, `según los datos disponibles`, `no se encuentra disponible públicamente`, `mantiene un perfil bajo`, `se cree que probablemente creció en...`.
- **Problema:** El modelo explicita sus límites temporales o inventa suposiciones biográficas para tapar lagunas.
- **Acción:** Declarar lo que las fuentes confirman o suprimir la conjetura. Nunca rellenar vacíos con suposiciones verosímiles.
- **Ejemplo Antes:**
  > Si bien los detalles sobre la fundación de la empresa no están ampliamente documentados en las fuentes disponibles, parece haber sido establecida en los años noventa.
- **Ejemplo Después:**
  > La fecha de constitución de la empresa no figura en los registros consultados. *(O suprimir la oración).*

#### 24. Encabezado Reiterado en la Primera Frase (Heading Repeated in First Sentence)
- **Manifestaciones:** Un título de sección seguido inmediatamente por una oración que repite las mismas palabras como preámbulo.
- **Problema:** Redundancia mecánica inmediata.
- **Acción:** Dejar que el título ejerza su función organizativa y comenzar directamente con el hecho o argumento.
- **Ejemplo Antes:**
  > ### Rendimiento
  > 
  > La velocidad importa.
  > 
  > Cuando los usuarios encuentran una página lenta, la abandonan.
- **Ejemplo Después:**
  > ### Rendimiento
  > 
  > Cuando los usuarios encuentran una página lenta, la abandonan.

#### 25. Narrar el Documento en vez del Tema (Writing About the Document Itself)
- **Manifestaciones:** `Esta función se agregó para reemplazar...`, `La tabla que se muestra a continuación compara...`, `Este documento fue compilado a partir de...`, `Esta sección está organizada por propietario`.
- **Problema:** El texto se describe a sí mismo en lugar de explicar la materia.
- **Acción:** Describir el tema directamente. Reservar la historia de cambios para CHANGELOGs o notas de release.
- **Ejemplo Antes:**
  > Esta función fue añadida para reemplazar el enfoque anterior de recorrer todos los elementos, lo cual causaba una lentitud O(n²).
- **Ejemplo Después:**
  > Esta función utiliza una tabla hash para realizar búsquedas en O(1), evitando el costo O(n²) de la iteración lineal.

---

### Dimensión F: Escribir para el Lector Equivocado (Writing for the Wrong Reader)

El modelo asume que el lector no tiene contexto compartido previo, reconstruyendo el universo desde cero.

#### 26. Re-explicar lo que el Interlocutor ya Sabe (Re-explaining Known Context)
- **Manifestaciones:** Respuestas técnicas en hilos de soporte, PRs o issues que repiten el problema planteado, narran el diagnóstico completo, justifican por qué funcionará y recién en la última línea dan la solución.
- **Problema:** Entierra la decisión y el curso de acción bajo explicaciones que el destinatario ya conoce.
- **Acción:** Encabezar con la decisión o acción directa. Dejar la justificación detallada para el ticket o documentación técnica complementaria.
- **Ejemplo Antes:**
  > Tienes razón, esto es un parche temporal. La solución definitiva está en `MergeService`: al reubicar un elemento hijo, deberíamos actualizar `pipeline_id` junto con `parent_id`. Verifiqué la base: de 123 fusiones pasadas solo 6 filas quedaron mal, así que la limpieza es menor. Dado que `MergeService` es código compartido, prefiero abrir un ticket aparte antes que ampliar este PR. Dejemos el fallback por ahora.
- **Ejemplo Después:**
  > De acuerdo, mantengamos el parche en este PR para no ampliar su alcance y abramos un ticket específico para corregir `MergeService` y migrar las 6 filas afectadas. ¿Te parece bien?

#### 27. Encuadre Egocéntrico y Personalidad Técnica Impostada (Egocentric Framing & Performed Persona)
- **Manifestaciones:**
  1. *Encuadre egocéntrico del autor:* Poner los supuestos logros o productividad del redactor como gancho en lugar de enfocarse en el problema operativo del lector (*"Publiqué 14 librerías este fin de semana. Aquí te cuento mi secreto."*).
  2. *Personalidad técnica impostada:* Cinismo, dramatismo o falsa fatiga de programador (*"Cinco microservicios. Cinco repositorios. Cinco dolores de cabeza diarios. Se volvió insoportable muy rápido."*).
- **Problema:** Proyecta un personaje de redes sociales en lugar de autoridad técnica serena orientada a la solución. Genera desconfianza inmediata en lectores expertos.
- **Acción:** Reencuadrar la oración hacia el impacto concreto para el lector o la restricción de ingeniería real.
- **Ejemplo Ego Antes:**
  > Publiqué 14 librerías de código abierto este fin de semana. Aquí te cuento mi secreto para automatizar todo.
- **Ejemplo Ego Después:**
  > La automatización del etiquetado y versionado reduce la carga de mantenimiento en arquitecturas monorepo.
- **Ejemplo Dramatismo Antes:**
  > Cinco microservicios. Cinco repositorios. Cinco dolores de cabeza diarios. Eso se volvió insoportable muy rápido.
- **Ejemplo Dramatismo Después:**
  > Gestionar cinco repositorios independientes generaba fricción y cuellos de botella en los despliegues continuos.

---

## 4. Cuándo NO Actuar: Preservación Legítima

Cada patrón refleja una opción por defecto, pero un escritor humano puede elegir conscientemente cualquiera de ellos con propósitos estilísticos o funcionales.

**Casos de Exención Absoluta:**
1. **Citas textuales:** Cualquier texto entrecomillado representa la voz de un tercero y no debe alterarse.
2. **Nombres propios y títulos de obras:** Nombres de empresas, libros, conferencias o herramientas.
3. **Mención vs. Uso:** Cuando se analiza el término lingüísticamente (ej. *"La palabra 'delve' es común en IA"*).
4. **Fórmulas epistolares:** Saludos y despedidas en cartas formales o correos humanos preexistentes.
5. **Textos anteriores al 30 de noviembre de 2022:** Todo escrito previo a esa fecha es necesariamente humano.
6. **Muestra de voz del autor:** Si el usuario aporta una muestra de su estilo y utiliza guiones largos, oraciones fragmentadas o cierto vocabulario característico, **la muestra prevalece sobre el catálogo de patrones**.
