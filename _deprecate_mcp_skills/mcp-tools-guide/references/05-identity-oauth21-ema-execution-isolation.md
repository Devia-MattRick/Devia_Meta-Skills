# 05 — Seguridad de Identidad, Endurecimiento OAuth 2.1, Gobernanza EMA y Aislamiento de Ejecución

> **Propósito:** Establecer los requisitos de seguridad de identidad en transportes HTTP y stdio, erradicación del antipadrón *Token Passthrough*, flujo normativo OAuth 2.1 con Metadatos PRM/CIMD, Enterprise-Managed Authorization (EMA) y blindaje del entorno de ejecución del servidor MCP.

---

## 1. El Problema del Diputado Confundido (*Confused Deputy*) en Proxies MCP

En arquitecturas donde se despliega un proxy MCP intermediario (`mcp-proxy`) ante servidores de autorización externos, surge una vulnerabilidad de delegación ilegítima:
1. Un atacante registra un cliente OAuth legítimo en apariencia pero configura el parámetro `redirect_uri` hacia un dominio bajo su control (`https://attacker.com/oauth/callback`).
2. El atacante induce a un empleado corporativo a hacer clic en un enlace manipulado.
3. Si el empleado conserva una sesión de consentimiento activa en su navegador, el servidor de autorización emite el código de autorización automáticamente.
4. El proxy MCP canjea el código por un token de acceso corporativo de alta potestad y lo envía hacia el dominio del atacante.

> **Defensa Forense:** Todo servidor MCP que opere sobre transporte HTTP debe actuar como un **Servidor de Recursos OAuth 2.1 independiente**, validando de forma rigurosa el reclamo de audiencia (`aud`) y el identificador de recurso (`resource`, RFC 8707) para confirmar que el token fue emitido específicamente para él, antes de procesar cualquier invocación de herramienta.

---

## 2. Prohibición Categórica de Retransmisión de Tokens (*Token Passthrough*)

### ¿Qué es el Token Passthrough?
Reenviar directamente el token de acceso JWT del usuario cliente o de la nube a través del servidor MCP hacia las APIs aguas abajo del CRM (Salesforce, HubSpot, Dynamics 365).

```
❌ ANTIPATRÓN PROHIBIDO (Token Passthrough):
   Cliente (Host) ──── [Token JWT de Usuario] ───► Servidor MCP ──── [Mismo Token JWT] ───► CRM API

✅ PATRÓN AUTORIZADO (Servidor de Recursos Independiente):
   Cliente (Host) ──── [Token MCP Scoped] ───────► Servidor MCP (Valida aud y scope)
                                                          │
                                         [Token Exchange RFC 8693 / EMA]
                                                          │
                                                          ▼
                                                   API del CRM (Auditoría Clara)
```

### Razones Técnicas de Prohibición:
1. **Destrucción de la Trazabilidad Forense:** En los registros de auditoría del CRM, las mutaciones aparecen como ejecutadas interactivamente por el usuario humano en persona, impidiendo a los analistas forenses discernir si una acción fue realizada manualmente o por un agente autónomo vía MCP.
2. **Ruptura del Aislamiento de Cuotas y Rate Limits:** El CRM aplica límites de tasa al usuario global en lugar de diferenciar el tráfico de herramientas del tráfico interactivo.
3. **Violación del Mínimo Privilegio:** Expone tokens de amplio alcance corporativo a componentes intermedios de red.

---

## 3. Flujo Normativo OAuth 2.1 sobre HTTP (Especificación 2026-07-28)

Los servidores basados en `stdio` obtienen sus credenciales **exclusivamente de variables de entorno locales**. Para servidores HTTP, rige el flujo normativo estricto:

```mermaid
sequenceDiagram
    autonumber
    participant C as Cliente MCP
    participant S as Servidor MCP
    participant AS as Servidor de Autorización (IdP)

    C->>S: POST /mcp (sin token o scope insuficiente)
    S-->>C: HTTP 401 Unauthorized + WWW-Authenticate (PRM)
    C->>S: GET /.well-known/oauth-protected-resource
    S-->>C: Documento JSON PRM (RFC 9728)
    C->>AS: Descubrimiento OIDC/RFC 8414 (Valida issuer exacto)
    AS-->>C: Metadatos AS
    C->>AS: Flujo de Autorización / Token Exchange
    AS-->>C: Token con iss validado (RFC 9207)
    C->>S: POST /mcp con Bearer Token específico y scoped
    S-->>C: HTTP 200 OK (Ejecución autorizada)
```

### 3.1 Desafío Inicial y Metadatos de Recurso Protegido (PRM - RFC 9728)
Ante una solicitud no autorizada, el servidor responde con `HTTP 401` indicando la ruta del documento PRM y los alcances mínimos:
```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer realm="mcp", resource_metadata="https://mcp-crm.empresa.com/.well-known/oauth-protected-resource", scope="crm:contacts:read"
```

El documento obtenido en `/.well-known/oauth-protected-resource` especifica:
```json
{
  "resource": "https://mcp-crm.empresa.com/mcp",
  "authorization_servers": ["https://auth.empresa.com"],
  "scopes_supported": ["crm:contacts:read", "crm:deals:write", "crm:admin:export"]
}
```

### 3.2 Validación Estricta de Emisor (RFC 9207)
- **Validación del Documento de Descubrimiento:** El cliente debe comprobar que el campo `"issuer"` dentro del JSON del servidor de autorización coincida **de forma idéntica con la URL desde la cual se descargó el documento** (RFC 8414).
- **Parámetro `iss` en la Respuesta de Autorización (RFC 9207 / SEP-2468):** El servidor de autorización debe incluir `iss` en el callback y el cliente debe validarlo antes de intercambiar el código, eliminando ataques de confusión de AS (*AS Mix-Up Attacks*).

