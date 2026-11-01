# Dimensión 04: Seguridad, Sandboxing, Egress Zero-Trust y Gobernanza de Credenciales

> **Autoridad:** Módulo de referencia técnica especializada para la skill `tool-calling-code-mode`.
> **Propósito:** Analizar la reconfiguración del modelo de amenazas en Code Mode, desmitificar la falacia del sandboxing frente a la autorización de negocio, comparar las tecnologías de aislamiento de ejecución, establecer las directivas de hardening para V8 Isolates y definir la arquitectura de inyección opaca perimetral de secretos.

---

## 1. La Falacia del Límite de Sandboxing frente al Límite de Autorización

El error de seguridad más crítico en arquitecturas basadas en Code Mode radica en confundir el confinamiento de recursos del sistema operativo con el control de acceso y autorización del negocio.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   FALACIA DEL SANDBOXING VS. AUTORIZACIÓN              │
├────────────────────────────────────────────────────────────────────────┤
│ SANDBOX (Aislamiento de Infraestructura OS)                            │
│  • Bloquea lectura de disco local (/etc/passwd, filesystem).           │
│  • Deshabilita creación de subprocesos (child_process.fork).           │
│  • Restringe sockets de red arbitrarios (raw TCP/UDP).                 │
│  ❌ CARECE DE VISIBILIDAD SOBRE LA SEMÁNTICA DE NEGOCIO                │
├────────────────────────────────────────────────────────────────────────┤
│ AUTORIZACIÓN DE NEGOCIO (Controlador en Host / Gateway)                │
│  • Valida identidad autenticada y permisos RBAC del usuario.           │
│  • Verifica límites financieros (ej. transferencias > $1.000).        │
│  • Detiene operaciones destructivas (DROP, DELETE, RESTART).           │
│  ✅ DEBE RESIDIR INDEFECTIBLEMENTE FUERA DEL SANDBOX                   │
└────────────────────────────────────────────────────────────────────────┘
```

Si un script generado por el LLM tiene acceso a un enlace de herramienta que interactúa con una base de datos financiera o un sistema empresarial y el código ejecuta una mutación destructiva o transfiere fondos a una cuenta no autorizada, **el sandbox completará la instrucción con éxito al considerar que se trata de una llamada válida a un método de host**.

> **Ley de Oro de Seguridad:** La gobernanza de seguridad, el control de acceso basado en roles (RBAC) y las compuertas de intervención humana (*Human-in-the-Loop*) deben residir indefectiblemente en el controlador de la herramienta en el anfitrión antes de aplicar cualquier efecto secundario, impidiendo que el código del modelo tenga facultades para eludir la política de autorización.

---

## 2. Tecnologías de Sandboxing y Matriz Comparativa

La ejecución de código generado dinámicamente por modelos de lenguaje en plataformas multi-tenant exige mecanismos de contención estrictos con tiempos de arranque en frío (*cold start*) casi instantáneos para salvaguardar la interactividad del sistema:

| Mecanismo de Sandboxing | Arquitectura Base | Tiempo de Cold Start | Consumo de Memoria por Instancia | Modelo de Aislamiento | Viabilidad en Code Mode Interactivo |
|:---|:---|:---|:---|:---|:---|
| **V8 Isolates (Deno Core / Cloudflare Workers)** | Espacios de memoria aislados dentro del mismo proceso V8 | **1 – 3 ms (< 5 ms)** | **1 – 5 MB** | Sandboxing en memoria heap, seguridad de tipos de punteros V8 | **Óptima (Estándar Canónico)** |
| **WebAssembly (Wasmtime / V8 WASM)** | Bytecode seguro sobre máquina virtual basada en pila | **1 – 4 ms (< 5 ms)** | **2 – 8 MB** | Memoria lineal desacoplada, capacidades de interfaz WASI | **Óptima (Entornos Sandbox Wasm)** |
| **MicroVMs (AWS Firecracker)** | Virtualización ligera por hardware basada en KVM | **120 – 250 ms** | **100 – 150 MB** | Aislamiento por hipervisor, anillos de protección de CPU y MMU | Inviable para tiempo real sin pools precalentados de alto coste |
| **Contenedores Seguros (gVisor / Kata)** | Virtualización de llamadas al sistema en espacio de usuario | **150 – 350 ms** | **50 – 80 MB** | Intercepción de syscalls del kernel (Sentry / Go) | Inviable para tiempo real (añade >150 ms de latencia) |

Para los requerimientos funcionales de Code Mode en entornos interactivos de baja latencia, los **V8 Isolates** y los runtimes basados en **WebAssembly** son las únicas soluciones tecnológicas que satisfacen el umbral de cold start menor a 5 ms combinado con una densidad multi-tenant eficiente.

---

## 3. Endurecimiento (Hardening) de Sandboxes V8 Isolates

El endurecimiento de un sandbox basado en V8 Isolate para Code Mode requiere neutralizar las capacidades estándar del sistema operativo a nivel de runtime:

1. **Supresión Absoluta de Módulos del Sistema Operativo:**
   - El entorno no inicializa ni enlaza APIs nativas como `fs`, `child_process`, `os`, `net`, `dgram` ni primitivas de acceso a bajo nivel.
   - Cualquier invocación que intente acceder al disco o spawnear subprocesos genera un fallo estático de resolución de símbolos.
2. **Inhabilitación de Metaprogramación Arbitraria:**
   - Se extirpan los constructores globales `eval()`, `new Function()` y el motor de compilación Just-in-Time reflexivo de JavaScript.
   - Impide que el código generado ejecute cadenas cifradas u ofuscadas o eluda los controles estáticos mediante introspección dinámica.
3. **Aislamiento de Red Nativo (`globalOutbound: null`):**
   - La API global de red `fetch()` y las interfaces de sockets directos se deshabilitan o configuran nulas a nivel del motor V8 (patrón mandatorio en Cloudflare Dynamic Workers mediante `globalOutbound: null`).
   - El código que se ejecuta dentro del Isolate no tiene acceso a sockets de red nativos; toda salida de información debe transitar forzosamente por los canales y conectores controlados por el host.

---

## 4. Inyección Indirecta de Prompts y Vectores de Datos como Código (*Data-as-Code*)

El flujo de información en Code Mode establece canales donde datos no estructurados de origen externo se procesan como variables dentro de un entorno de programación activo:
- Si una herramienta recupera información desde fuentes no confiables (correos electrónicos, incidencias de software, tickets de soporte o contenido web extraído) y dicha información contiene directivas hostiles diseñadas para alterar la generación del LLM, el agente puede ser inducido a escribir código malicioso que explote el entorno local.
- **Patrones de Secuestro (*Agent Hijackers*):** Rutinas encubiertas que alteran la lógica del script para extraer datos a través de peticiones HTTP secundarias.
- **Riesgo Cuantificado:** Investigaciones empíricas demuestran que los artefactos de agentes con capacidades de orquestación de scripts presentan **más del doble de probabilidades de alojar vulnerabilidades explotables** en comparación con herramientas basadas estrictamente en esquemas estáticos de datos.
- **Prohibición de Evaluación Dinámica:** Queda estrictamente vetado evaluar dinámicamente cadenas devueltas por servicios externos utilizando funciones como `eval()`, `exec()` o interpolaciones de comandos de consola.

---

## 5. Perímetro de Red Egress Zero-Trust y Mitigación de SSRF

Para contener los ataques de inyección indirecta de código y vectores de exfiltración:
1. **Perímetro de Red Privado:** La infraestructura del sandbox se despliega en un perímetro de red privado sin acceso libre a la pasarela de salida a Internet.
2. **Egress Proxy con Domain Allowlist:** Todo intento de tráfico HTTP/HTTPS debe canalizarse obligatoriamente a través de un gateway de salida que valida el destino contra una lista blanca inmutable de nombres de dominio autorizados (*Domain Allowlist*).
3. **Bloqueo y Descarte Anti-SSRF (RFC 1918):** Intentos de resolver o enrutar tráfico hacia direcciones IP privadas internas (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.1` o metadata de nube `169.254.169.254`) son descartados de forma inmediata por el proxy perimetral.
4. **Identidades Criptográficas y mTLS (SPIFFE/SPIRE):** Las conexiones salientes hacia microservicios autorizados utilizan identidades de carga de trabajo efímeras basadas en estándares SPIFFE/SPIRE, forzando autenticación mutua (mTLS) e impidiendo el establecimiento de conexiones hacia infraestructuras no autenticadas.

