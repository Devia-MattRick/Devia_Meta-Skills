# Ejemplo de Reporte Forense: Auditoría del Proyecto `fast-mcp-hub`

Este archivo es un ejemplo de referencia que ilustra cómo la skill `forensic-audit` genera un reporte pormenorizado sobre un repositorio externo.

---

# [REPORTE DE AUDITORÍA FORENSE]: fast-mcp-hub (v1.2.0)

* **Fecha de Auditoría:** 2026-10-18
* **Ruta Auditada:** `https://github.com/example-org/fast-mcp-hub`
* **Auditor:** Agente de Auditoría Forense (`forensic-audit` / metodología mcptoon)
* **Calificación Global:** **C (Frágil / Alto Riesgo)** (`58 / 100 Puntos`)

---

## 1. Resumen Ejecutivo y Diagnóstico Forense

Se auditó el repositorio `fast-mcp-hub`, un gateway en Python diseñado para intermediar herramientas MCP. Aunque el proyecto cuenta con funcionalidades básicas operativas, la auditoría forense reveló **vulnerabilidades críticas de concurrencia y seguridad**:
1. El servidor se congela permanentemente al comunicarse con herramientas que emiten más de 4KB de logs a stderr debido a la ausencia de un lector asíncrono (Axioma 1 mcptoon).
2. Capturas genéricas `except Exception: return []` reportan servidores caídos como saludables con 0 herramientas (Axioma 5).
3. El servidor HTTP se enlaza a `0.0.0.0` sin autenticación obligatoria y sin validación de `Origin`, permitiendo ataques de DNS Rebinding desde el navegador (Axioma 9).
4. El catálogo inyecta 48,000 tokens de esquemas JSON completos en cada turno de conversación con el LLM, en lugar de utilizar un índice compacto de nombres (Axioma 4 / Token Optimization).

```mermaid
pie title Distribución de Hallazgos por Severidad
    "Crítico" : 2
    "Alto" : 4
    "Medio" : 3
    "Bajo / Informativo" : 2
```

---

## 2. Puntuación por Dimensiones (Rúbrica mcptoon)

| Dimensión Forense | Ponderación | Puntuación Obtenida | Estado / Veredicto |
|---|---|---|---|
| **1. Robustez y Seguridad en Concurrencia** | 25% | `12 / 25` | 🔴 Riesgo Crítico de Deadlock |
| **2. Seguridad y Endurecimiento de Superficie** | 25% | `14 / 25` | 🔴 Bind 0.0.0.0 y sin guardias |
| **3. Transparencia de Errores y Diagnóstico** | 15% | `8 / 15` | 🟠 Degradación Silenciosa |
| **4. Optimización de Tokens y Contexto** | 15% | `6 / 15` | 🟠 Inyección Masiva de Esquemas |
| **5. Arquitectura y Huella de Dependencias** | 10% | `8 / 10` | 🟡 14 dependencias externas |
| **6. Veracidad de Reclamaciones y Gates** | 10% | `10 / 10` | 🟢 Documentación acorde |
| **PUNTUACIÓN GLOBAL TOTAL** | **100%** | **`58 / 100`** | **Calificación: C (Frágil)** |

---

## 3. Matriz de Hallazgos Pormenorizados (Itemized Findings)

### Hallazgo `[FIND-01]`: Deadlock por Inanición de Búfer Stderr en `client.py`
* **Severidad:** `🔴 CRÍTICO`
* **Categoría:** Concurrencia / Robustez
* **Axioma mcptoon Vulnerado:** `Axioma 1: Prevención de Inanición de Búfer Stderr`
* **Ubicación:** `client.py:84`
* **Evidencia del Código:**
```python
self.proc = subprocess.Popen(
    cmd,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)
# Intenta leer stdout directamente sin drenar stderr:
line = self.proc.stdout.readline()
```
* **Análisis Forense:** El búfer de pipe de Windows tiene solo 4 KB. Si el servidor MCP hijo (e.g. `uvx` o `npx`) emite más de 4 KB de advertencias a `stderr` durante la inicialización, la llamada `write()` del hijo se bloquea a nivel de kernel de Windows. Dado que el padre está bloqueado esperando en `stdout.readline()`, ambos procesos entran en deadlock permanente.
* **Propuesta de Remediación (Patrón mcptoon):**
```python
# Solución adoptada de mcptoon/client.py:
self._stderr_buf = bytearray()
self._stderr_thread = threading.Thread(
    target=self._drain_stderr, args=(self.proc,), daemon=True
)
self._stderr_thread.start()

def _drain_stderr(self, proc):
    while True:
        chunk = proc.stderr.read(4096)
        if not chunk:
            break
        self._stderr_buf.extend(chunk)
```

---

### Hallazgo `[FIND-02]`: Degradación Silenciosa en `discovery.py` ("0 tools All Good")
* **Severidad:** `🟠 ALTO`
* **Categoría:** Transparencia de Errores
* **Axioma mcptoon Vulnerado:** `Axioma 5: Fallos Transparentes y Métricas Honestas`
* **Ubicación:** `discovery.py:112`
* **Evidencia del Código:**
```python
try:
    tools = client.list_tools()
except Exception:
    return []
```
* **Análisis Forense:** Si el binario de la herramienta no existe, falla la autenticación o se corta la red, el bloque captura silenciosamente el error y devuelve una lista vacía `[]`. La CLI reporta: "Servidor conectado con éxito (0 herramientas)". Esto engaña al usuario y a los agentes de IA, impidiendo diagnosticar el fallo.
* **Propuesta de Remediación (Patrón mcptoon):**
```python
try:
    tools = client.list_tools()
except Exception as e:
    # Retornar estructura de error explícita para que el llamador diferencie
    # un servidor vacío de un fallo catastrófico
    return [{"error": f"Failed to start server: {type(e).__name__}: {str(e)}"}]
```

---

## 4. Auditoría de Optimización de Tokens (Token Footprint)

* **Consumo Actual:** El archivo `gateway.py` inyecta todos los esquemas JSON de las 85 herramientas en el prompt del sistema cada vez que se abre la sesión (~42,500 tokens por turno).
* **Propuesta de Adopción mcptoon:**
  - Implementar `manifest --compact` basado en el enfoque de `mcptoon/manifest.py`.
  - Enviar únicamente la lista de nombres de herramientas (`85 herramientas = ~210 tokens`).
  - Cargar el esquema individual bajo demanda (`inspect <server> <tool>`) únicamente cuando el agente decida invocar dicha herramienta.
  - **Ahorro Proyectado:** **-99.5% de tokens por turno** (de 42,500 a 210 tokens).

---

## 5. Hoja de Ruta de Remediación (Roadmap)

1. **Inmediato (P0)**:
   - Integrar hilo de drenado asíncrono de `stderr` con lectura en bloques para evitar deadlocks en Windows y Linux.
   - Restringir bind HTTP a `127.0.0.1` y rechazar conexiones remotas sin token bearer.
2. **Medio Plazo (P1)**:
   - Reemplazar capturas genéricas silenciosas por diccionarios estructurados con reporte de error explícito.
   - Normalizar caracteres de ancho cero en las respuestas de herramientas para prevenir inyección de prompts.
3. **Optimización (P2)**:
   - Adoptar la estrategia de índices compactos de mcptoon para reducir en un 99% el coste de tokens del contexto.
