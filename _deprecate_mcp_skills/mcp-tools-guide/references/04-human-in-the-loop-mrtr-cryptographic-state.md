# 04 — Human-in-the-Loop, Solicitudes Multi-Viaje (MRTR) y Gestión Criptográfica del Estado

> **Propósito:** Especificación técnica canónica para la implementación de confirmación humana obligatoria (*Human-in-the-Loop - HITL*) mediante el patrón de Solicitudes de Múltiples Viajes (*Multi Round-Trip Requests - MRTR*, SEP-2322) y blindaje criptográfico de tokens `requestState` ante ataques de repetición o manipulación.

---

## 1. La Evolución de la Elicitación en MCP: Del SSE Abierto al MRTR

En las versiones iniciales de MCP (`2025-11-25`), cuando un servidor requería intervención humana para confirmar una acción o solicitar parámetros faltantes, debía emitir una petición inversa hacia el cliente manteniendo una conexión abierta mediante Server-Sent Events (SSE).

### Prohibición de Peticiones Inversas del Servidor (SEP-2260)
La especificación `2026-07-28` **prohíbe tajantemente las peticiones iniciadas por el servidor fuera del procesamiento activo de una solicitud del cliente** (SEP-2260). El mecanismo anterior se reemplaza por el patrón normativo de **Solicitudes de Múltiples Viajes (MRTR - SEP-2322)**.

```
       CLIENTE MCP (Host / Agente)                    SERVIDOR MCP (CRM Gateway)
                 │                                              │
                 │ 1. tools/call crm_update_deal (id: "req-1")  │
                 ├─────────────────────────────────────────────►│
                 │                                              │ ¿Requiere HITL? SÍ.
                 │                                              │ Genera requestState firmado
                 │ 2. InputRequiredResult (resultType: "input_required")
                 │◄─────────────────────────────────────────────┤
                 │                                              │
    [Despliega UI de confirmación                               │
     Operador humano autoriza]                                  │
                 │                                              │
                 │ 3. tools/call crm_update_deal (id: "req-2")  │
                 │    + requestState + inputResponses           │
                 ├─────────────────────────────────────────────►│
                 │                                              │ Verifica firma, TTL y
                 │                                              │ consumo único (Single-Use).
                 │                                              │ Ejecuta mutación en CRM.
                 │ 4. CallToolResult (resultType: "complete")   │
                 │◄─────────────────────────────────────────────┤
```

---

## 2. Anatomía del Objeto `InputRequiredResult`

Bajo el estándar MRTR, toda respuesta emitida por un servidor MCP declara el campo de discriminación `resultType`:
- `"complete"`: La ejecución de la herramienta finalizó exitosamente o con un error de negocio (`isError: true`).
- `"input_required"`: La ejecución se suspende a la espera de confirmación humana o datos complementarios.

