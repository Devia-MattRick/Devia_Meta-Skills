# Dimensión 11: Respuesta a Incidentes (CSIRT), Cadena de Custodia WORM, KPIs y Matriz de Riesgos

> **Autoridad:** Módulo de referencia técnica especializada para la skill `mcp-agentic-execution-core` (v3.6.0).  
> **Propósito:** Definir el marco operacional de respuesta a incidentes de seguridad (**CSIRT**), preservación de cadena de custodia y evidencias forenses (hashes SHA-256, almacenamiento WORM e imágenes RAM/disco), métricas y umbrales de alerta operativa (**KPIs**) y la matriz comparativa de riesgos vs. mitigaciones por componente en ecosistemas MCP.

---

## 1. Ciclo de Respuesta ante Incidentes en Ecosistemas Agénticos (IRP / CSIRT)

Cuando un agente autónomo ejecuta una acción anómala o sufre un compromiso por inyección indirecta de prompts, exfiltración programática en Code Mode o abuso de credenciales, la organización debe activar el Equipo de Respuesta a Incidentes de Seguridad Informática (**CSIRT**):

```mermaid
timeline
    title Cronograma Típico de Respuesta a Incidentes (MCP / Code Mode)
    0d : Detección : Alerta de SIEM, anomalía de tokens, fallo L1/AST o reporte operativo
    1d : Contención : Revocar tokens OAuth 2.1, aislar Gateway/Sandbox, pausar webhooks
    2d : Análisis Forense : Recolectar los 4 artefactos, verificar Hash Chains CCR, extraer pcap
    4d : Erradicación : Parchear esquemas, revocar clientes comprometidos, sanear datos origen
    6d : Recuperación : Restaurar desde respaldos limpios, pruebas en sandbox, monitor reforzado 72h
    8d : Informe Post-Mortem : Documentar causa raíz (RCA), lecciones aprendidas y reporte legal
```

### 1.1 Fases Operacionales del Playbook
1. **Preparación:**
   - Definir roles claros: Comandante de Incidente, Especialista Forense, Administrador de Sistemas / CRM y Asesor Legal.
   - Disponer de herramientas forenses preinstaladas (`ccr_store.py verify-chain`, inspectores OTel) y contactos de soporte de los proveedores aguas abajo.
2. **Detección:**
   - Monitoreo de reglas en SIEM (Splunk, Elastic SIEM) correlacionando eventos de sistemas externos (p. ej. Salesforce *Event Monitoring*) con trazas OpenTelemetry del Gateway MCP (`traceparent` / `gen_ai.conversation.id`).
3. **Contención Inmediata:**
   - Revocar inmediatamente el token OAuth 2.1 del agente o del usuario asociado (o revocación centralizada en IdP bajo EMA SEP-990).
   - Desconectar temporalmente el servidor/gateway MCP de la red externa o activar modo de solo lectura.
   - **Congelar datos sensibles:** Suspender la ejecución de tareas de limpieza de logs, purga LRU de CCR o mantenimiento que puedan sobrescribir evidencias en disco o bases de datos.
4. **Análisis Forense y Erradicación:**
   - Reconstruir la cronología de eventos evaluando qué leyó el agente en turnos anteriores mediante los **4 artefactos correlacionados** de Code Mode y las referencias CCR (`forensic_chain.jsonl`).
   - Identificar el payload exacto de inyección en las notas, correos, tickets o respuestas de herramientas externas.
   - Eliminar el registro malicioso en el sistema origen y bloquear el dominio atacante en el perímetro de egress / firewall.
5. **Recuperación y Pruebas:**
   - Restaurar servicios tras verificar la integridad de las bases de datos y cadenas de hashes (`sha256sum` / `verify-chain`).
   - Reanudar el tráfico comercial bajo monitoreo intensivo durante un período de observación de **72 horas**.
6. **Lecciones Aprendidas (RCA):**
   - Publicar el informe post-mortem con remediaciones estructurales en los esquemas, compuertas AST/MRTR y filtros del MCP Gateway.

---

## 2. Preservación de Evidencia Forense y Cadena de Custodia

Para garantizar que los registros sean legalmente admisibles (EU AI Act, GDPR, SOC 2 Type II) y técnicamente concluyentes:

