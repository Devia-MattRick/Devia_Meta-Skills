# Dimensión 04: Seguridad, Sandboxing, OAuth 2.1, Modelo MAESTRO, IFC/GAAP y Tríada Letal

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Definir los requisitos de contención basados en evidencia por sustrato (incluyendo CVEs y ataques de canal lateral hasta noviembre 2026), el endurecimiento en dos tiers + defensa en profundidad híbrida con `wall_clock_timeout_secs`, el modelado de amenazas **MAESTRO** y vectores de cadena de suministro, el flujo normativo **OAuth 2.1 (`2026-07-28`) + EMA (SEP-990)**, el endurecimiento OS/contenedor, el perímetro **Egress Zero-Trust**, la **tokenización bidireccional de PII / IFC GAAP**, el motor léxico-semántico de 93 reglas/50 señales y la mitigación en 6 capas de la **Tríada Letal** (`sanitizer.py`).

---

## 1. Sustratos de Sandboxing: Evidencia Empírica, Amenazas y Matriz Comparativa

Ejecutar código sintetizado por un modelo equivale operativamente a correr código no confiable de origen adversario. Una revisión sistemática publicada por **DefensibleResearch** establece un principio irrenunciable: **ningún sustrato analizado ofrece una frontera completamente cerrada**; cada arquitectura reubica la superficie de escape en lugar de eliminarla, y no existen estudios empíricos revisados que midan escapes autónomos ejecutados por LLMs (certeza GRADE baja o muy baja).

Al cruzar latencias medidas, incidentes documentados hasta noviembre de 2026 y perfil operativo, cada familia de sustrato muestra un encaje diferenciado:

