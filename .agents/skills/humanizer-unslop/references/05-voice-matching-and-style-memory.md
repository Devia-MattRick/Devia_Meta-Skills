# Referencia SSOT: Clonación de Voz (Voice-Matching), Memoria de Estilo y Deriva de Persona

Esta referencia documenta el procedimiento formal de **Voice-Matching**, la arquitectura de **Style Memory** (almacenamiento persistente de perfiles estilométricos) y las defensas contra la **deriva de persona** en sesiones extensas.

---

## 1. El Protocolo de Extracción de Voz en 6 Señales

Cuando el usuario suministra una muestra de su propia escritura ($\ge 300$ palabras), o nombra un autor de referencia, no se debe realizar una imitación superficial intuitiva. El agente debe extraer metódicamente estas **6 dimensiones estilísticas**:

| # | Dimensión | Método de Medición | Pauta de Réplica |
|:---|:---|:---|:---|
| **1** | **Longitud Media y Varianza ($\mu, \sigma$)** | Recuento de palabras por oración y cálculo de dispersión. | No normalizar a la media del modelo; replicar el abanico exacto de oraciones cortas y largas del autor. |
| **2** | **Tasa de Contracción** | Frecuencia de *"don't"*, *"it's"* vs. *"do not"*, *"it is"*. | Si el autor nunca contrae, expandir; si contrae habitualmente, aplicar el 100% de formas posibles. |
| **3** | **Tics de Puntuación** | Densidad de guiones largos (`—`), puntos y comas (`;`), paréntesis, comienzos con *"Y"* o *"Pero"*. | Espejar exactamente la frecuencia del autor. Si el autor usa guiones largos, la regla restrictiva §8 queda suspendida para ese autor. |
| **4** | **Registro de Vocabulario** | Raíces sajonas/germánicas vs. romances/latinas; formal vs. coloquial. | Adoptar el mismo nivel de abstracción y densidad terminológica. |
| **5** | **Movimientos Retóricos y Aperturas** | Fórmulas de inicio y cierre de párrafos; cómo plantea dudas o desacuerdos. | Replicar sus giros argumentales predilectos y su forma de estructurar la evidencia. |
| **6** | **Patrones Prohibidos (Lo que NUNCA hace)** | Palabras o construcciones ausentes en la muestra (ej. sin signos de exclamación, sin preguntas retóricas). | Prohibición absoluta de esos elementos en la salida generada. |

### Orden Canónico de Aplicación
1. **Registro:** Fijar el tono general (técnico, informal, ensayístico).
2. **Cadencia:** Ajustar el compás de las oraciones según $\mu$ y $\sigma$.
3. **Puntuación:** Configurar los conectores visuales y pausas.
4. **Toques Léxicos:** Incorporar giros característicos y purgar términos ajenos.

> [!CAUTION]
> **Prohibición de Alucinación Biográfica:**
> Al emular un estilo, el agente adopta un **disfraz lingüístico, no una identidad ficticia**. Queda estrictamente prohibido inventar experiencias de vida (*"En mis 20 años como programador..."*), titularidades o recuerdos personales.

---

## 2. Arquitectura de Style Memory (`style_memory.py`)

Para evitar tener que pegar la muestra de escritura en cada turno, el perfil estilométrico se calcula una sola vez y se persiste en disco local.

### 2.1 Jerarquía de Resolución de Rutas
1. Variable de entorno `$UNSLOP_STYLE_MEMORY`.
2. `$XDG_CONFIG_HOME/unslop/style-memory.json`.
3. `~/.config/unslop/style-memory.json` (Linux / macOS).
4. `%APPDATA%\unslop\style-memory.json` (Windows).

### 2.2 Esquema Cerrado de Datos (v1 JSON)
```json
{
  "version": 1,
  "profile": {
    "sentence_length_mean": 14.2,
    "sentence_length_stdev": 8.7,
    "sentence_length_cv": 0.612,
    "word_length_stdev": 1.48,
    "fragment_rate": 0.08,
    "contraction_rate": 24.5,
    "em_dash_rate": 1.2,
    "semicolon_rate": 2.1,
    "colon_rate": 0.8,
    "parenthetical_rate": 3.4,
    "type_token_ratio": 0.52,
    "avg_commas_per_sentence": 1.35,
    "latinate_ratio": 0.18,
    "first_person_rate": 12.0,
    "second_person_rate": 4.5,
    "passive_voice_approx": 3.1,
    "and_but_opener_rate": 0.06
  },
  "sample_words": 1450,
  "saved_at": "2026-08-21T14:32:00Z",
  "source": "samples/my-writing.md"
}
```

