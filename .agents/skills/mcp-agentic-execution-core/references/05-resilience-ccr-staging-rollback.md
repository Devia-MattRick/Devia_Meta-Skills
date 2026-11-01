# Dimensión 05: Resiliencia Transaccional, Protocolo CCR Dual y FinOps

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core`.  
> **Propósito:** Formalizar la convergencia armónica entre el filtrado procedimental en RAM heap ($O(1)$) y la captura asíncrona en el almacén direccionado por contenido (CCR), definir los mecanismos de transaccionalidad durable (*Two-Phase Commit 2PC Staging Context* y *Rollback Hooks*) y gobernar la economía FinOps de reintentos con salvaguarda de fallback.

---

## 1. El Protocolo CCR Dual: "Cómputo en RAM, Trazabilidad en CCR"

Históricamente, los sistemas agénticos enfrentaban el dilema del "One-Way Door":
- Si se trunca un volcado de datos, el LLM queda bloqueado si más adelante necesita un campo accesorio.
- Si se reinyecta el volcado completo, se satura el contexto y se disparan los costes.

### 1.1 La Arquitectura de Doble Flujo
La arquitectura unificada ejecuta dos caminos concurrentes desacoplados:

```
                  [ API Externa / Base de Datos ]
                                │
                      Retorna 20 MB (JSON)
                                │
            ┌───────────────────┴───────────────────┐
            ▼                                       ▼
  [ FLUJO DE CÓMPUTO ]                    [ FLUJO DE AUDITORÍA (CCR) ]
  • Entra a memoria RAM Heap              • Proxy genera SHA-256 (12 chars).
    del Sandbox (64-512 MB).              • Escribe asíncronamente en:
  • Script ejecuta:                         ~/.mcptoon/ccr/<handle>.json
    .filter().slice().map()               • Cero impacto en hilo de cómputo.
  • Retorna ~180 tokens al LLM.           • Cuota LRU (200 MB por defecto).
  • GC purga los 19.9 MB restantes.       • No timer expiry durante la sesión.
            │                                       │
            └───────────────────┬───────────────────┘
                                ▼
         [ Salida Consolidada en el Contexto del LLM ]
         • Resumen ejecutivo filtrado (~180 tokens).
         • Metadato adjunto: Audit Handle: b4660fc34a54
```

1. **Eficiencia Inmediata:** El transformer consume únicamente ~180 tokens para razonar.
2. **Cero Pérdida de Información:** Si el operador humano en una fase HITL o un script forense necesita revisar los 20 MB sin procesar, se desreferencian mediante `ccr_store.retrieve("b4660fc34a54")`.

---

## 2. Transaccionalidad Durable: Two-Phase Commit (2PC) y Rollback Hooks

En secuencias que ejecutan mutaciones en múltiples sistemas de destino o en disco local, una excepción no controlada a mitad de un script (ej. en la línea 7 tras haber modificado un archivo en la línea 3) expone a inconsistencias de estado.

Se implementan dos capas de protección transaccional en `sandbox_adapter.py`:

### 2.1 Aislamiento por Buffer de Intenciones y Confinamiento Anti-TOCTOU (*2PC Staging Context*)
- Toda mutación física o generación de archivos dentro del sandbox se canaliza obligatoriamente hacia un directorio efímero:  
  `tempdir/.staging_<executionId>/`
- Durante la ejecución del script, el código puede escribir libremente en el espacio de staging bajo un **perímetro estricto de confinamiento Anti-TOCTOU**:
  1. **Validación Lexical `is_within`:** Prohibición absoluta de secuencias `..`, caracteres nulos `\0` y rutas absolutas que pretendan escapar de la jaula.
  2. **Prohibición Total de Symlinks:** Todo intento de crear, manipular o seguir un enlace simbólico (`os.path.islink`) dentro del staging aborta de inmediato con `PermissionError`.
  3. **Commit Atómico Verificado:** Al promover los archivos hacia producción, se re-verifica que la carpeta y archivos de destino no hayan sido sustituidos concurrentemente por enlaces simbólicos.
- **Fase 1 (Prepare):** El script finaliza con `success: true`.
- **Fase 2 (Commit):** El arnés promueve atómicamente todos los archivos hacia su destino final (resolviendo versionado o colisiones).
- **Rollback Atómico:** Si el script arroja un error (`TypeError`, `SyntaxError`, o interrupción por timeout), el manejador de contexto ejecuta `staging.rollback()`, purgando el directorio efímero completo sin dejar archivos huérfanos ni alterar el estado del sistema.

### 2.2 Funciones Simétricas de Compensación (*Rollback Hooks*)
- Para mutaciones que no pueden retrasarse (ej. llamadas a APIs REST externas de pago), el conector declara su función simétrica de reversión (`revertAction()`).
- Al ocurrir un colapso en el sandbox, el arnés ejecuta automáticamente `rollback({ executionId })`, llamando a las funciones de compensación en **orden cronológico inverso**.

---

## 3. FinOps y la Salvaguarda de Fallback Automático

La regeneración autorregresiva de scripts fallidos impone una penalización de costos asimétrica:
1. **Asimetría Input/Output:** Los tokens de salida cotizan entre **3x y 4x** más caros que los de entrada.
2. **Umbral Crítico de Falla:** Si la tasa de éxito en el primer intento (*First-Try Success Rate*) en un flujo de tareas desciende por debajo del **70%**, o si la tasa de errores de compilación supera el **25% – 30%**, el costo acumulado de regenerar código supera los ahorros de contexto.
3. **Regla de Fallback Automático:**  
   > *Ante una tasa de fallos sintácticos sostenida >25%, el sistema se repliega automáticamente al modo **Tool Calling Atómico optimizado** (utilizando `mcp_bridge` con esquemas `SLIM` y respuestas tabulares en `TOON v1.1`), evitando que la insistencia en generar código procedural incremente los costes.*