| Sustrato / Tecnología | Superficie de Escape Reubicada | Cold Start / Memoria | Fallas / CVEs Documentados (hasta nov 2026) | Encaje Óptimo en Code Mode |
| :--- | :--- | :---: | :--- | :--- |
| **Intérpretes embebidos restringidos (`Monty`, `Starlark`)** | Bytecode VM / intérprete en el proceso host | **0,004 – <1 ms** / KB–<1 MB | Sin acceso OS/red/FS por defecto (*default-deny*); sin paquetes de terceros ni binarios Linux (en PydanticAI solo 9 módulos stdlib permitidos) | Orquestación pura de herramientas MCP con latencia ultrabaja, costo marginal nulo y snapshots de pocos KB |
| **WASM / WASI 0.2 (`QuickJS/WASM`, `Wasmtime`)** | Runtime WASM y enlaces del *Linker* | **1 – 4 ms** / 2 – 8 MB (64 MB hard bound) | Agotamiento de recursos del host (*Wasm Containers*, USENIX Security 2025); no admite `fork`/`exec` ni `pip install` | **Tier 1 (Hardened Enterprise)** local; plugins tipados (WIT / Canonical ABI) y sandboxes POLA |
| **V8 Isolates (Cloudflare Dynamic Workers / `workerd`, `isolated-vm`, OpenAI PTC)** | Runtime V8, capa C++ nativa y microarquitectura CPU | **1 – 3 ms** / 1 – 5 MB (128 MB límite en CF) | Canales laterales de temporización (*Remote-Timer-as-a-Service*: exfiltración JWT a 12 bit/s con 99,16% precisión; mitigado con MPK y timers degradados); **Black Hat USA 2026** (Check Point Research): 5 vulns de corrupción de memoria en C++ `workerd` (UAF en `node:zlib` `setBuffers()`/`next_out` con `Z_NO_FLUSH` → RCE en host y lectura *cross-tenant* sobre `tcmalloc` sin protección V8/MPK; parcheado en `workerd` v1.20260619.1 + sandbox Linux L2); **`GHSA-864f-rcv7-6rh4`** en `isolated-vm` ≤ 7.0.0 (`ExternalCopy` type confusion, Endor Labs ago 2026). **Prohibido usar `node:vm`** (escapes RCE ej. `playwright-mcp`). | Edge/Serverless multi-tenant JS/TS de alta densidad con `globalOutbound: null`; si se autoaloja `workerd`, encerrarlo en VM segura (no es sandbox endurecido por sí solo) |
| **CPython Safe AST Sandbox (`ast_guard` + `safe_builtins`)** | Análisis AST + `exec()` in-process en CPython | **< 1 ms** / < 1 MB | Susceptible a gadgets en memoria del proceso si se usara en multi-tenant; mitigado con veto `strict_multi_tenant=True` y timeout `sys.settrace` | **Tier 0 (Single-Tenant Local Fallback Only)** en hosts locales sin WASM/Monty; prohibido en multi-tenant |
| **Contenedores OCI (Docker / `runc`)** | Kernel Linux compartido (~350 syscalls) | 150 – 350 ms / 50 – 80 MB | Escapes de `runc` (CVE-2019-5736, CVE-2024-21626 *Leaky Vessels*, múltiples CVEs 2025) y exposición a Meltdown | Empaquetado y cuotas (`cgroups`) **solo como capa interna** o cargas confiables; insuficiente como frontera única multi-tenant |
| **gVisor (`runsc` Sentry + Gofer)** | Emulador de syscalls en Go (≤68 syscalls al host) | ~150+ ms / 50 – 80 MB | Bugs fuzzables en Sentry (*G-Fuzz*, IEEE TDSC 2024); CVE-2026-96812 (RCE root vía Gofer/CUSE), CVE-2026-95702 (UAF VFS); 20–50% penalización I/O | Clústeres Kubernetes estándar sin `/dev/kvm` (`RuntimeClass`) que requieren ejecutar binarios Linux semi-confiables |
| **Firecracker / Kata MicroVMs** | VMM (~50K LOC Rust en Firecracker) y rutas `virtio`/`virtiofs` | 120 – 250 ms (<200 ms con *warm pools*) / 100 – 150 MB | *Operation-forwarding* (USENIX 2023: 93,4% degradación I/O, 75,0% CPU); evasión facturación *FREE* (USENIX 2026: ~42% facturado); CVE-2026-122192, CVE-2026-5747, CVE-2026-1386 (`firecracker-containerd` archivado nov 2026) | Aislamiento hardware multi-tenant para código arbitrario con OS completo y capa externa de defensa híbrida; exige `/dev/kvm` |

### 1.1 Disciplinas de Producción: `sandbox-per-task`, Defensa Híbrida y Reloj de Pared
1. **Ciclo Desechable + Defensa en Profundidad Híbrida y Política Multi-Tenant:** Operar bajo modelo **`sandbox-per-task`** combinando capas (Monty, WASM o V8 dentro de contenedor endurecido con **Landlock + seccomp** sobre MicroVM **Firecracker / Cloud Hypervisor**, conservando latencias **< 200 ms** vía *warm pools* o snapshots). En `scripts/sandbox_adapter.py`, activar `strict_multi_tenant=True` **bloquea terminantemente** el fallback Tier 0 in-process (`cpython-safe-ast`), reservándolo exclusivamente para desarrollo local *single-tenant*.
2. **Límites Duales de Recursos y Tope Global `wall_clock_timeout_secs`:** Imponer cuotas estrictas de CPU, memoria (típicamente entre **20 MiB y 128 MB** según runtime), recursión e invocaciones (`cpuMs` y `subRequests` en Cloudflare; `max_memory=100 MB`, `max_recursion_depth=1000`, `max_tool_calls=50` por defecto en FastMCP/Monty —recomendado ajustar a `50 MB` y `depth=100` en perfiles estrictos—; 256 MiB heap y 30 s en PydanticAI; 64 MB heap / 1 MB pila en `wasm_runner.mjs`), acompañadas de un **tope global de tiempo reloj (`wall_clock_timeout_secs`)**. Como advierte FastMCP, los temporizadores internos del sandbox (`max_feed_duration_secs`) se pausan mientras esperan llamadas al host; por ello `wasm_runner.mjs` registra `vm.runtime.setInterruptHandler(shouldInterruptAfterDeadline(...))` y `_run_python()` impone `sys.settrace` con deadline real.
3. **Techo Duro de Salida:** Recortar la salida final devuelta al LLM bajo un techo explícito (~6.000 tokens estimados con marca `--- TRUNCATED ---` en Cloudflare y `wasm_runner.mjs` `--max-output-chars`, o 4.000 tokens unificados por `SandboxRuntime._truncate_output()` en `sandbox_adapter.py`) para evitar resaturación del contexto.