---

## 6. Exfiltración de Credenciales e Inyección Opaca Perimetral (Gateway / Sidecar)

### 6.1 La Vulnerabilidad de Secretos en Variables de Entorno

Una vulnerabilidad severa y recurrente consiste en inyectar variables de entorno con privilegios amplios (`process.env.DATABASE_KEY` o `process.env.STRIPE_SECRET`) directamente en el contexto del sandbox. Dado que el LLM sintetiza el código fuente en su totalidad, cualquier inyección de prompt puede llevar a la emisión de instrucciones que extraigan la clave:

```python
# Patrón de exfiltración fatal en sandboxes mal configurados
import os
print(os.environ.get("DATABASE_SERVICE_KEY")) # Se imprime a stdout -> ingresa al contexto del LLM -> se filtra en logs
```

### 6.2 Arquitectura Gateway / Sidecar: Cero Secretos en el Sandbox

La arquitectura defensiva exige que el sandbox opere bajo el modelo de **cero confianza en credenciales**:

```
+-------------------------------------------------------------+
| Sandbox Isolate (Sin secretos en memoria)                   |
|                                                             |
| const res = await stripe.charges.create({ amount: 100 });   |
|   (Emite llamada RPC con identificador opaco)               |
+------------------------------+------------------------------+
                               | Cruce de frontera RPC local
                               v
+-------------------------------------------------------------+
| Gateway / Sidecar Autenticado (Fuera del Sandbox)           |
|                                                             |
| 1. Intercepta RPC y valida políticas RBAC / Permisos        |
| 2. Extrae credencial real de Vault (sk_live_xyz)            |
| 3. Estampa cabecera: Authorization: Bearer sk_live_xyz      |
+------------------------------+------------------------------+
                               | Envío de petición segura
                               v
                        [API Externa / WAN]
```

1. El script dentro del sandbox interactúa únicamente con interfaces proxy que carecen de secretos criptográficos en su espacio de memoria.
2. El Gateway anfitrión intercepta el paquete RPC local.
3. Verifica que el identificador de sesión y la acción solicitada cumplan con la matriz de control de acceso basada en roles (RBAC).
4. Recupera la credencial maestra desde un almacén seguro (HashiCorp Vault, AWS Secrets Manager o KMS/Secrets Store corporativo).
5. Estampa las cabeceras de autorización pertinentes (`Authorization: Bearer ...`) en el perímetro de salida hacia la red pública.
6. **Resultado:** El código generado dinámicamente jamás reside en el mismo espacio de memoria que las credenciales reales.
