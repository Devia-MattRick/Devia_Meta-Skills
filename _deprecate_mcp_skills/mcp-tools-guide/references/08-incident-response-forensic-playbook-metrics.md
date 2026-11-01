# 08 — Plan de Respuesta ante Incidentes, Playbook Forense, Métricas y KPIs

> **Propósito:** Definir el marco operacional de respuesta a incidentes de seguridad (CSIRT), preservación de cadena de custodia y evidencias forenses (hashes SHA-256, almacenamiento WORM), métricas de rendimiento/seguridad y matriz comparativa de riesgos por componente en la integración MCP–CRM.

---

## 1. Ciclo de Respuesta ante Incidentes en Ecosistemas Agénticos (IRP)

Cuando un agente autónomo ejecuta una acción anómala o sufre un compromiso por inyección indirecta de prompts, la organización debe activar el Equipo de Respuesta a Incidentes de Seguridad Informática (**CSIRT**):

```mermaid
timeline
    title Cronograma Típico de Respuesta a Incidentes (CRM–MCP)
    0d : Detección : Alerta de SIEM, anomalía de tokens o reporte de usuario comercial
    1d : Contención : Revocar tokens OAuth 2.1, aislar servidor MCP, pausar webhooks
    2d : Análisis Forense : Recolectar logs inmutables, verificar hash chains, extraer pcap
    4d : Erradicación : Parchear esquemas, revocar clientes comprometidos, sanear CRM
    6d : Recuperación : Restaurar desde respaldos limpios, pruebas en sandbox, monitor reforzado
    8d : Informe Post-Mortem : Documentar causa raíz (RCA), lecciones aprendidas y reporte legal
```

### 1.1 Fases Operacionales del Playbook
1. **Preparación:**
   - Definir roles claros: Comandante de Incidente, Especialista Forense, Administrador del CRM y Asesor Legal.
   - Disponer de herramientas forenses preinstaladas y contactos de soporte del proveedor del CRM.
2. **Detección:**
   - Monitoreo de reglas en SIEM (Splunk, Elastic SIEM) correlacionando eventos del CRM (Salesforce *Event Monitoring*) con trazas OpenTelemetry del Gateway MCP.
3. **Contención Inmediata:**
   - Revocar inmediatamente el token OAuth 2.1 del agente o del usuario asociado.
   - Desconectar temporalmente el servidor MCP de la red externa o activar el modo de solo lectura.
   - **Congelar datos sensibles:** Suspender la ejecución de tareas de limpieza de logs o mantenimiento que puedan sobrescribir evidencias en disco o bases de datos.
4. **Análisis Forense y Erradicación:**
   - Reconstruir la cronología de eventos evaluando qué leyó el agente en turnos anteriores.
   - Identificar el payload exacto de inyección en las notas o correos del CRM.
   - Eliminar el registro malicioso en el CRM y bloquear el dominio atacante en el firewall.
5. **Recuperación y Pruebas:**
   - Restaurar servicios tras verificar la integridad de las bases de datos con hashes SHA-256.
   - Reanudar el tráfico comercial bajo monitoreo intensivo durante un período de observación de 72 horas.
6. **Lecciones Aprendidas (RCA):**
   - Publicar el informe post-mortem con remediaciones estructurales en los esquemas y filtros del MCP Gateway.

---

## 2. Preservación de Evidencia Forense y Cadena de Custodia

Para garantizar que los registros sean legalmente admisibles y técnicamente concluyentes:

### 2.1 Cadena de Custodia
Cada elemento de evidencia recolectado (archivos de registro, volcados de base de datos, capturas de paquetes) debe registrarse en un formulario formal indicando:
- Identificador único del artefacto.
- Fecha, hora exacta en UTC y persona que realizó la extracción.
- Sistema o nodo de origen y método de extracción utilizado.
- Hash criptográfico de verificación calculado inmediatamente tras la extracción.

### 2.2 Integridad y Almacenamiento WORM
- **Cálculo de Hash SHA-256 Inmediato:**
  ```bash
  # Cálculo de integridad de archivos de log
  sha256sum /var/log/mcp-server.log > /var/log/mcp-server.log.sha256
  ```
- **Almacenamiento WORM (*Write Once, Read Many*):** Las evidencias deben transferirse inmediatamente a cubos de almacenamiento con bloqueo de objetos (*Object Lock*) o particiones de solo lectura que impidan la edición o eliminación de los archivos durante el período de retención legal (mínimo 1 año).
- **Imágenes Forenses:** En ataques severos que involucren compromiso del host del servidor MCP, tomar una instantánea (*snapshot*) de memoria RAM y una imagen de disco bit a bit (`dd` o FTK Imager) antes de reiniciar la máquina.

---

## 3. Métricas Clave (KPIs) y Umbrales de Alerta Operativa

Para mantener la observabilidad proactiva de la integración MCP–CRM, se establecen umbrales de alerta en tiempo real:

