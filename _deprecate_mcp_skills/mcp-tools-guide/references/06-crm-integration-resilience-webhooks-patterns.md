# 06 — Integración de CRM Externos, Webhooks Seguros, Idempotencia y Resiliencia

> **Propósito:** Definir los patrones arquitectónicos y operacionales para la conexión segura entre el servidor MCP y sistemas CRM empresariales (Salesforce, HubSpot, Microsoft Dynamics 365, plataformas CRM relacionales propietarias), garantizando idempotencia transaccional, seguridad en webhooks, tolerancia a fallos y resiliencia de red.

---

## 1. Conectividad y Autenticación con Plataformas CRM

El servidor MCP actúa como puente de orquestación ante las APIs RESTful de las plataformas CRM. Cada plataforma exige configuraciones de seguridad particulares:

| Plataforma CRM | Mecanismo de Autenticación Canónico | Recomendación de Seguridad Operativa |
|:---|:---|:---|
| **Salesforce** | *Connected Apps* con flujo OAuth2 JWT Bearer o Client Credentials. | Crear un *Integration User* con perfil acotado exclusivamente a los objetos CRM requeridos; habilitar *Event Monitoring*. |
| **HubSpot** | *Private Apps* con access token dedicado o integración OAuth2. | Configurar scopes granulares (ej. `crm.objects.contacts.read`); no usar API keys globales legacy. |
| **Microsoft Dynamics 365** | Azure Active Directory (Microsoft Entra ID) OAuth2. | Registrar una *Application User* no interactiva (*non-interactive user*) con rol de seguridad mínimo en Dataverse. |
| **Enterprise Relational Core / SQL CRM** | Base de datos relacional multi-tenant (PostgreSQL/SQL Server) con Row-Level Security (RLS) y aislamiento de inquilinos. | Resolver contexto de inquilino (`tenant_id`) desde contexto criptográfico de sesión; invocar vía RPC transaccional, ORM o Gateway REST. |

### Requisitos de Capa de Transporte (TLS)
- **HTTPS Mandatorio:** Toda comunicación MCP–CRM debe forzar TLS 1.2 o TLS 1.3 con suites de cifrado fuertes (*AEAD ciphers*).
- **Prohibición de Cifrados Débiles:** Deshabilitar soporte para TLS 1.0, TLS 1.1 y cifrados basados en RC4, 3DES o CBC.
- **Mutual TLS (mTLS):** En despliegues gubernamentales o financieros, exigir autenticación mutua mediante certificados X.509 entre el servidor MCP y el gateway del CRM.

---

## 2. Flujo Completo de Integración Auditada MCP–CRM

```mermaid
sequenceDiagram
  autonumber
  participant AI as Aplicación AI (Host / Agente)
  participant MC as MCP Client
  participant MS as MCP Server (Gateway)
  participant CRM as Sistema CRM (Salesforce / HubSpot)

  AI->>MC: Solicita datos o mutación comercial
  MC->>MS: server/discover()
  MS-->>MC: Protocolo 2026-07-28 y capacidades (tools, resources)
  MC->>MS: tools/call crm_lookup_contact(id="0038d...")
  Note over MS: Valida cabeceras L7 (Mcp-Method, Mcp-Name)<br/>Verifica scopes OAuth 2.1 del llamador
  MS->>CRM: GET /services/data/v60.0/sobjects/Contact/0038d...
  Note over CRM: Aplica Rate-Limit y RBAC interno
  CRM-->>MS: 200 OK { id, name, email, notes }
  Note over MS: Higieniza HTML oculto, normaliza NFKD<br/>Envuelve en <untrusted_crm_data>
  MS-->>MC: 200 OK CallToolResult { isError: false, content: [...] }
  MC-->>AI: Contexto sanitizado inyectado al LLM
```

---

## 3. Webhooks Seguros y Recepción de Eventos en Tiempo Real

Para sincronizaciones bidireccionales en tiempo real (Salesforce *Platform Events*, HubSpot Webhooks, Dynamics Change Tracking):

### 3.1 Verificación Criptográfica de Firmas HMAC-SHA256
Todo webhook entrante desde un CRM debe estar firmado digitalmente. El servidor receptor debe verificar la firma antes de procesar el cuerpo:

```python
import hashlib
import hmac
import time

def verify_crm_webhook(raw_body: bytes, signature_header: str, secret: str, max_drift_seconds: int = 300) -> bool:
    """
    Verifica firma HMAC-SHA256 en tiempo constante y valida marcas de tiempo anti-replay.
    """
    if not signature_header or not secret:
        return False

    try:
        # Formato esperado: "t=1786891200,v1=9a8b7c6d..." (estilo Stripe/HubSpot)
        parts = dict(item.split("=") for item in signature_header.split(","))
        timestamp = int(parts.get("t", 0))
        received_sig = parts.get("v1", "")
    except Exception:
        return False

    # Mitigación de Ataques de Repetición (Anti-Replay)
    if abs(time.time() - timestamp) > max_drift_seconds:
        return False

    payload_to_verify = f"{timestamp}.".encode("utf-8") + raw_body
    expected_sig = hmac.new(secret.encode("utf-8"), payload_to_verify, hashlib.sha256).hexdigest()

    # Comparación en tiempo constante para mitigar timing attacks
    return hmac.compare_digest(expected_sig, received_sig)
```

### 3.2 Mitigación de SSRF (Server-Side Request Forgery) en Webhooks
Si el servidor MCP permite configurar URLs de retorno (*callbacks*) o registra webhooks dinámicos:
- **Validación de Esquema:** Permitir exclusivamente `https://`. Prohibir terminantemente `file://`, `gopher://`, `ftp://`.
- **Bloqueo de Rangos Locales y Metadatos de Nube:**
  - `127.0.0.0/8` (localhost)
  - `169.254.169.254` (servicio de metadatos de AWS/GCP/Azure)
  - `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` (RFC 1918 redes privadas)
