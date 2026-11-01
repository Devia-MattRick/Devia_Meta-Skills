# Dimensión 06: Human-in-the-Loop (HITL), Inspección AST y Protocolo Criptográfico MRTR (SEP-2322)

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core` (v3.2.0).  
> **Propósito:** Formalizar la doble barrera de contención preventiva para operaciones mutativas y destructivas, combinando el análisis estático sintáctico mediante Árboles de Sintaxis Abstracta (AST) en microsegundos con el estándar normativo de Solicitudes de Múltiples Viajes (**MRTR - SEP-2322**) blindado con HMAC-SHA256, inmutabilidad de parámetros y consumo de uso único.

---

## 1. El Dilema de HITL en Ejecuciones Monolíticas y Redes Distribuidas

En sistemas agénticos, las pausas en memoria basadas en un identificador efímero (`executionId`) colapsan ante entornos distribuidos, balanceadores de carga o ataques de repetición. Si un agente suspende una acción y el cliente devuelve la llamada con argumentos alterados (ej. cambiando un descuento de 10% a 100%), una pausa no criptográfica ejecuta la mutación fraudulenta (*Parameter Tampering*).

La arquitectura unificada implementa la **Doble Barrera Preventiva**:

```
┌────────────────────────────────────────────────────────────────────────┐
│              DOBLE BARRERA PREVENTIVA PARA OPERACIONES HITL            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 1: INSPECCIÓN ESTÁTICA AST PRE-FLIGHT (ast_guard.py)           │
│ • Analizador en microsegundos (<1ms) sobre el AST del código.          │
│ • Veta constructores prohibidos (eval, exec, __import__, fs escapes).  │
│ • Detecta llamadas mutativas/destructivas (delete, drop, transfer).    │
│ • Si detecta mutación en contexto no interactivo: CANCELA EJECUCIÓN.   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Pasa validación sintáctica
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│ BARRERA 2: PROTOCOLO CRIPTOGRÁFICO MRTR (SEP-2322)                     │
│ • Conector emite InputRequiredResult (resultType: "input_required").   │
│ • Token requestState firmado con HMAC-SHA256 vinculando ahash y nonce. │
│ • Operador humano autoriza los parámetros exactos en interfaz.         │
│ • Reanudación: valida firma, ahash == SHA256(args) y consumo único.   │
│ • Ataques de manipulación o repetición: abortados de inmediato.        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Inspección Sintáctica Pre-Flight con AST y Mutabilidad Contract-First

Antes de ejecutar cualquier bloque de código en el sandbox, el texto se procesa con `ast_guard.py` (usando el módulo estándar `ast` de Python):

### 2.1 Mitigación de la Evasión por Verbos (VULN-ARCH-006)
Confiar exclusivamente en una lista de verbos como `delete` o `drop` permite evasiones donde acciones destructivas usan verbos alternativos (`patch_dependency`, `kill_process`, `apply_migration`, `put_s3`, `overwrite_file`). La arquitectura implementa dos capas de contención:
1. **Evaluación Contract-First de Metadatos Tipados:** Si la herramienta define metadatos tipados (esquemas Zod o contratos MCP), se consultan directamente `isMutating`, `sideEffects` y `riskLevel`.
2. **Patrón Fail-Closed por Defecto con Allowlist de Lectura:**
   - Métodos reconocidos como solo lectura (`get`, `read`, `list`, `search`, `describe`, `inspect`, `check`, `estimate`, `find`, `query`, `count`, `verify`, `fetch`, `show`, `view`, `diff`) ejecutan sin pausa.
   - Cualquier método no clasificado explícitamente como solo lectura o coincidente con `MUTATIVE_PATTERNS` suspende la ejecución y exige aprobación HITL vía MRTR.
3. **Veto de Primitivas Inseguras:** Prohíbe terminantemente `eval`, `exec`, `compile`, `__import__`, `input` (`VULN-SAST-010`), metaprogramación reflexiva (`__subclasses__`, `__bases__`, `__globals__`, `__code__`, `__closure__`), e IPs privadas anti-SSRF (RFC 1918).
4. **Determinismo Instantáneo:** El análisis AST se ejecuta en menos de 1 ms, sin incurrir en latencia perceptible para el usuario.

---

## 3. Especificación Criptográfica de Solicitudes Multi-Viaje (MRTR)

Cuando una herramienta requiere intervención humana (HITL), el servidor o sandbox no bloquea el hilo con un sleep ni mantiene conexiones SSE abiertas: emite un resultado canónico `InputRequiredResult`.

### 3.1 Estructura de `InputRequiredResult`
```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "result": {
    "resultType": "input_required",
    "requestState": "eyJnZW5fdGltZSI...|f8a3c9b4e1d...",
    "inputRequests": {
      "confirm_action": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "ALERTA: ¿Autoriza transferir 5,000 USD a la cuenta 'acc_99'?",
          "requestedSchema": {
            "type": "object",
            "properties": {
              "approved": { "type": "boolean" },
              "notes": { "type": "string" }
            },
            "required": ["approved"],
            "additionalProperties": false
          }
        }
      }
    }
  }
}
```

### 3.2 Los Tres Invariantes Criptográficos Mandatorios

1. **Vinculación Matemática de Parámetros (`ahash`):**  
   El token `requestState` encapsula el digest SHA-256 de los argumentos canónicos ordenados:
   $$\text{ahash} = \text{SHA256}(\text{canonicalize}(args))$$
   Si al reanudar la llamada los argumentos han cambiado en un solo byte, la verificación colapsa con `PermissionError: Parameter tampering detected`.

2. **Invariante de Uso Único (*Single-Use Enforcement*):**  
   Cada token incorpora un `nonce` criptográfico aleatorio. Al procesar la autorización, el servidor verifica y almacena el `nonce` de forma atómica en un almacén compartido (Redis `SETNX` o registro local). Si un atacante reenvía el token (`Replay Attack`), es rechazado de inmediato.

3. **Expiración Estricta (TTL):**  
   El token caduca automáticamente transcurridos 300 segundos (5 minutos), impidiendo que consentimientos desatendidos puedan redimirse en el futuro.
