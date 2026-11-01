# Plantilla de Reporte de Auditoría Forense (Report Template)

Esta plantilla normalizada debe ser utilizada para generar el reporte de auditoría forense pormenorizado cuando se audita cualquier repositorio externo compartido por el usuario.

---

# [REPORTE DE AUDITORÍA FORENSE]: <NOMBRE_DEL_REPOSITORIO>

* **Fecha de Auditoría:** `YYYY-MM-DD`
* **Ruta Auditada:** `<RUTA_O_URL_DEL_REPOSITORIO>`
* **Auditor:** Agente de Auditoría Forense (`forensic-audit` skill / metodología mcptoon)
* **Calificación Global:** **[A+ / A / B / C / F]** (`XX / 100 Puntos`)

---

## 1. Resumen Ejecutivo y Diagnóstico Forense

*(Proporcionar un párrafo conciso y directo explicando el estado general del repositorio, su propósito funcional, el nivel de madurez técnica y los principales hallazgos críticos detectados).*

```mermaid
pie title Distribución de Hallazgos por Severidad
    "Crítico" : 0
    "Alto" : 0
    "Medio" : 0
    "Bajo / Informativo" : 0
```

---

## 2. Puntuación por Dimensiones (Rúbrica mcptoon)

| Dimensión Forense | Ponderación | Puntuación Obtenida | Estado / Veredicto |
|---|---|---|---|
| **1. Robustez y Seguridad en Concurrencia** | 25% | `X / 25` | *(Excelente / Riesgo Latente / Crítico)* |
| **2. Seguridad y Endurecimiento de Superficie** | 25% | `X / 25` | *(Blindado / Vulnerable)* |
| **3. Transparencia de Errores y Diagnóstico** | 15% | `X / 15` | *(Transparente / Silenciado)* |
| **4. Optimización de Tokens y Contexto** | 15% | `X / 15` | *(Eficiente / Desperdicio)* |
| **5. Arquitectura y Huella de Dependencias** | 10% | `X / 10` | *(Zero-deps / Inflado)* |
| **6. Veracidad de Reclamaciones y Gates** | 10% | `X / 10` | *(Honesto / Desalineado)* |
| **PUNTUACIÓN GLOBAL TOTAL** | **100%** | **`XX / 100`** | **Calificación: [Grado]** |

---

## 3. Matriz de Hallazgos Pormenorizados (Itemized Findings)

Cada hallazgo identificado se documenta con su severidad, axioma defensivo vulnerado, ubicación exacta, análisis de impacto y parche sugerido.

### Hallazgo `[ID-01]`: `<Título Descriptivo del Fallo>`
* **Severidad:** `🔴 CRÍTICO` / `🟠 ALTO` / `🟡 MEDIO` / `⚪ BAJO`
* **Categoría:** Concurrencia / Seguridad / Error Containment / Tokens / Dependencias
* **Axioma mcptoon Vulnerado:** `Axioma X: <Nombre del Axioma>`
* **Ubicación:** `[archivo.py](file:///ruta/archivo.py#LXX-LYY)`
* **Evidencia del Código:**
```python
# Código vulnerable actual
```
* **Análisis Forense:** *(Explicar por qué este código falla en producción, en qué condiciones del sistema operativo se bloquea y qué consecuencias tiene).*
* **Propuesta de Remediación (Diff de Código):**
```python
# Código corregido siguiendo las prácticas defensivas de mcptoon
```

*(Repetir para cada hallazgo detectado)*

---

## 4. Auditoría de Optimización de Tokens (Token Footprint)

Si el repositorio interactúa con modelos LLM, servidores MCP o catálogos de herramientas:

* **Estrategia Actual de Esquemas:** *(¿Inyecta esquemas completos en cada turno? ¿Cuál es el consumo por llamada?)*
* **Consumo Estimado de Contexto:** `XX,XXX` tokens por turno.
* **Propuesta de Adopción mcptoon:**
  - Migración a índice compacto de nombres (`manifest --compact`).
  - Reducción proyectada de tokens: `de XX,XXX a YYY tokens (-ZZ.Z%)`.
  - Mecanismo de compresión heurística de salidas repetitivas (`ccr.py`).

---

## 5. Auditoría de Plataforma y Compatibilidad Windows

* **Uso de Rutas y Separadores:** *(¿Usa `pathlib.Path` o hardcodea `/`?)*
* **Manejo de Procesos y Señales:** *(¿Depende de `SIGALRM` que no existe en Windows? ¿Maneja `taskkill /T /F`?)*
* **Enlaces Simbólicos vs Junctions:** *(¿Requiere permisos de administrador o usa Directory Junctions?)*
* **Codificación de Consola:** *(¿Falla con `cp1252` al imprimir caracteres especiales o reconfigura UTF-8?)*

---

## 6. Hoja de Ruta y Recomendaciones de Adopción (Actionable Roadmap)

Plan de acción priorizado paso a paso para elevar el repositorio al estándar de excelencia de `mcptoon`:

1. **Fase Inmediata (Prioridad P0 - Blocker)**:
   - Parchear deadlocks de subprocesos y eliminar `shell=True`.
   - Reemplazar `except: pass` por retornos estructurados de diagnóstico.
2. **Fase de Endurecimiento (Prioridad P1 - Robustez & Seguridad)**:
   - Implementar drenado asíncrono de `stderr` con bombeo por hilos.
   - Forzar binding a `127.0.0.1` y añadir guardias de inyección de prompt.
3. **Fase de Optimización (Prioridad P2 - Eficiencia)**:
   - Adoptar índices compactos de catálogo para reducir costo de tokens.
   - Integrar compuertas de sincronización automática de documentación y tests.