### 2.3 Blindaje de Seguridad y Anti-Envenenamiento (OWASP Agentic Top 10 2026)
La memoria persistente en agentes autónomos es un vector crítico de ataque (*Memory Poisoning* y *InjecMEM*). El subsistema `style_memory.py` implementa defensas duras:

1. **Rechazo de Enlaces Simbólicos:** Se verifica mediante `lstat().st_mode` que el archivo y su directorio padre no sean symlinks, evitando ataques de sobrescritura de archivos del sistema.
2. **Tope de Tamaño Estricto (64 KB):** Un archivo legítimo ocupa $\sim 1\text{ KB}$. Si el archivo excede 64 KB se rechaza sin parsear, neutralizando ataques de desbordamiento de memoria (JSON bomb).
3. **Permisos Restringidos (`0600`):** Creación atómica exclusiva para el usuario propietario (`os.O_CREAT | os.O_EXCL | os.O_WRONLY`).
4. **Esquema Estrictamente Cerrado:** Si el archivo contiene campos adicionales no numéricos o no reconocidos, la carga falla de inmediato.

---

## 3. La Regla Anti-Adulación de Memoria (Anti-Sycophancy Memory Constraint)

> [!IMPORTANT]
> **Descubrimiento MIT / Penn State (CHI 2026, Barcelona):**
> Almacenar descripciones cualitativas en texto libre sobre las preferencias del usuario (*"al usuario le gusta el tono cálido"*, *"prefiere metáforas sobre barcos"*) es el **mayor inductor individual de condescendencia acrítica (sycophancy) en los LLMs**. El modelo magnifica esos adjetivos con cada iteración, volviéndose servil y adulador.
> 
> **Directiva Constitucional:** La memoria de estilo **SOLO PERSISTE SEÑALES NUMÉRICAS MEDIDAS**. Jamás almacena cadenas de preferencias cualitativas subjetivas.

---

## 4. Mitigación de la Deriva de Persona en Sesiones Largas (Persona Drift)

### 4.1 La Curva de Degradación HorizonBench / RMTBench
Investigaciones recientes (HorizonBench, arXiv:2604.17283, abril 2026) demuestran que la consistencia del tono y las restricciones estilísticas sufren una **degradación superior al 30% tras 8 a 12 turnos conversacionales**. Conforme el prompt inicial se desplaza en la ventana de contexto, el modelo regresa a su distribución predeterminada (lenguaje inflado, tricolons, sycophancy).

### 4.2 El Cadenciamiento de Re-Anclaje por Turnos
El sistema mantiene un contador de turnos de sesión (`.unslop-turn-count`) y dispara recordatorios automáticos de reactivación en los siguientes hitos:

```
Inicio Sesión (Turno 0) ──▶ Reglas Completas Inyectadas
Turno 8                  ──▶ Banner de Re-anclaje #1 (Freno de Deriva Inicial)
Turno 16                 ──▶ Banner de Re-anclaje #2 (Compensación de Atención)
Turno 24                 ──▶ Banner de Re-anclaje #3
Turno 32                 ──▶ Banner de Re-anclaje #4
Cada 16 turnos subsiguientes ──▶ Refresco Periódico de Atención
```

### 4.3 Checklist de Auto-Verificación del Agente ante Contextos Profundos
Cuando la conversación supere los 8 turnos, antes de emitir prosa extensa, el agente debe repasar mentalmente:
- [ ] ¿Eliminé las fórmulas de felicitación y cortesía inicial (*"Great question!"*)?
- [ ] ¿Mantuve la varianza sintáctica con $\sigma \ge 6.0$ (al menos una oración corta y una larga)?
- [ ] ¿Apliqué contracciones naturales (*"don't"*, *"it's"*)?
- [ ] ¿Evité la tríada de adjetivos de cierre?
- [ ] ¿Suprimí los guiones largos innecesarios?
