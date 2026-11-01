# Protocolo CCR: Context Collapse & Reference

Esta referencia técnica define la arquitectura del mecanismo **CCR** (*Context Collapse & Reference*), diseñado para resolver el dilema entre compresión agresiva y preservación total de la información en llamadas a herramientas.

---

## 1. El Dilema de la Compresión: El "One-Way Door"

Cuando un compresor de texto trunca arrays largos, suprime campos anidados o resume tablas masivas para evitar saturar el contexto del LLM, crea una puerta de una sola vía:
- Si el modelo de lenguaje **necesita** el dato específico que fue omitido para resolver la tarea, la sesión queda bloqueada.
- Si el agente reintenta la llamada sin compresión, satura la ventana de contexto y desperdicia tokens.

### La Solución CCR: Carga Perezosa (Lazy Loading)
La compresión **oculta** información del contexto conversacional, pero **nunca la destruye**.
Cuando un resultado excede el umbral de seguridad (por defecto 1,200 tokens o ~4 KB), el motor CCR:
1. Guarda el payload original íntegro en un almacén local en disco direccionado por contenido.
2. Emite en el contexto conversacional un resumen compacto acompañado de un **handle alfanumérico de 12 caracteres**.
3. Pone a disposición del agente una herramienta de desreferenciación (`mcptoon_retrieve`) para solicitar el payload completo o una sección específica solo si realmente lo necesita.

---

## 2. Contrato Inmutable de Cero Pérdida de Datos

El diseño de CCR se rige por tres reglas inmutables de ingeniería:

1. **Cero Expiración por Temporizador (No Timer Expiry):**
   Las entradas en el almacén CCR no se eliminan tras 5 minutos. Permanecen disponibles durante toda la vida útil de la sesión para evitar que el modelo intente recuperar un dato tras varios turnos de deliberación y encuentre un enlace roto.
2. **El Tamaño Nunca es Motivo de Descarte:**
   Incluso payloads de decenas de megabytes se almacenan en disco. Si un resultado excede la cuota física del disco, el sistema emite una advertencia explícita en el contexto en lugar de descartar silenciosamente el contenido.
3. **Códigos de Estado Deterministas:**
   El recuperador nunca responde con un ambiguo `None`. Proporciona respuestas explícitas de un conjunto cerrado:
   - `ok`: Payload recuperado con éxito.
   - `never-stored`: El handle no existe o fue mal recordado por el modelo.
   - `evicted`: La entrada existió, pero fue desalojada por rebasar la cuota máxima de bytes.
   - `expired`: La entrada sobrepasó un TTL explícitamente configurado por el operador.

---

## 3. Direccionamiento por Contenido (Content-Addressed Handles)

Los handles se derivan del hash criptográfico del contenido:
```python
handle = hashlib.sha256(raw_bytes).hexdigest()[:12]
```

### Ventajas Arquitectónicas:
- **Deduplicación Automática:** Si una herramienta devuelve exactamente el mismo resultado en múltiples ocasiones (o a través de distintos agentes), solo se almacena una copia física en disco.
- **Detección de Idempotencia en Sesión:** Permite que el puente stdio verifique si un payload idéntico ya fue enviado previamente en la conversación y responda con una referencia de una sola línea:
  `[CCR: Ya presentado en este hilo bajo el handle a1b2c3d4e5f6]`

---

## 4. Almacenamiento y Evicción

- **Ruta del Almacén:** `~/.cache/mcptoon/ccr/` (configurable mediante `MCPTOON_CCR_DIR`).
- **Política de Cuota Máxima:** Límite por defecto de 200 MB (`MCPTOON_CCR_MAX_BYTES`).
- **Algoritmo de Desalojo:** Cuando el directorio supera la cuota máxima, se eliminan los archivos más antiguos primero (*LRU - Least Recently Used* basándose en `st_mtime`).
- **Aislamiento de Hilos y Sesiones:** En modo servidor HTTP concurrente, las sesiones se agrupan por `session_id` local para evitar interferencias cruzadas entre múltiples agentes conectados.