- **Resolución DNS Segura:** Resolver el dominio previamente y comprobar que la IP final no pertenece a rangos reservados antes de abrir la conexión HTTP.
- **Límites de Carga:** Configurar el servidor web receptor para rechazar cuerpos superiores a 1 MB para prevenir ataques de denegación de servicio por agotamiento de memoria.

---

## 4. Idempotencia y Prevención de Condiciones de Carrera (*Race Conditions*)

### 4.1 Claves de Idempotencia (`Idempotency-Key`)
En redes distribuidas, los fallos de timeout pueden ocurrir después de que el CRM procesó la transacción pero antes de que el servidor MCP recibiera la confirmación.
- Para toda operación de escritura `POST` no idempotente (creación de contactos, facturación, emisión de contratos), el servidor MCP debe generar un identificador único **UUID v4** y enviarlo en la cabecera `Idempotency-Key` hacia la API del CRM.
- El servidor MCP almacena en Redis el par `Idempotency-Key -> Response` con TTL de 24 horas. Si el agente reintenta la misma llamada, el servidor devuelve la respuesta previa almacenada sin duplicar el registro en el CRM.

### 4.2 Bloqueo Optimista (*Optimistic Locking*) y Prevención de Colisiones
Cuando dos agentes o un agente y un usuario humano actualizan el mismo registro casi simultáneamente:
- **Antipadrón:** *Last-Write-Wins* (la última escritura sobrescribe sin control, destruyendo datos).
- **Patrón Canónico:** Utilizar cabeceras `If-Match` con el `ETag` del registro devuelto en la última lectura, o validar que la columna `updated_at` en base de datos coincida con el valor leído antes de aplicar el cambio (`UPDATE deals SET stage = ... WHERE id = ... AND updated_at = :last_seen_timestamp`).
- Si la condición no casa (0 filas afectadas), el servidor retorna un error `isError: true` indicando conflicto de concurrencia para que el modelo refresque los datos antes de reintentar.

---

## 5. Resiliencia de Red: Reintentos con Backoff y Disyuntor (*Circuit Breaker*)

### 5.1 Reintentos con Retroceso Exponencial y Jitter
Ante errores transitorios de red o límites de tasa (`HTTP 429`, `HTTP 502`, `HTTP 503`, `HTTP 504`):
- Se debe aplicar un retroceso exponencial acotado.
- Es mandatorio añadir **Jitter aleatorio** para evitar el efecto de rebaño atronador (*Thundering Herd*) sobre la API del CRM.

```python
import time
import random

def execute_crm_call_with_backoff(api_call_fn, max_retries: int = 5, base_delay: float = 1.0, max_delay: float = 30.0):
    for attempt in range(1, max_retries + 1):
        try:
            return api_call_fn()
        except TransientNetworkException as exc:
            if attempt == max_retries:
                raise exc
            # Retroceso exponencial con Full Jitter
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            jittered_delay = random.uniform(0, delay)
            time.sleep(jittered_delay)
```

### 5.2 Patrón Disyuntor (*Circuit Breaker*)
Para evitar degradar la infraestructura del CRM cuando el servicio sufre una caída generalizada:

```
          ┌────────────────────────────────────────────────────────┐
          │                    ESTADOS DEL DISYUNTOR               │
          ├─────────────────┬──────────────────┬───────────────────┤
          │ Cerrado (Normal)│ Abierto (Fallo)  │ Semi-Abierto      │
          │ Todo el tráfico │ Peticiones caen  │ Prueba de tráfico │
          │ fluye hacia CRM │ de inmediato (503│ controlado tras   │
          │                 │ sin tocar CRM)   │ ventana de enfriar│
          └─────────────────┴──────────────────┴───────────────────┘
```

**Lógica Operativa:**
1. Si el umbral de fallos consecutivos alcanza 5 errores en una ventana de 60 segundos, el disyuntor transiciona a **Abierto**.
2. En estado Abierto, toda invocación subsiguiente se rechaza inmediatamente con un error limpio de sobrecarga sin realizar peticiones de red.
3. Transcurridos 30 segundos de enfriamiento, el circuito pasa a **Semi-Abierto**, permitiendo pasar una única petición de sondeo. Si es exitosa, se restablece a **Cerrado**; si falla, se abre nuevamente por 60 segundos.

---

## 6. Mapeo y Transformación Declarativa de Datos (ETL Ligero)

Para desacoplar el modelo de datos canónico del ecosistema agéntico respecto a esquemas propietarios de Salesforce o Dynamics, se define un esquema de transformación declarativo:

```yaml
# crm_mapping_rules.yaml
entities:
  Contact:
    source_target: "salesforce.Contact"
    canonical_model: "Canonical.Contact"
    field_mappings:
      id: "Id"
      first_name: "FirstName"
      last_name: "LastName"
      email: "Email"
      phone: "MobilePhone"
      title: "Title"
    transformations:
      email: "normalize_lowercase"
      phone: "e164_format"
      created_at: "to_iso8601_utc"
    security_filters:
      strip_fields: ["SSN__c", "CreditCardToken__c", "InternalNotes__c"]
      max_field_lengths:
        description: 2000
```

### Beneficios del Mapeo Aislado:
- **Prevención de Exposición Excesiva de Datos (*Excessive Data Exposure*):** El filtro `strip_fields` garantiza que datos bancarios, números de seguro social o notas internas sensibles del CRM jamás se expongan al contexto del LLM.
- **Sanitización Pre-Inserción:** Todo dato transformado se valida contra esquemas Zod o Pydantic antes de ser consumido por el núcleo del sistema.
