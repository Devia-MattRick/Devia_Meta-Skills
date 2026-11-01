# Rúbrica de Evaluación y Calificación Forense (mcptoon Standard)

Esta rúbrica estandarizada define los criterios objetivos y cuantitativos para evaluar y calificar repositorios externos de software bajo la metodología forense de `mcptoon`.

---

## Dimensiones de Evaluación Forense

La evaluación forense se descompone en 6 dimensiones críticas ponderadas. La puntuación global se calcula sobre una escala de **0 a 100 puntos**:

```text
PUNTUACIÓN GLOBAL = (Robustez * 0.25) + (Seguridad * 0.25) + (Error Transparency * 0.15)
                    + (Optimización Tokens * 0.15) + (Dependencias * 0.10) + (Alineación & Gates * 0.10)
```

---

### Dimensión 1: Robustez y Seguridad en Concurrencia (Peso: 25%)

Evalúa la inmunidad del código frente a bloqueos de E/S, cuelgues de subprocesos y agotamiento de recursos del sistema operativo.

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Todos los subprocesos tienen timeouts explícitos; drenado asíncrono de pipes de `stderr` implementado (evita deadlocks de 4KB/64KB); manejo de señales/EOF inmediato; limpieza garantizada de árboles de procesos huérfanos. |
| **Aceptable** | 70 - 89 | La mayoría de subprocesos tienen timeouts; no hay uso flagrante de buffers bloqueantes; faltan pruebas adversarias de procesos mudos o lentos. |
| **Deficiente** | 40 - 69 | Subprocesos sin `timeout=`; llamadas a `readline()` bloqueantes sin deadlines; riesgo latente de buffer starvation si el hijo emite logs voluminosos. |
| **Crítico** | 0 - 39 | Presencia directa de pipes desatendidos (`stdout=PIPE, stderr=PIPE` sin drenaje); subprocesos colgados congelan la aplicación permanentemente; acumulación masiva de procesos zombis. |

---

### Dimensión 2: Seguridad y Endurecimiento de Superficie de Ataque (Peso: 25%)

Evalúa la protección contra inyección de prompts, secuestro de comandos, fugas de credenciales y exposición de red.

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Enlace exclusivo a `127.0.0.1` por defecto con verificación de `Origin`/`Host`; autenticación obligatoria para interfaces externas; sanitización activa contra inyecciones de prompt (espacios de ancho cero y homoglifos fullwidth); cero credenciales en código; bloqueo preventivo de operaciones destructivas. |
| **Aceptable** | 70 - 89 | Loopback por defecto; sin credenciales en código; protecciones de prompt básicas sin normalización de homoglifos; falta guardia explícita para comandos destructivos. |
| **Deficiente** | 40 - 69 | Enlace a `0.0.0.0` sin autenticación forzada; vulnerabilidad a CSRF o DNS Rebinding; ausencia total de filtros para prompt injection en salidas de herramientas. |
| **Crítico** | 0 - 39 | Uso de `shell=True` con parámetros interpolados de usuario (Command Injection); credenciales/tokens API en texto plano en el repositorio; ejecución irrestricta de comandos destructivos sin confirmación. |

---

### Dimensión 3: Transparencia de Errores y Diagnóstico Honesto (Peso: 15%)

Evalúa si el software informa con veracidad los fallos o si enmascara errores catastróficos como operaciones exitosas.

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Cero capturas genéricas silenciosas (`bare except` o `except Exception: pass`); distinción inequívoca entre "recurso vacío" y "recurso con error"; métricas honestas en CLI; preservación de los últimos bytes (`tail`) de logs para diagnóstico certero. |
| **Aceptable** | 70 - 89 | Pocas capturas genéricas, debidamente registradas en logs; métricas generalmente fiables; pequeñas discrepancias en el manejo de salidas truncadas. |
| **Deficiente** | 40 - 69 | Métricas engañosas (e.g. servidores caídos contabilizados como saludables o con 0 herramientas); truncamiento inicial de stderr que esconde causas raíz. |
| **Crítico** | 0 - 39 | Silenciamiento sistemático de excepciones con `except: pass` o `return []`; fallos de red o disco reportados como "Todo en orden"; imposibilidad de diagnosticar la causa raíz sin depurador. |

---