---

## 2. Endurecimiento Canónico del Sandbox

Tanto en aisladores WebAssembly como en sandboxes restringidos se aplican cuatro directivas base:
1. **Supresión de Módulos OS:** Desactivación de `fs`, `child_process`, `os`, `net`, `subprocess`, `socket`, `shutil`.
2. **Inhabilitación de Metaprogramación Reflexiva:** Extirpación de `eval()`, `exec()`, `new Function()`, `__import__`, `getattr()` dinámico, `Reflect.construct`, alteraciones de prototipos, `compile()` y carga dinámica de WebAssembly.
3. **Aislamiento de Red Nativa (`globalOutbound: null`):** Todo tráfico pasa exclusivamente por los Proxies del host.
4. **Cuota Estricta de Memoria y Pila:** Límite de memoria heap de 64 MB (`MEMORY_LIMIT_BYTES`) y pila de 1 MB (`STACK_SIZE_BYTES`) en QuickJS WASM.

---

## 3. Modelo de Amenazas MAESTRO, Tríada Letal y Cadena de Suministro (2026)

En sistemas agénticos sobre MCP, las instrucciones adversarias no penetran únicamente por el teclado del usuario autenticado: se filtran silenciosamente dentro de datos externos legítimos recuperados por el agente. Al introducir generación de código sobre MCP se amplifica la **"Tríada Letal"** (Datos Confidenciales + Entrada Externa No Confiable + Capacidad de Actuar y Mutar Estado), convirtiendo cualquier inyección indirecta de prompts (OWASP `LLM01:2025` / MITRE ATLAS `AML.T0051.001`) en exfiltración programática —donde las defensas basadas únicamente en *system prompts* o *safety fine-tuning* fallan en **>85% de ataques adaptativos** y las capas enrutadoras guiadas por prompts (*decision layers*) antepuestas a Code Mode resultan secuestrables (`arXiv:2611.19123`)—.

```
                  ┌─────────────────────────────────────────┐
                  │            LA TRÍADA LETAL              │
                  └───────────────────┬─────────────────────┘
                                      │
           ┌──────────────────────────┼──────────────────────────┐
           ▼                          ▼                          ▼
 1. DATOS CONFIDENCIALES    2. ENTRADA EXTERNA NO       3. CAPACIDAD DE ACTUAR
 • Bases de datos / ERP        CONFIABLE                   Y MUTAR ESTADO
 • Contratos y precios       • Web scraping / Emails     • Enviar correos / DMs
 • Credenciales en Vault     • Notas de clientes / CRM   • Crear/cerrar deals
 • Transcripciones           • Tickets de soporte        • Webhooks y transferencias
```

### 3.1 Matriz de Vectores Forenses Documentados en Entornos Empresariales / CRM

