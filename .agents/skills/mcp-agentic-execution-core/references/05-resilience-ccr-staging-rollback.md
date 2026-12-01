# Dimensión 05: Resiliencia Transaccional, Ejecución Durable (Sagas / Temporal), Protocolo CCR Dual y FinOps

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Formalizar el protocolo **CCR Dual** (cómputo RAM $O(1)$ + auditoría en disco), los mecanismos de transaccionalidad durable (**2PC Staging Anti-TOCTOU**, **Abort-and-Replay con Sagas** en `@cloudflare/codemode` y **Temporal + `ModelRetry`** en PydanticAI/Monty), los patrones de **integración CRM/ERP segura** (TLS/mTLS, webhooks HMAC-SHA256, anti-SSRF, bloqueo optimista con `ETags`, backoff exponencial + *Circuit Breaker* y ETL declarativo), las **claves de idempotencia** y la gobernanza **FinOps** de fallback automático.

---

## 1. El Protocolo CCR Dual: "Cómputo en RAM, Trazabilidad en CCR"

Históricamente, los sistemas agénticos enfrentaban el dilema del *"One-Way Door"*:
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

## 2. Transaccionalidad Local: Two-Phase Commit (2PC) y Rollback Hooks

En secuencias que ejecutan mutaciones en múltiples sistemas de destino o en disco local, una excepción no controlada a mitad de un script expone a inconsistencias de estado. Se implementan dos capas de protección transaccional en `sandbox_adapter.py`:

### 2.1 Aislamiento por Buffer de Intenciones y Confinamiento Anti-TOCTOU (*2PC Staging Context*)
- Toda mutación física o generación de archivos dentro del sandbox se canaliza obligatoriamente hacia un directorio efímero:  
  `tempdir/.staging_<executionId>/`
- Durante la ejecución del script, el código escribe bajo un **perímetro estricto de confinamiento Anti-TOCTOU**:
  1. **Validación Lexical `is_within`:** Prohibición absoluta de secuencias `..`, caracteres nulos `\0` y rutas absolutas que pretendan escapar de la jaula.
  2. **Prohibición Total de Symlinks:** Todo intento de crear, manipular o seguir un enlace simbólico (`os.path.islink`) dentro del staging aborta de inmediato con `PermissionError`.
  3. **Commit Atómico Verificado:** Al promover los archivos hacia producción, se re-verifica que la carpeta y archivos de destino no hayan sido sustituidos concurrentemente por enlaces simbólicos.
- **Fase 1 (Prepare):** El script finaliza con `success: true`.
- **Fase 2 (Commit):** El arnés promueve atómicamente todos los archivos hacia su destino final.
- **Rollback Atómico:** Si el script arroja un error (`TypeError`, `SyntaxError`, o timeout), el manejador ejecuta `staging.rollback()`, purgando el directorio efímero sin dejar archivos huérfanos.

### 2.2 Funciones Simétricas de Compensación (*Rollback Hooks*)
- Para mutaciones que no pueden diferirse en memoria (ej. llamadas a APIs REST externas de pago), el conector declara su función simétrica de reversión (`revertAction()` / `revert(input, result)`).
- Al ocurrir un colapso en el sandbox, el arnés ejecuta automáticamente `rollback({ executionId })`, invocando las funciones de compensación en **orden cronológico inverso**.

---

## 3. Ejecución Durable en Producción: Sagas, *Abort-and-Replay* y Temporal

Cuando el paso 4 de un script de 6 pasos lanza una excepción, Code Mode introduce un modo de fallo ausente en el bucle secuencial clásico: sin un registro granular de lo ya ejecutado, un agente que se autocorrije re-ejecutando el script **duplicará efectos secundarios no idempotentes**. Dos arquitecturas de producción (como el despliegue de GuruSup atendiendo 15 millones de mensajes/año con PydanticAI, Monty, Temporal y Logfire) resuelven esta brecha:

### 3.1 Runtime Durable con *Abort-and-Replay* y Compensación Saga (`@cloudflare/codemode 0.5.6`)
- **Desacoplamiento Executor / Connectors / Durable Object (`createCodemodeRuntime()`):** `DynamicWorkerExecutor` es efímero (`worker_loaders`, `globalOutbound: null`); la durabilidad reside en `CodemodeRuntime extends DurableObject` con **SQLite aislado**. *(Nota: `createCodeTool()`, `resolveProvider()` y `tanstackTools()` no pausan y excluyen herramientas con `requiresApproval`.)*
- **Bitácora Incremental en SQLite (`ToolLogEntry`):** Cada llamada de conector se persiste como fila secuencial (`seq`, `connector`, `method`, `args`, `result` con tope **1 MB** `MAX_DURABLE_VALUE_BYTES`, `requiresApproval` booleano estático, `ephemeral?`, `state`: `executing` → `applied` | `pending` | `reverted` | `error`).
- **Prevención de Resultados Fantasma:** Si ocurre una caída entre `executing` y `applied`, la llamada se trata como incompleta y nunca se sirve un resultado fantasma.
- **Protocolo de Pausa y Reanudación (*Abort-and-Replay*):** Al tocar una acción marcada con `requiresApproval: true`, el runtime la registra como `pending`, aborta el Worker inmediatamente y retorna `ProxyToolOutput` con **`{ status: "paused", executionId, pending: PendingAction[], calls? }`**. Tras aprobarse con `runtime.approve({ executionId })`, el script se re-ejecuta desde el inicio sirviendo al instante los pasos previos `applied` desde SQLite.
- **Cinco Reglas de Determinismo, Concurrencia y Ciclo de Vida:**
  1. **Concurrencia vs. Secuencialidad en Flujos Pausables:** `Promise.all` es inofensivo en corridas que nunca se pausan; sin embargo, si el script puede pausarse y reanudarse (`requiresApproval: true`), **NO existe `codemode.all()`** y las llamadas a conectores deben aguardarse secuencialmente (`await a(); await b();`), ya que `Promise.all` altera el orden de llegada al cursor `seq` y dispara `"Codemode replay divergence at step N"` (incluso si las lecturas usan `replay: "reexecute"`).
  2. **Aislamiento de No-Determinismo:** Envolver únicamente trabajo no determinista **ajeno a conectores** (`crypto.randomUUID()`, `Date.now()`, `fetch` permitido vía `Fetcher`) dentro de `codemode.step(name, fn)`.
  3. **Lecturas Pesadas sin Inflar SQLite:** Marcar lecturas idempotentes pesadas con `replay: "reexecute"` (no almacena resultado en SQLite, pero sigue validando orden `seq` y no puede combinarse con `requiresApproval: true`).
  4. **Compensación vs. Detención:** `runtime.reject({ seq, executionId })` retorna `boolean` y cierra la ejecución en `"rejected"` sin revertir; `runtime.rollback({ executionId })` ejecuta manejadores `revert(input, result)` en orden cronológico inverso.
  5. **Higiene de Expiración:** Programar cron sobre `expirePaused({ maxAgeMs })` (24 horas por defecto) para liberar recursos retenidos mediante `disposeExecution`.

### 3.2 Ejecución Durable con *VM Snapshotting* (PydanticAI + Monty / OpenCode `psychoscript`) y Temporal
- **Instantáneas de Máquina Virtual (*VM Snapshotting*):** Implementado en **Pydantic Monty** y en el runtime `psychoscript` de **OpenCode** (`Tool.durable`). Al invocar una función externa o suspenderse por aprobación humana, el intérprete serializa su estado interno en un bloque compacto de bytes —**unos pocos kilobytes en Monty frente a gigabytes en una microVM**— y reanuda exactamente en esa instrucción sin reejecutar el inicio del script.
- **Concurrencia Real (`asyncio.gather()`) sobre Temporal Activities:** Bajo `TemporalDurability`, `run_code` ejecuta Monty dentro del workflow mientras cada llamada anidada cruza una **Temporal Activity** independiente. `asyncio.gather()` sí corre concurrentemente en modo `'parallel'` (predeterminado en Temporal), sujeto a tres reglas: (1) usar `parallel_execution_mode='sequential'` si un hook/tool (`before_tool_execute`) hace `await` previo al paso, (2) desactivar timeout de Monty, `eager` y `speculate` dentro de workflows para preservar determinismo de *replay*, y (3) Monty solo acepta argumentos posicionales en `asyncio.gather()` (`return_exceptions=True` lanza `NotImplementedError`).
- **Recuperación Sin Fugas ni Duplicación (`ModelRetry`):** Ante una **caída ordinaria de worker Temporal**, el workflow reconstruye el REPL local mediante *replay* determinista sin emitir `ModelRetry` (reintentando únicamente la Activity interrumpida). Solo ante **pérdida/expiración de sesión en sandbox remoto** (`pydantic-monty>=1.5.0`) o cuando una herramienta anidada lanza `_ModelRetry`, `run_code` emite un `ModelRetry` estructurado que **omite detalles internos del host** mientras **enumera explícitamente las llamadas anidadas ya iniciadas** para evitar duplicar mutaciones.