### Dimensión 4: Optimización de Tokens y Eficiencia de Contexto (Peso: 15%)

Evalúa el impacto del diseño en la ventana de contexto de los modelos LLM (especialmente relevante para clientes y servidores MCP).

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Inyección diferida de esquemas (los esquemas no entran al prompt por defecto); catálogo indexado por nombres compactos (-90% a -99% tokens); compresión heurística de respuestas voluminosas con recuperación reversible; huellas de caché con fingerprint de contenido. |
| **Aceptable** | 70 - 89 | Esquemas simplificados; reducción de payloads repetitivos; caché básica con TTL sin fingerprinting de drift. |
| **Deficiente** | 40 - 69 | Inyección completa de todos los esquemas JSON crudos en cada turno; payloads repetitivos no deduplicados; desborde de ventana de contexto en catálogos medianos (>30 herramientas). |
| **Crítico** | 0 - 39 | Desperdicio masivo de contexto (>50,000 tokens por turno innecesarios); incapacidad de operar en modelos con ventanas de contexto pequeñas; sin mecanismos de caché. |

---

### Dimensión 5: Arquitectura y Huella de Dependencias (Peso: 10%)

Evalúa el acoplamiento a librerías externas y el riesgo de cadena de suministro.

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Cero dependencias externas (`dependencies = []`), basado 100% en biblioteca estándar; tamaño de empaquetado ultra-ligero (<1 MB); instalación instantánea y aislada; verificación automática en CI. |
| **Aceptable** | 70 - 89 | Dependencias estrictamente acotadas y justificadas; sin librerías abandonadas o redundantes; lockfiles fijados con hash criptográfico. |
| **Deficiente** | 40 - 69 | Árbol de dependencias voluminoso (>50 paquetes transitivos); paquetes redundantes (e.g. múltiples librerías HTTP); vulnerabilidad a roturas por updates de dependencias. |
| **Crítico** | 0 - 39 | Dependencias con vulnerabilidades CVE activas conocidas; binarios no auditados compilados en tiempo de instalación; instalación rota en entornos sin compilador C/C++. |

---

### Dimensión 6: Veracidad de Reclamaciones y Compuertas de Deriva (Peso: 10%)

Evalúa la honestidad técnica, la coincidencia entre claims de documentación y código real, y la compatibilidad multiplataforma.

| Nivel | Puntos | Criterios Forenses Observados |
|---|---|---|
| **Excelente** | 90 - 100 | Insignias (badges) y números en README sincronizados mecánicamente con la ejecución real de tests; compuertas de deriva (drift gates) en releases; soporte explícito de primer nivel para Windows (junctions, paths, encoding); frontmatters de skills 100% compatibles con parsers estrictos. |
| **Aceptable** | 70 - 89 | Documentación precisa y actualizada manualmente; soporte multiplataforma funcional con pequeñas excepciones menores. |
| **Deficiente** | 40 - 69 | Discrepancia detectable entre números publicitados y la suite real de tests; fallos en Windows por asunciones de rutas POSIX o symlinks que requieren admin. |
| **Crítico** | 0 - 39 | Reclamaciones falsas demostrables (benchmarks inventados o incomprobables); releases desfasadas en canales oficiales; scripts de instalación que corrompen archivos de configuración de usuarios sin respaldo. |

---

## Escala de Certificación Forense

| Calificación Global | Rango de Puntos | Veredicto Forense |
|---|---|---|
| **A+ (mcptoon Grade)** | 95 - 100 | **Excepcional.** Resistencia adversaria probada, cero dependencias, resiliencia total multiplataforma. |
| **A (Producción Robusta)** | 85 - 94 | **Apto para Producción.** Excelente higiene de código, riesgos mínimos y bien mitigados. |
| **B (Aceptable con Observaciones)** | 70 - 84 | **Requiere Ajustes.** Seguro para entornos controlados, pero presenta riesgos latentes de concurrencia o tokens. |
| **C (Frágil / Alto Riesgo)** | 50 - 69 | **No Recomendado.** Riesgos de deadlocks, degradación silenciosa o inyecciones detectadas. |
| **F (Inseguro / Crítico)** | 0 - 49 | **Rechazado.** Fallos estructurales severos, buffers bloqueantes, inyección de comandos o claims fraudulentos. |