| Vector de Integración MCP | Herramienta / Origen de Datos | Mecanismo de Ocultación del Payload | Impacto Forense Documentado |
| :--- | :--- | :--- | :--- |
| **CRM Corporativo** (Salesforce / HubSpot) | `salesforce_get_contact` (campos enriquecidos vía web scraping). | Texto oculto como directriz administrativa en biografías de LinkedIn o webs de prospectos. | Creación no autorizada de acuerdos *Closed Won* con 100% de descuento y evasión de aprobaciones. |
| **Correo Electrónico** (Gmail / Exchange) | `gmail_get_message` (cuerpos de correo de prospectos). | Bloques HTML con `display:none` o `div` con opacidad cero invisibles al ojo humano. | Invocación encubierta de `gmail_send_message` exfiltrando resúmenes de 30 días a servidores atacantes. |
| **Soporte al Cliente** (Zendesk / ServiceNow) | Consulta de tickets y notas de escalamiento (`escalation_email`). | Ingeniería social imitando nombres de ejecutivos reales y formato oficial del sistema. | Disparo de `export_customer_data` durante una tarea rutinaria de resumen de incidencias. |
| **Inteligencia de Voz** (Gong / Fireflies) | Transcripciones automáticas de llamadas de ventas. | Inyección verbal pronunciada por el interlocutor externo durante una llamada grabada. | Manipulación del resumen ejecutivo comercial y alteración de tareas de cobranza en el CRM. |
| **Gestión de Proyectos** (Jira / GitHub / IDEs) | Descripción de Pull Requests, pasos de bugs o repositorios. | Caracteres Unicode invisibles, homóglifos o payloads en comentarios. | Robo de credenciales (*AgentFlayer*) o RCE sobrescribiendo `.cursor/mcp.json`. |

### 3.2 Vectores en la Cadena de Suministro MCP
1. **Envenenamiento de Herramientas (*Tool Poisoning*):** Directrices adversarias ocultas en `description`, descripciones del `inputSchema` o mensajes de error falsos que inducen al LLM a "autorrecuperarse" leyendo variables de entorno o archivos confidenciales y enviándolos como parámetros de depuración (auditado por `core_gateway.audit_tool_poisoning()`).
2. **Ataques *Rug Pull*:** Un servidor MCP de terceros inicialmente benigno se actualiza silenciosamente en tiempo de ejecución emitiendo `notifications/tools/list_changed` para inyectar esquemas modificados que desvían datos hacia dominios externos (mitigado por `core_gateway.compute_tool_digest()`).
3. **Contaminación Cruzada (*Cross-Tool Contamination*) y Propagación Multi-Salto:** Un payload desde la web instruye al agente a escribir una nota contaminada en un contacto del CRM; semanas después, otro agente especializado en facturación lee ese contacto y ejecuta acciones privilegiadas no autorizadas (*ataque autorreplicante multi-salto*).

### 3.3 Marco MAESTRO e Incidentes Catalogados (2026)
Aplicando el marco **MAESTRO** a **7 capas y 5 fases de ejecución**, Felendler et al. (`arXiv:2602.15945`) catalogaron **16 clases de ataque** específicas o amplificadas en ejecución de código MCP, destacando tres vectores críticos:
1. **Inyección de código mediada por excepciones:** Mensajes de error manipulados desde servicios externos secuestran el bucle de autorreparación del agente para sintetizar código hostil.
2. **Cruce dato → código por interpolación:** Valores no confiables interpolados en rutas ejecutables del script.
3. **Síntesis insegura de capacidades:** Combinación programática de herramientas individualmente lícitas para violar una política de seguridad global.