### 2.1 Cadena de Custodia
Cada elemento de evidencia recolectado (archivos de registro, bloques CCR, volcados de base de datos, capturas de paquetes `pcap`) debe registrarse en un formulario formal indicando:
- Identificador único del artefacto.
- Fecha, hora exacta en UTC y persona que realizó la extracción.
- Sistema o nodo de origen y método de extracción utilizado.
- Hash criptográfico SHA-256 de verificación calculado inmediatamente tras la extracción.

### 2.2 Integridad y Almacenamiento WORM
- **Cálculo de Hash SHA-256 Inmediato:**
  ```bash
  # Cálculo de integridad de archivos de log y cadena forense CCR
  sha256sum /var/log/mcp-server.log ~/.mcptoon/ccr/forensic_chain.jsonl > /var/log/mcp-evidence.sha256
  ```
- **Almacenamiento WORM (*Write Once, Read Many*):** Las evidencias deben transferirse inmediatamente a cubos de almacenamiento con bloqueo de objetos (*Object Lock*) o particiones de solo lectura que impidan la edición o eliminación de los archivos durante el período de retención legal (**mínimo 1 año**).
- **Imágenes Forenses:** En ataques severos que involucren compromiso del host del servidor MCP, tomar una instantánea (*snapshot*) de memoria RAM y una imagen de disco bit a bit (`dd` o FTK Imager) antes de reiniciar la máquina.

---

## 3. Métricas Clave (KPIs) y Umbrales de Alerta Operativa

Para mantener la observabilidad proactiva de la integración MCP–Sistemas Empresariales, se establecen umbrales de alerta en tiempo real:

| Categoría | Métrica / KPI | Umbral de Alerta Operativa | Acción Correctiva Automática |
| :--- | :--- | :--- | :--- |
| **Disponibilidad** | Tasa de éxito HTTP 200 en llamadas MCP | SLA < 99.9% o > 5% de respuestas 5xx en 5 minutos | Alerta P1 al equipo de guardia; apertura del Disyuntor (*Circuit Breaker*) si los fallos persisten. |
| **Latencia** | Tiempo de respuesta en operaciones | Lecturas GET > 200 ms; Mutaciones de escritura > 500 ms | Inspección de cuellos de botella en base de datos, sandbox o red aguas abajo. |
| **Autenticación** | Tasa de fallos en renovación OAuth | > 5% de fallos consecutivos en `refresh_token` | Alerta inmediata por posible desincronización de secretos o revocación de credenciales. |
| **Rate Limiting** | Volumen de llamadas por segundo | Tráfico sostenido > 100 rps o 80% de cuota diaria | Aplicar *throttling* adaptativo y colas de espera no bloqueantes. |
| **Seguridad de Webhooks** | Ratio de firmas HMAC inválidas | > 0.1% de firmas fallidas en una ventana de 1 hora | Bloqueo preventivo de IPs remitentes por sospecha de sondeo o suplantación. |
| **Consumo de Tokens** | Ratio de tokens de razonamiento vs. visibles | `reasoning.output_tokens` > 5x tokens de salida (o >15 turnos seguidos) | Alerta de posible bucle agéntico descontrolado (*Runaway Loop*) vía `gen_ai.conversation.id`. |
| **Integridad de Catálogo** | Digest SHA-256 del manifiesto (`compute_tool_digest`) | Cualquier cambio en el hash del catálogo no programado | Bloqueo de invocaciones ante sospecha de ataque *Rug Pull* en herramientas. |

---

## 4. Matriz Comparativa: Riesgos vs. Mitigaciones por Componente

La siguiente matriz consolida los riesgos operacionales y de ciberseguridad en cada capa de la arquitectura MCP y sus correspondientes salvaguardas normativas (`2026-07-28`):