| Categoría | Métrica / KPI | Umbral de Alerta Operativa | Acción Correctiva Automática |
|:---|:---|:---|:---|
| **Disponibilidad** | Tasa de éxito HTTP 200 en llamadas MCP–CRM | SLA < 99.9% o > 5% de respuestas 5xx en 5 minutos | Alerta P1 al equipo de guardia; apertura del Disyuntor si los fallos persisten. |
| **Latencia** | Tiempo de respuesta en operaciones CRM | Lecturas GET > 200ms; Mutaciones de escritura > 500ms | Inspección de cuellos de botella en la base de datos o en la red del CRM. |
| **Autenticación** | Tasa de fallos en renovación de tokens OAuth | > 5% de fallos consecutivos en `refresh_token` | Alerta inmediata por posible desincronización de secretos o revocación de credenciales. |
| **Rate Limiting** | Volumen de llamadas por segundo hacia el CRM | Tráfico sostenido > 100 rps o 80% de la cuota diaria del CRM | Aplicar *throttling* adaptativo y colas de espera no bloqueantes. |
| **Seguridad de Webhooks** | Ratio de firmas HMAC inválidas | > 0.1% de firmas fallidas en una ventana de 1 hora | Bloqueo preventivo de IPs remitentes por sospecha de sondeo o suplantación. |
| **Consumo de Tokens** | Ratio de tokens de razonamiento vs visibles | `reasoning.output_tokens` > 5x tokens de salida | Alerta de posible bucle agéntico descontrolado (*Runaway Loop*). |
| **Integridad de Catálogo** | Checksum del manifiesto de herramientas | Cualquier cambio en el hash del catálogo no programado | Bloqueo de invocaciones ante sospecha de ataque *Rug Pull* en herramientas. |

---

## 4. Matriz Comparativa: Riesgos vs Mitigaciones por Componente

La siguiente matriz consolida los riesgos operacionales y de ciberseguridad en cada capa de la integración y sus correspondientes salvaguardas normativas:

| Componente | Riesgos Principales | Mitigaciones Técnicas Normativas (Estándar 2026-07-28) |
|:---|:---|:---|
| **MCP Client (Host / AI)** | • Uso indebido de permisos por parte del agente.<br>• Falta de validación en salidas devueltas.<br>• Desfase de versiones del protocolo. | • Controles de acceso basados en roles (RBAC).<br>• Validación estricta de esquemas antes de renderizar.<br>• Actualización periódica de SDKs oficiales. |
| **MCP Server (Gateway)** | • Exposición excesiva de datos de CRM.<br>• Inyección en resultados JSON-RPC.<br>• Sobrecarga de catálogo (>128 herramientas). | • Consolidación de herramientas atómicas orientadas a negocio.<br>• Higienización de respuestas y delimitación de procedencia.<br>• Filtrado dinámico de herramientas por scopes OAuth. |
| **Transporte HTTP** | • Peticiones no cifradas o intercepción (MITM).<br>• Fuga de tokens en cabeceras o query params.<br>• Ataques de *Request Smuggling*. | • TLS 1.2+ obligatorio (ciphers AEAD) y mTLS opcional.<br>• Exigencia de tokens Bearer y prohibición de JWTs en URLs.<br>• Validación estricta de cabeceras `Mcp-Method` y `Mcp-Name`. |
| **Autenticación / OAuth 2.1** | • Robo o reutilización de tokens corporativos.<br>• Antipadrón *Token Passthrough*.<br>• Confused Deputy en proxies OAuth. | • Servidor de Recursos independiente con validación de `aud` y `iss` (RFC 9207).<br>• Enterprise-Managed Authorization (EMA) vía IdP corporativo.<br>• Migración de DCR a CIMD y Step-Up Authorization. |
| **Webhooks** | • Peticiones falsificadas (Spoofing).<br>• Ataques de falsificación del lado del servidor (SSRF).<br>• Reintentos infinitos que saturan recursos. | • Verificación estricta de firmas HMAC-SHA256 con marcas de tiempo.<br>• Validación de URLs salientes y bloqueo de rangos privados/metadatos.<br>• Encolado durable (PGMQ/SQS) y límites de payload. |
| **Interfaz CRM Aguas Abajo** | • Inyecciones SQL/SOQL u OData.<br>• Exposición excesiva de campos privados del cliente.<br>• Inyecciones indirectas en notas enriquecidas. | • Consultas 100% parametrizadas.<br>• Mapeo declarativo de campos con exclusión de datos confidenciales.<br>• Normalización NFKD y eliminación de HTML invisible. |
| **Persistencia / DB Interna** | • Condiciones de carrera en escrituras concurrentes.<br>• Fugas de datos en almacenamiento temporal.<br>• Pérdida de integridad de transacciones. | • Bloqueo optimista con `ETags` o timestamps.<br>• Cifrado at-rest mediante AES-256 y gestión de claves en Vault.<br>• Claves de idempotencia (`Idempotency-Key` UUID v4). |
| **Infraestructura y OS** | • Ataques de DNS Rebinding en puertos locales.<br>• Escalada de privilegios a nivel de sistema operativo.<br>• Inyección de comandos en shell. | • Bind exclusivo a `127.0.0.1` y validación de `Origin`.<br>• Contenedores read-only sin privilegios de root.<br>• Prohibición absoluta de interpolación en shells (`shell=False`). |
| **Registro y Telemetría** | • Fuga de datos personales (PII) en observabilidad.<br>• Registros mutables vulnerables a borrado forense.<br>• Falta de correlación entre MCP y CRM. | • Redacción de PII en OpenTelemetry Collector (captura opt-in).<br>• Registros inmutables mediante cadenas de hash (Hash Chains).<br>• Propagación de contexto W3C (`traceparent`) en `_meta`. |