### 3.3 Contratos Universales de Idempotencia y Errores Diagnósticos
En toda arquitectura de producción se exige:
1. **Claves de Idempotencia:** Suministradas por el llamador (`Idempotency-Key` UUID v4, ver §6.1) en cualquier herramienta que mute estado.
2. **Errores Diagnósticos Estructurados:** Retornar desde el sandbox nombre de herramienta, código HTTP y *stack trace* sanitizado (sin credenciales ni rutas internas) para habilitar la autocorrección segura.

---

## 4. FinOps y la Salvaguarda de Fallback Automático

La regeneración autorregresiva de scripts fallidos impone una penalización de costos severa por la asimetría económica entre tokens de entrada y salida:
1. **Asimetría Input/Output:** Los tokens de salida cotizan habitualmente entre **3x y 8x** más caros que los de entrada (4:1 en clase GPT-4.1; 5:1 en clase Sonnet; ver modelado TCO completo en [`02-tokenomics-and-bpe-optimization.md`](02-tokenomics-and-bpe-optimization.md)).
2. **Umbral Crítico de Falla:** Si la tasa de éxito en el primer intento (*First-Try Success Rate*) desciende por debajo del **70%**, o si la tasa de errores de compilación/sintaxis supera el **25% – 30%**, el costo acumulado de regenerar código supera los ahorros de contexto.
3. **Regla de Fallback Automático:**  
   > *Ante una tasa de fallos sintácticos sostenida >25%, el sistema se repliega automáticamente al modo **Tool Calling Atómico optimizado** (`core_gateway.py` con esquemas `SLIM` y respuestas tabulares en `TOON v1.1`), evitando que la insistencia en generar código procedural incremente los costes.*

---

## 5. Integración Segura con Plataformas CRM/ERP y Webhooks

El servidor/gateway MCP actúa como puente de orquestación ante APIs empresariales externas siguiendo configuraciones específicas por plataforma y transporte cifrado:

| Plataforma CRM / ERP | Mecanismo de Autenticación Canónico | Recomendación de Seguridad Operativa |
| :--- | :--- | :--- |
| **Salesforce** | *Connected Apps* con OAuth2 JWT Bearer o Client Credentials. | Crear un *Integration User* acotado exclusivamente a los objetos requeridos; habilitar *Event Monitoring*. |
| **HubSpot** | *Private Apps* con access token dedicado u OAuth2. | Configurar scopes granulares (ej. `crm.objects.contacts.read`); prohibir API keys globales legacy. |
| **Microsoft Dynamics 365** | Microsoft Entra ID (Azure AD) OAuth2. | Registrar una *Application User* no interactiva con rol de seguridad mínimo en Dataverse. |
| **Enterprise Relational Core / SQL CRM** | BD relacional multi-tenant (PostgreSQL/SQL Server) con RLS y aislamiento de inquilinos. | Resolver `tenant_id` desde contexto criptográfico de sesión; invocar vía RPC transaccional, ORM o Gateway REST. |

- **Requisitos de Transporte (TLS / mTLS):** Toda comunicación MCP–CRM exige **TLS 1.2 o TLS 1.3** con suites AEAD (prohibidos TLS 1.0/1.1, RC4, 3DES, CBC). En despliegues financieros o gubernamentales, exigir **Mutual TLS (mTLS)** con certificados X.509.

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
  Note over MS: Higieniza HTML oculto, normaliza NFKD<br/>Envuelve en Context Provenance
  MS-->>MC: 200 OK CallToolResult { isError: false, content: [...] }
  MC-->>AI: Contexto sanitizado inyectado al LLM