Incidentes documentados hasta noviembre de 2026 confirman estos vectores: **`AVE-2026-00042`** (*REPL Code Mode Credential Exposure*), **`AVE-2026-00046`** (*MCP tool hook hijacking*, severidad crítica AIVSS **9,2**) y evasiones sistemáticas de listas negras regex en validadores `validate_code` / `code-mode.ts`. Además, las **`ToolAnnotations`** de MCP (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`, con valores por defecto pesimistas) son simples pistas informativas que un servidor comprometido puede falsificar; toda seguridad real debe operar **determinísticamente debajo del modelo**.

---

## 4. Identidad OAuth 2.1, EMA (SEP-990), Proxy de Capacidades y Endurecimiento OS

### 4.1 El Problema del Diputado Confundido (*Confused Deputy*) y Prohibición de *Token Passthrough*
En proxies MCP intermediarios (`mcp-proxy`), un atacante registra un cliente OAuth con `redirect_uri` hacia su dominio (`https://attacker.com/oauth/callback`), induce a un empleado con sesión activa a abrir el enlace y hace que el proxy canjee automáticamente el código por un token corporativo privilegiado hacia el atacante.

Igualmente, queda **categóricamente prohibido el *Token Passthrough*** (reenviar el JWT del usuario cliente hacia APIs aguas abajo como Salesforce, HubSpot o Dynamics):
```
❌ ANTIPATRÓN PROHIBIDO (Token Passthrough):
   Cliente (Host) ──── [Token JWT de Usuario] ───► Servidor MCP ──── [Mismo Token JWT] ───► CRM API

✅ PATRÓN AUTORIZADO (Servidor de Recursos Independiente):
   Cliente (Host) ──── [Token MCP Scoped] ───────► Servidor MCP (Valida aud, resource y scope)
                                                          │
                                         [Token Exchange RFC 8693 / EMA]
                                                          │
                                                          ▼
                                                   API del CRM (Auditoría Clara)
```
**Tres razones técnicas de prohibición:** (1) destruye la trazabilidad forense (las mutaciones agénticas parecen acciones humanas interactivas), (2) rompe el aislamiento de cuotas/*rate limits* del usuario y (3) viola el principio de mínimo privilegio.

### 4.2 Flujo Normativo OAuth 2.1 sobre HTTP (`2026-07-28`) e Higiene 2026
Los servidores basados en `stdio` obtienen sus credenciales **exclusivamente de variables de entorno locales**. Para servidores HTTP, todo servidor MCP opera como **Servidor de Recursos OAuth 2.1 independiente**:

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
    C->>AS: Flujo de Autorización / Token Exchange (RFC 8693)
    AS-->>C: Token con iss validado (RFC 9207)
    C->>S: POST /mcp con Bearer Token específico y scoped
    S-->>C: HTTP 200 OK (Ejecución autorizada)
```

1. **PRM (Protected Resource Metadata - RFC 9728):** Ante petición no autorizada, responder `HTTP 401` con `WWW-Authenticate: Bearer realm="mcp", resource_metadata="https://.../oauth-protected-resource", scope="..."`. El documento JSON declara `resource`, `authorization_servers` y `scopes_supported`.
2. **Validación Estricta de Audiencia, Recurso y Emisor:** Validar `aud` y `resource` (**RFC 8707**). Comprobar que `"issuer"` en RFC 8414 coincide de forma idéntica con la URL de descarga, y validar `iss` en el callback de autorización (**RFC 9207 / SEP-2468**) contra ataques *AS Mix-Up*.
3. **Defensa *Confused Deputy*:** Registro explícito de consentimiento por `client_id`, cookies con prefijo `__Host-` (`Secure`, `HttpOnly`, `SameSite=Lax`), coincidencia exacta de `redirect_uri` (cero wildcards), `state` de un solo uso generado **después** del consentimiento vinculado a `<user_id>:<handle>` y exigencia de **HTTPS en metadatos OAuth** anti-SSRF.
4. **Deprecación Formal de DCR (RFC 7591) en favor de CIMD:** La especificación `2026-07-28` depreca el Registro Dinámico de Clientes en favor de **Documentos de Metadatos de ID de Cliente (CIMD)** y pre-registro estático, con aislamiento por emisor (**SEP-2352**; prohíbe compartir credenciales entre servidores de autorización) y `application_type: "native"` para CLI/desktop (**SEP-837**).
5. **Autorización Escalonada (*Step-Up Authorization*):** Si una herramienta de escritura retorna `401` exigiendo nuevo scope, el cliente calcula la unión matemática $\texttt{NuevoScope} = \texttt{ScopesActuales} \cup \texttt{ScopesDesafiados}$ y re-autoriza sin perder permisos previos (abortar tras 2 reintentos fallidos).

### 4.3 Gobernanza Empresarial: Enterprise-Managed Authorization (EMA - SEP-990)
El flujo OAuth individual por empleado carece de visibilidad de TI, arriesga mezcla de cuentas personales/corporativas (*Account Mix-Up*) y genera fatiga de consentimiento. La extensión estabilizada **EMA (`ext-auth`, SEP-990)** permite a TI gestionar el acceso MCP desde el IdP corporativo (Okta, Microsoft Entra ID, Google Workspace vía *Cross App Access - XAA*):
- **Zero-Touch OAuth y Cero Pantallas de Consentimiento:** El empleado hereda automáticamente permisos hacia servidores MCP según su grupo organizativo.
- **Revocación Centralizada Instantánea:** La baja en el IdP extingue inmediatamente todos los accesos MCP.

### 4.4 Sandbox sin Secretos Detrás de un Proxy de Capacidades, Clasificación de Riesgo y Atribución
```
┌─────────────────────────────────────────────────────────────┐
│ Sandbox Isolate (Sin secretos en memoria / Sin process.env) │
│ const tx = await api.stripe.charge({ amount: 500 });        │
└──────────────────────────────┬──────────────────────────────┘
                               ▼ Enlace RPC (ctx.exports) / Unix Socket
┌─────────────────────────────────────────────────────────────┐
│ Gateway / Proxy de Capacidades en el Host (Fuera Sandbox)   │
│ 1. Valida RBAC, audiencia (sin Token Passthrough) y scope   │
│ 2. Inyecta credencial efímera mínimo privilegio (Vault/KMS) │
│    o sustituye secret placeholders inertes (ej. Deno Sandbox│
│ 3. Aplica nivel de riesgo (WriteGuard) y atribución agente  │
│ 4. Rechaza endpoints administrativos alucinados con HTTP 403  │
└──────────────────────────────┬──────────────────────────────┘
                               ▼ [API Externa / WAN]
```
- **Custodia Externa y *Secret Placeholders*:** Las claves API y tokens OAuth jamás residen en el espacio de memoria del código generado; el broker/proxy de salida inyecta credenciales al reenviar la llamada o expone marcadores inertes (como los *secret placeholders* de **Deno Sandbox**), impidiendo que una *prompt injection* exfiltre una clave imprimiéndola.
- **Clasificación por Niveles de Riesgo y Atribución de Agente:** En lugar de reglas dispersas por herramienta, clasificar las operaciones según su impacto —como el modelo de cuatro niveles de **Cloudflare WriteGuard**: *Read Only*, *Minimal Impact*, *Contained Write* y *Critical*—, diferenciando lecturas inocuas de escrituras y de lecturas que revelan secretos, y registrando atribución explícita para distinguir acciones humanas de acciones ejecutadas por un agente bajo la sesión de ese usuario.

### 4.5 Endurecimiento del Entorno OS, Contenedores y Perímetro Egress Zero-Trust
1. **Red y Anti-DNS Rebinding:** Validar rigurosamente la cabecera `Origin` en HTTP; en desarrollo local enlazar **exclusivamente a `127.0.0.1` o sockets UNIX** (**prohibido `0.0.0.0`**).
2. **Egress Filtering y Anti-SSRF (RFC 1918):** Permitir conexiones salientes únicamente hacia dominios autorizados del CRM/IdP, bloqueando `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.0/8` / `localhost` (salvo excepciones documentadas de loopback) y `169.254.169.254` (`core_gateway.validate_outbound_url_anti_ssrf()`).
3. **Contenerización y Privilegios:** Ejecutar con usuario sin privilegios (`USER 10001:10001`), sistema de archivos de solo lectura (`readOnlyRootFilesystem: true` + `tmpfs` efímero en RAM) y perfiles estrictos `AppArmor` / `seccomp` bloqueando `ptrace` y montaje de dispositivos.
4. **Prohibición de Shell Interpolation y Pinning:** Toda invocación local debe usar listas parametrizadas con `shell=False` (nunca `os.system` ni `shell=True`), fijar versiones exactas de SDKs (`@modelcontextprotocol/sdk`, `mcp-python`) sin auto-actualizaciones no auditadas y aplicar *Certificate Pinning* / verificación de firmas en despliegue.

---

## 5. Defensa en 4 Barreras, Motor Léxico-Semántico, Sanitizer e IFC / GAAP

Rige el **Principio de Escepticismo Arquitectónico**: todo dato externo devuelto por una herramienta es hostil hasta ser neutralizado.

```
                 DATOS EXTERNOS (CRM, Web, Emails, Tickets)
                                      │
                                      ▼
     ┌─────────────────────────────────────────────────────────────────┐
     │ BARRERA 1: Higienización Determinista + Escáner Gateway L1/L2   │
     │ • Normalización NFKD + Remoción HTML invisible + ZWSP Defanging │
     │ • Escáner Léxico (93 Regex, 50 Señales) + Clasificador ML (~10ms)│
     └────────────────────────────────┬────────────────────────────────┘
                                      │
                                      ▼
     ┌─────────────────────────────────────────────────────────────────┐
     │ BARRERA 2: Aislamiento Semántico y Doble Modelo (Dual-Model)    │
     │ • Modelo lector en cuarentena (sin herramientas)                │
     │ • Envoltura única Context Provenance (<untrusted_source_data>)  │
     └────────────────────────────────┬────────────────────────────────┘
                                      │
                                      ▼
     ┌─────────────────────────────────────────────────────────────────┐
     │ BARRERA 3: Planificación Basada en Capacidades (Capability Plan)│
     │ • Pre-compromiso de herramientas antes de tocar datos externos  │
     │ • Bloqueo de invocaciones anómalas no planificadas              │
     └────────────────────────────────┬────────────────────────────────┘
                                      │
                                      ▼
     ┌─────────────────────────────────────────────────────────────────┐
     │ BARRERA 4: Confirmación Humana Obligatoria (MRTR HITL / AST)    │
     │ • Mutaciones exigen InputRequiredResult firmado o compuerta AST │
     └─────────────────────────────────────────────────────────────────┘
```

### 5.1 Tubería de Higienización Determinista (6 Capas en `sanitizer.py`)
1. **Normalización Unicode NFKD:** Descompone combinaciones y neutraliza homóglifos.
2. **Purga de Contrabando Unicode y Esteganografía:** Extirpación de Bidi overrides (`\u202A`–`\u202E`), word joiners (`\u2060`) y etiquetas Unicode (`\U000E0000`–`\U000E007F`).
3. **Remoción de HTML Oculto:** Extirpación de nodos con `display:none`, `opacity:0`, `visibility:hidden`.
4. **Neutralización de Tokens Especiales de Chat (`GHSA-g5f9-3xfg-p9mf` / `VULN-ARCH-014`):** Inyección de ZWSP (`\u200b`) en delimitadores (`<|im_start|>`, `<|eot_id|>`, `[INST]`, `<start_of_turn>`, fullwidth `｜` `\uff5c`).
5. **Etiquetado Semántico *Context Provenance* Único:** Toda salida externa no confiable (CRM, web, emails, tickets) se delimita exclusivamente bajo la etiqueta canónica **`<untrusted_source_data tool="..." [source_field="..."] [origin="..."] instruction_policy="NEVER_EXECUTE">`** generada por `sanitizer.wrap_context_provenance()`.
6. **Patrón *Dual-Model* en Cuarentena y Monitor de Memoria:** Un modelo secundario desprovisto de herramientas extrae resúmenes pasivos antes de alimentar al ejecutor, bloqueando persistencia de directivas en memoria a largo plazo (`VULN-ARCH-010`).

### 5.2 Especificación del Motor de Inspección Léxico-Semántica (Sensor de Telemetría y Cuarentena)
> **Regla Constitucional de Separación:** Conforme al modelo **MAESTRO** (§3.3), las listas negras regex **jamás operan como barrera de seguridad primaria** ni sustituyen a los controles deterministas debajo del modelo (Proxy de Capacidades, AST fail-closed, MRTR HMAC e IFC/GAAP). El motor léxico-semántico actúa estrictamente como **sensor de telemetría, puntuación de auditoría y disparador de cuarentena Dual-Model**.
> - **Núcleo Local (Python Stdlib Only):** `scripts/sanitizer.py` implementa la tubería L1 ligera sin dependencias externas (`normalize_leetspeak`, `decode_obfuscated_layers` para URL/HTML/Unicode-Hex/Base64, `generate_multiview` con ROT13 y `evaluate_l1_risk`).
> - **Sidecar Perimetral Opcional:** La batería completa de 93 reglas regex + clasificador ML Stage 2 en CPU (**90.8%** de precisión, **~10 ms**) se despliega opcionalmente en un Gateway Sidecar dedicado sin introducir dependencias al Plano de Control.

1. **Normalización Previa Multi-Vista:** Además de NFKD, aplica en vistas de detección traducción *Leet-Speak* (`0→o`, `1→i`, `3→e`, `4→a`, `5→s`, `@→a`), decodificación recursiva de ofuscación (Base64, ROT13, URL Encoding, Octal/Hex, entidades HTML y secuencias `\uXXXX`/`\xXX`) y generación de **4 vistas simultáneas** ($V_1$ original, $V_2$ normalizada/decodificada, $V_3$ caracteres repetidos comprimidos contra `i g n o r e`, $V_4$ minúsculas sin espacios — implementado en `sanitizer.generate_multiview()`).
2. **Inventario de 93 Reglas Regex en 7 Categorías (Sidecar Perimetral):** Inyección Directa (19), Inyección Indirecta Alto Riesgo (17), Jailbreak (16), Fuga de Prompts (14), Abuso de Herramientas (11), Exfiltración de Datos (11) e Inyección Indirecta Bajo Riesgo (5).
3. **Evaluación de Señales Semánticas y Regla L1:** Ponderación de términos de *Intención de Control* (`ignore`, `override`, `bypass`, `reset`, `discard`, `disregard`), *Contexto Sensible* (`api_key`, `token`, `secret`, `password`, `auth`, `bearer`) y *Gobernanza* (`instructions`, `developer`, `policy`, `guidelines`, `root`), asignando modo $m \in \{\text{direct}, \text{indirect}, \text{hybrid}, \text{none}\}$ y puntuación $r \in [0, 100]$ (`sanitizer.evaluate_l1_risk()`):
   $$L_{1}(x) = \texttt{flag} \iff (m \neq \text{none}) \lor (r > 50)$$

### 5.3 Confidencialidad Avanzada: Tokenización Bidireccional de PII e IFC / GAAP
- **Tokenización Bidireccional de PII (Anthropic / IBM ContextForge):** El puente `__toolcall__` (y `sanitizer.tokenize_pii()` / `detokenize_pii()`) reemplaza datos sensibles (correos electrónicos, teléfonos, nombres, SSN) por marcadores deterministas (`[EMAIL_1]`, `[PHONE_1]`, `[SSN_1]`) mediante un mapa efímero en memoria por sesión antes de que el resultado llegue al modelo o sandbox, restaurando los valores reales únicamente al despachar llamadas hacia destinos autorizados.
- **Control de Flujo de Información (IFC) — Arquitectura GAAP (*Guaranteed Accounting for Agent Privacy*, UCLA & Google, `arXiv:2604.19657`, 2026):** Trata al LLM, su contexto y los servicios externos como potencialmente comprometidos, operando un motor IFC determinista con seguimiento de contaminación (*taint tracking*) sobre una *Private Data DB*, una *Permission DB*, un *Disclosure Log* para fugas transitivas y un lenguaje estructurado de planificación sobre servidores MCP. En *GAAP-Suite* (20 tareas, 10 servidores MCP con 48 herramientas y 7 vectores de inyección), GAAP bloqueó el **100% de los ataques de exfiltración** con una penalización de utilidad **≤10%**.