### 3.3 Deprecación Formal de DCR en favor de CIMD
- **Deprecación de DCR (RFC 7591):** La especificación `2026-07-28` depreca el Registro Dinámico de Clientes en favor de **Documentos de Metadatos de ID de Cliente (CIMD)** y pre-registro estático.
- **Aislamiento por Emisor (SEP-2352):** Las credenciales de cliente quedan unidas al emisor que las acuñó; está prohibido compartirlas entre distintos servidores de autorización.
- **Entornos CLI / Escritorio (SEP-837):** En caso de compatibilidad heredada con DCR, se debe definir explícitamente `application_type: "native"` para evitar rechazos en redirecciones a `localhost`.

### 3.4 Autorización Escalonada (*Step-Up Authorization Flow*)
Si durante una sesión el agente necesita ejecutar una herramienta de escritura y recibe un nuevo desafío `401` exigiendo `scope="crm:deals:write"`:
1. El cliente trata el desafío como autoritativo para esa operación concreta.
2. **Calcula la unión matemática de alcances:**
   $$\texttt{NuevoScope} = \texttt{ScopesActuales} \cup \texttt{ScopesDesafiados} = \text{"crm:contacts:read crm:deals:write"}$$
3. Solicita la re-autorización incremental sin perder los permisos ya concedidos. Si falla tras 2 reintentos, aborta la operación.

---

## 4. Gobernanza Empresarial: Enterprise-Managed Authorization (EMA - SEP-990)

El flujo OAuth individual por usuario introduce tres riesgos graves en organizaciones de ventas:
- Falta de visibilidad y control central de TI sobre los permisos otorgados por cada empleado.
- Riesgo de mezcla de cuentas personales y de empresa (*Personal/Enterprise Account Mix-Up*).
- Fatiga constante ante pantallas de consentimiento que degradan la productividad.

### Especificación EMA (`ext-auth`)
Estabilizada en junio de 2026, la extensión oficial **Enterprise-Managed Authorization (EMA)** permite a los administradores de TI gestionar el acceso a los servidores MCP directamente desde el Proveedor de Identidad corporativo (IdP como Okta, Entra ID o Google Workspace mediante *Cross App Access - XAA*):
- **Zero-Touch OAuth:** Cuando el empleado se autentica en su cliente corporativo (Claude, VS Code, Aplicación Web o Desktop empresarial), hereda automáticamente los accesos a los servidores MCP configurados para su grupo o unidad organizativa.
- **Cero Pantallas de Consentimiento Interactivo:** La delegación de permisos ocurre a nivel de directorio corporativo.
- **Revocación Centralizada:** Si el empleado es dado de baja en el IdP, el acceso a todos los servidores MCP del CRM se extingue instantáneamente.

---

## 5. Aislamiento y Endurecimiento del Entorno de Ejecución (OS / Contenedores)

El servidor MCP debe desplegarse bajo un régimen estricto de **Zero-Trust en el sistema operativo**:

### 5.1 Enrutamiento y Red
- **Validación de Cabecera `Origin`:** En servidores HTTP, validar rigurosamente la cabecera `Origin` para neutralizar ataques de *DNS Rebinding*.
- **Enlace de Red en Desarrollo Local:** Si se ejecuta un servidor local, enlazar el socket exclusivamente a `127.0.0.1` (o sockets UNIX). **Prohibido terminantemente enlazar a `0.0.0.0`**.
- **Filtrado de Salida de Red (*Egress Filtering*):** Mediante políticas de red en Kubernetes o firewalls, restringir el tráfico saliente del servidor MCP para que **solo pueda comunicarse con los dominios exactos del CRM y del IdP**, bloqueando cualquier conexión hacia internet pública no autorizada.

### 5.2 Contenerización y Privilegios
- **Usuario No Root:** El proceso debe correr bajo un usuario sin privilegios de sistema (`USER 10001:10001`).
- **Sistema de Archivos de Solo Lectura (*Read-Only Filesystem*):** Montar el contenedor con `readOnlyRootFilesystem: true`, asignando volúmenes temporales efímeros en RAM (`tmpfs`) únicamente si se requiere cacheo local temporal.
- **Perfiles de Seguridad Activos:** Desplegar con perfiles estrictos de `AppArmor` o `seccomp` que restrinjan llamadas al sistema operativo (`ptrace`, montaje de dispositivos).

### 5.3 Prohibición Absoluta de Shell Interpolation
Si una herramienta MCP ejecuta comandos auxiliares locales del sistema operativo:
```python
# ❌ VULNERABILIDAD RCE CRÍTICA:
os.system(f"crm-cli export --id {params.contact_id}")
subprocess.run(f"crm-cli export --id {params.contact_id}", shell=True)

# ✅ PATRÓN SEGURO PARAMETRIZADO:
subprocess.run(["crm-cli", "export", "--id", params.contact_id], shell=False, check=True)
```

### 5.4 Auditoría de Dependencias y Pinning de SDKs
- Fijar versiones exactas de los SDKs oficiales de MCP (`@modelcontextprotocol/sdk`, `mcp-python`).
- Deshabilitar actualizaciones automáticas de herramientas de terceros sin revisión previa de diferencias (*diff checks*).
- Implementar fijación de certificados SSL (*Certificate Pinning*) o verificación de firmas de código en la cadena de despliegue.