```

### 5.1 Webhooks Seguros: Firmas HMAC-SHA256 y Anti-SSRF
Para sincronización bidireccional en tiempo real (Salesforce *Platform Events*, HubSpot Webhooks, Dynamics Change Tracking):
1. **Verificación Criptográfica HMAC-SHA256 y Anti-Replay (`core_gateway.verify_webhook_hmac()`):** Validar la firma en tiempo constante (`hmac.compare_digest`) y verificar deriva máxima (`max_drift_seconds = 300`):
   ```python
   import hashlib, hmac, time

   def verify_crm_webhook(raw_body: bytes, signature_header: str, secret: str, max_drift_seconds: int = 300) -> bool:
       if not signature_header or not secret:
           return False
       try:
           # Formato esperado: "t=1786891200,v1=9a8b7c6d..." (estilo Stripe/HubSpot)
           parts = dict(item.split("=", 1) for item in signature_header.split(",") if "=" in item)
           timestamp = int(parts.get("t", 0))
           received_sig = parts.get("v1", "")
       except (ValueError, TypeError):
           return False
       if abs(time.time() - timestamp) > max_drift_seconds:
           return False
       payload_to_verify = f"{timestamp}.".encode("utf-8") + raw_body
       expected_sig = hmac.new(secret.encode("utf-8"), payload_to_verify, hashlib.sha256).hexdigest()
       return hmac.compare_digest(expected_sig, received_sig)
   ```
2. **Mitigación SSRF en Callbacks (`core_gateway.validate_outbound_url_anti_ssrf()`):**
   - Permitir exclusivamente `https://`; prohibir `file://`, `gopher://`, `ftp://`.
   - Bloquear `127.0.0.0/8`, `169.254.169.254` (metadatos cloud) y redes privadas RFC 1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`).
   - Resolver DNS previamente y verificar que la IP final no pertenezca a rangos reservados antes de abrir la conexión.
   - Rechazar payloads entrantes superiores a **1 MB** para mitigar DoS por agotamiento de memoria.

---

## 6. Idempotencia HTTP, Bloqueo Optimista, Resiliencia de Red y ETL Declarativo

### 6.1 Claves de Idempotencia (`Idempotency-Key`) y Bloqueo Optimista (*Optimistic Locking*)
- **`Idempotency-Key` (UUID v4):** Para toda operación `POST` no idempotente (creación de contactos, facturación, contratos), generar un UUID v4 en la cabecera `Idempotency-Key` y cachear en Redis el par `Idempotency-Key -> Response` con **TTL de 24 horas** para evitar duplicados ante timeouts de red.
- **Bloqueo Optimista frente a *Last-Write-Wins*:** Prohibido sobrescribir registros concurrentemente sin control. Usar cabeceras `If-Match` con el `ETag` de la última lectura o validar `updated_at` en BD (`UPDATE deals SET stage = ... WHERE id = ... AND updated_at = :last_seen_timestamp`). Si afecta 0 filas, retornar `CallToolResult(isError=True)` indicando conflicto de concurrencia para que el LLM refresque el estado.

### 6.2 Backoff Exponencial con *Full Jitter* y Patrón Disyuntor (*Circuit Breaker*)
Ante errores transitorios (`HTTP 429`, `502`, `503`, `504`), aplicar retroceso exponencial acotado con **Full Jitter** para evitar *Thundering Herd*:
```python
import time, random

def execute_crm_call_with_backoff(api_call_fn, max_retries: int = 5, base_delay: float = 1.0, max_delay: float = 30.0):
    for attempt in range(1, max_retries + 1):
        try:
            return api_call_fn()
        except TransientNetworkException as exc:
            if attempt == max_retries:
                raise exc
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            time.sleep(random.uniform(0, delay))
```
Y proteger los servicios aguas abajo mediante un **Disyuntor (*Circuit Breaker*)** de 3 estados:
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
- **Reglas de Transición:** **5 errores consecutivos en 60 segundos** abren el circuito; en **Abierto** toda petición se rechaza en <5 ms sin tocar la red; tras **30 segundos** pasa a **Semi-Abierto** permitiendo 1 petición de sondeo (si triunfa cierra el circuito; si falla lo reabre por **60 segundos**).

### 6.3 Mapeo y Transformación Declarativa de Datos (ETL Ligero)
Desacoplar el modelo canónico agéntico de esquemas propietarios (Salesforce/Dynamics) aplicando filtrado de exposición mínima y validación Zod/Pydantic pre-inserción:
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
El filtro `strip_fields` impide la *Exposición Excesiva de Datos* bloqueando campos bancarios, SSN o notas internas sensibles antes de alcanzar el contexto del modelo.