### Estructura JSON Canónica de `InputRequiredResult`
```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "result": {
    "resultType": "input_required",
    "requestState": "eyJnZW5fdGltZSI6MTc4Njg5...|f8a3c9b4e1d...",
    "inputRequests": {
      "confirm_deal_closure": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "ALERTA DE SEGURIDAD COMERCIAL: ¿Autoriza cambiar la oportunidad 'OPP-9481' a etapa 'Closed Won' aplicando un 25% de descuento?",
          "requestedSchema": {
            "type": "object",
            "properties": {
              "approved": {
                "type": "boolean",
                "description": "Marque para autorizar la transacción en Salesforce."
              },
              "approver_notes": {
                "type": "string",
                "description": "Justificación gerencial de la excepción comercial."
              }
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

### Componentes Fundamentales:
1. **`inputRequests`:** Mapa donde cada clave es un identificador local único asignado por el servidor y el valor es el objeto de solicitud dirigido al cliente:
   - `ElicitRequest` con `method: "elicitation/create"` para formularios o confirmaciones.
   - `CreateMessageRequest` para muestreo controlado.
   - `ListRootsRequest` (en entornos legacy).
2. **`requestState`:** Cadena opaca con significado exclusivo para el servidor que encapsula el contexto de ejecución en pausa.
   > **Regla de Caja Negra para el Cliente:** Los clientes MCP tienen estrictamente prohibido inspeccionar, decodificar, alterar o asumir cualquier estructura sobre el contenido de `requestState`. Deben devolverlo intacto.

---

## 3. El Ciclo de Reintento del Cliente

Una vez capturada la aprobación del operador humano:
1. El cliente **NO reutiliza el identificador original JSON-RPC**. Genera una nueva petición `tools/call` con un **nuevo `id`** (ej. `"req-002"`).
2. Proporciona los argumentos originales de la herramienta.
3. Adjunta la propiedad `requestState` con la cadena exacta devuelta por el servidor.
4. Adjunta el mapa `inputResponses`, donde cada clave se corresponde con `inputRequests`:

```json
{
  "jsonrpc": "2.0",
  "id": "req-002",
  "method": "tools/call",
  "params": {
    "name": "crm.deals.update_stage",
    "arguments": {
      "opportunity_id": "OPP-9481",
      "stage": "Closed Won",
      "discount_percent": 25.0
    },
    "requestState": "eyJnZW5fdGltZSI6MTc4Njg5...|f8a3c9b4e1d...",
    "inputResponses": {
      "confirm_deal_closure": {
        "action": "accept",
        "content": {
          "approved": true,
          "approver_notes": "Aprobado por el Director Regional vía Slack"
        }
      }
    }
  }
}
```

---

## 4. Análisis Forense de Vectores de Ataque sobre `requestState`

Debido a que el token `requestState` transita a través del cliente (que puede ser un entorno comprometido, un navegador infectado o un script manipulado por un adversario), existen tres vectores de ataque críticos:

1. **Manipulación de Argumentos Aprobados (Privilege Escalation):**
   - El operador humano aprueba un descuento del 10% para la oportunidad `OPP-100`.
   - El cliente intercepta la respuesta y en la llamada subsecuente envía `discount_percent: 100.0` o `opportunity_id: OPP-SECRET`. Si el servidor solo verifica que `approved == true`, la mutación no autorizada se consolida.
2. **Ataques de Repetición (*Replay Attacks*):**
   - El atacante captura un `requestState` válido ya aprobado y lo reenvía en múltiples peticiones paralelas para aplicar repetidamente créditos financieros o eliminar registros sucesivos.
3. **Suplantación de Usuario (*User Misbinding*):**
   - Un usuario con rol básico intercepta el `requestState` generado por un administrador y lo presenta bajo su propia sesión para redimir privilegios ajenos.

---

## 5. Los Tres Invariantes Criptográficos Mandatorios

Para neutralizar los vectores anteriores, todo servidor MCP que implemente MRTR debe cumplir de forma inexcusable:

### Invariante 1: Autenticación e Integridad Criptográfica del Token
El `requestState` debe ser un token firmado (HMAC-SHA256) o cifrado (JWE con AES-256-GCM) emitido con una clave secreta rotativa exclusiva del servidor. El payload debe vincular criptográficamente cuatro dimensiones:
$$\texttt{Payload} = \{ \texttt{uid}: \text{ID del usuario}, \ \texttt{tool}: \text{Nombre exacto}, \ \texttt{ahash}: \text{SHA256(Args Canónicos)}, \ \texttt{nonce}: \text{UUID aleatorio}, \ \texttt{exp}: \text{Timestamp + TTL} \}$$
- Si los argumentos cambian un solo byte respecto a los aprobados, `ahash` no coincidirá y el servidor aborta la operación.
- El TTL (`exp`) no debe superar **300 segundos (5 minutos)**.

### Invariante 2: Cumplimiento de Uso Único (*Single-Use Enforcement*)
Las firmas y marcas de tiempo no impiden el reenvío concurrente dentro de la ventana de 5 minutos.
- El servidor debe extraer el `nonce` o `jti` del token.
- Antes de invocar la API del CRM, el servidor registra el `nonce` de forma atómica en un almacén compartido (Redis mediante `SET key value NX EX 300` o PostgreSQL con `INSERT ... ON CONFLICT DO NOTHING`).
- Si el `nonce` ya existe en el almacén, el servidor **rechaza de inmediato la petición con un error de seguridad**, garantizando que cada consentimiento humano se consuma como máximo **una sola vez**.

### Invariante 3: Resiliencia ante Respuestas Parciales
El servidor no debe asumir que el cliente devolverá todos los datos en el primer viaje. Si el cliente devuelve `inputResponses` con campos incompletos, el servidor debe emitir un **nuevo `InputRequiredResult`** solicitando el campo faltante, en lugar de colapsar la conexión con un error de protocolo.

---

## 6. Implementación de Referencia Criptográfica (Python)

```python
import hmac
import hashlib
import json
import time
import os

SECRET_KEY = os.environ.get("MCP_MRTR_SECRET", "super-secret-system-key-32-bytes!").encode("utf-8")
TTL_SECONDS = 300

def mint_request_state(user_id: str, tool_name: str, args_dict: dict, nonce: str) -> str:
    """Acuña un token requestState blindado con HMAC-SHA256."""
    # 1. Serialización canónica determinista de argumentos
    canonical_args = json.dumps(args_dict, sort_keys=True, separators=(",", ":"))
    args_hash = hashlib.sha256(canonical_args.encode("utf-8")).hexdigest()

    payload = {
        "uid": user_id,
        "tool": tool_name,
        "ahash": args_hash,
        "nonce": nonce,
        "exp": int(time.time()) + TTL_SECONDS
    }

    raw_payload = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    signature = hmac.new(SECRET_KEY, raw_payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{raw_payload}|{signature}"

def verify_request_state(token: str, current_user_id: str, current_tool: str, current_args: dict, redis_client) -> dict:
    """Verifica integridad, identidad, inmutabilidad de argumentos y uso único."""
    try:
        raw_payload, signature = token.rsplit("|", 1)
    except ValueError:
        raise PermissionError("Estructura de requestState malformada.")

    # Verificación de firma criptográfica
    expected_sig = hmac.new(SECRET_KEY, raw_payload.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected_sig):
        raise PermissionError("Firma criptográfica de requestState inválida (posible manipulación).")

    data = json.loads(raw_payload)

    # Verificación de expiración
    if time.time() > data.get("exp", 0):
        raise PermissionError("El consentimiento humano ha expirado; repita la operación.")

    # Verificación de vinculación de sujeto y herramienta
    if data.get("uid") != current_user_id or data.get("tool") != current_tool:
        raise PermissionError("Discrepancia de identidad o herramienta en requestState.")

    # Verificación de inmutabilidad de argumentos
    current_canonical = json.dumps(current_args, sort_keys=True, separators=(",", ":"))
    current_hash = hashlib.sha256(current_canonical.encode("utf-8")).hexdigest()
    if data.get("ahash") != current_hash:
        raise PermissionError("Los argumentos de la herramienta fueron modificados tras la aprobación humana.")

    # Consumo único atómico en Redis (Single-Use Invariant)
    nonce = data.get("nonce")
    is_new = redis_client.set(f"mcp:consumed_nonce:{nonce}", "1", nx=True, ex=TTL_SECONDS)
    if not is_new:
        raise PermissionError("Ataque de repetición detectado: este requestState ya fue consumido.")

    return data
```