| Componente | Riesgos Principales | Mitigaciones Técnicas Normativas (Estándar `2026-07-28` + Code Mode) |
| :--- | :--- | :--- |
| **MCP Client (Host / AI)** | • Uso indebido de permisos por parte del agente.<br>• Falta de validación en salidas devueltas.<br>• Desfase de versiones del protocolo o doble Code Mode. | • Controles de acceso basados en roles (RBAC) y Regla de Ubicación Única.<br>• Validación estricta de esquemas (`outputSchema`) antes de consumir.<br>• Actualización periódica de SDKs oficiales y rechazo `UnsupportedProtocolVersionError`. |
| **MCP Server / Gateway** | • Exposición excesiva de datos empresariales.<br>• Inyección en resultados JSON-RPC / *Tool Poisoning*.<br>• Sobrecarga de catálogo (>128 herramientas). | • Consolidación de herramientas atómicas y descubrimiento progresivo (BM25 / `.d.ts`).<br>• Higienización de respuestas, ZWSP defanging y delimitación de procedencia.<br>• Filtrado dinámico de herramientas por scopes OAuth y fijación SHA-256 (anti-*Rug Pull*). |
| **Sandbox / Data Plane** | • Ejecución arbitraria `eval`/`exec` en el host.<br>• Bucle infinito CPU o saturación de contexto (`stdout`).<br>• Exfiltración por canales laterales o syscalls OS. | • Aislamiento *sandbox-per-task* (Monty, QuickJS WASM, V8 o híbrido contenedor+MicroVM).<br>• Proxy de Capacidades sin secretos en `process.env` y `globalOutbound: null`.<br>• Límites duales + `wall_clock_timeout_secs` + techo duro de salida + compuerta AST. |
| **Transporte HTTP** | • Peticiones no cifradas o intercepción (MITM).<br>• Fuga de tokens en cabeceras o query params.<br>• Ataques de *Request Smuggling*. | • TLS 1.2+ obligatorio (ciphers AEAD) y mTLS X.509 opcional.<br>• Tokens Bearer scoped y prohibición de JWTs en URLs.<br>• Validación estricta de cabeceras L7 `Mcp-Method` y `Mcp-Name` (SEP-2243). |
| **Autenticación / OAuth 2.1** | • Robo o reutilización de tokens corporativos.<br>• Antipadrón *Token Passthrough*.<br>• *Confused Deputy* en proxies OAuth. | • Servidor de Recursos independiente con validación de `aud`, `resource` (RFC 8707) e `iss` (RFC 9207).<br>• Enterprise-Managed Authorization (EMA SEP-990) vía IdP corporativo.<br>• Migración de DCR a CIMD, cookies `__Host-` y *Step-Up Authorization*. |
| **Webhooks** | • Peticiones falsificadas (*Spoofing*).<br>• Ataques SSRF hacia metadatos o redes privadas.<br>• Reintentos infinitos que saturan recursos. | • Verificación estricta de firmas HMAC-SHA256 con ventana de deriva (`<=300s`).<br>• Validación de URLs `https://` y bloqueo de rangos RFC 1918 / `169.254.169.254`.<br>• Encolado durable (PGMQ/SQS) y límite de payload (1 MB). |
| **Interfaz Aguas Abajo (CRM / ERP)** | • Inyecciones SQL/SOQL u OData.<br>• Exposición excesiva de campos privados del cliente.<br>• Inyecciones indirectas en notas enriquecidas. | • Consultas 100% parametrizadas.<br>• ETL declarativo (`strip_fields`) e IFC / GAAP / tokenización PII.<br>• Normalización NFKD, eliminación de HTML invisible y Dual-Model en cuarentena. |
| **Persistencia / DB Interna** | • Condiciones de carrera en escrituras concurrentes.<br>• Duplicación de mutaciones en *replay* o caídas.<br>• Pérdida de integridad de transacciones. | • Bloqueo optimista con `ETags` (`If-Match`) o timestamps (`updated_at`).<br>• Cifrado *at-rest* AES-256, staging 2PC Anti-TOCTOU y *Abort-and-Replay* / Sagas `revert`.<br>• Claves de idempotencia (`Idempotency-Key` UUID v4). |
| **Infraestructura y OS** | • Ataques de DNS Rebinding en puertos locales.<br>• Escalada de privilegios a nivel de sistema operativo.<br>• Inyección de comandos en shell y procesos huérfanos. | • Bind exclusivo a `127.0.0.1` y validación estricta de `Origin`.<br>• Contenedores *read-only* sin root (`USER 10001:10001`) con `AppArmor`/`seccomp`.<br>• Prohibición de interpolación en shells (`shell=False`) y drenado/tree-kill `mcptoon`. |
| **Registro y Telemetría** | • Fuga de PII en observabilidad.<br>• Registros mutables vulnerables a borrado forense.<br>• Trampa del código desechable en Code Mode. | • Redacción de PII en OTel Collector (`CAPTURE_MESSAGE_CONTENT=false` por defecto).<br>• Hash Chains SHA-256 append-only + almacenamiento WORM.<br>• Contexto W3C (`traceparent`, SEP-414) y persistencia correlacionada de los 4 artefactos. |
