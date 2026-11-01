# Dimensión 01: Arquitectura Unificada — Separación Estricta de Planos de Control y Cómputo

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core` (v3.2.0).  
> **Propósito:** Formalizar la separación arquitectónica entre el **Plano de Control** (gobernado por la suite local en Python estándar con cero dependencias) y el **Plano de Datos/Ejecución** (confinado en sandboxes de memoria heap con cold-start <5ms y arquitectura en dos tiers), erradicando las fallas de contención y la confusión entre el límite del sistema operativo y la autorización de negocio.

---

## 1. El Principio de Separación de Planos y Sandboxing en Dos Niveles

La contradicción histórica entre la flexibilidad de la administración local y la contención estricta de la ejecución de código por IA se resuelve mediante la partición explícita en dos planos desacoplados con arquitectura de ejecución en dos tiers:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                      ARQUITECTURA UNIFICADA EN DOS PLANOS                              │
├────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                        │
│   PLANO DE CONTROL (Host OS - Python Stdlib - Zero Dependencies)                      │
│   ├── Sincronizador Cross-Agent (NTFS Junctions sin privilegios)                       │
│   ├── Enrutador Documental y Descubrimiento BM25 Offline (<4ms)                        │
│   ├── Agregador y Mediador MCP 2026-07-28 Stateless-First (Stdio / Streamable HTTP)    │
│   ├── Resiliencia de Procesos OS: Drenado Asíncrono Stderr (4KB Win/64KB Linux) y Tail│
│   ├── Terminación en Árbol en Windows (taskkill /T /F) Anti-Procesos Huérfanos         │
│   ├── Almacén de Auditoría CCR + Cadenas Forenses Inmutables (forensic_chain.jsonl)   │
│   ├── Compuerta HITL / MRTR Criptográfica con ahash y Single-Use (ast_guard.py)       │
│   └── Tubería de Higienización Determinista y Context Provenance (sanitizer.py)       │
│                                           │                                            │
│                                           ▼ Cruce Frontera: Proxies RPC Tipados        │
│                                                                                        │
│   PLANO DE DATOS / EJECUCIÓN (Tiered Sandboxing - RAM Heap 64-512 MB)                 │
│   ├── Tier 1 (Hardened Enterprise): QuickJS WebAssembly Isolate                        │
│   │   ├── Memoria Lineal ArrayBuffer (Cuota 64 MB Hard Bound)                          │
│   │   ├── Límite de Pila C (1 MB) y Cero Syscalls POSIX al Host                        │
│   │   └── Concurrencia sin deadlocks de Asyncify vía Module Pool                       │
│   ├── Tier 0 (Portable Fallback): CPython Safe AST Sandbox                             │
│   │   ├── In-Process seguro con safe_builtins y ast_guard.py                           │
│   │   └── Cero dependencias externas adicionales en el host                            │
│   ├── globalOutbound: null (Cero sockets de red directos sin mediación)                │
│   ├── fs: null / OS modules: blocked (Cero acceso directo a disco del host)            │
│   ├── Two-Phase Commit (2PC): Staging Context (.staging_*) + Rollback Hooks            │
│   └── Filtrado Determinista de Cargas Útiles Masivas en RAM (O(1) tokens)             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. La Falacia del Límite de Sandboxing frente al Límite de Autorización

Un error crítico en arquitecturas agénticas consiste en creer que un sandbox aislado (como V8 Isolate, Docker o WebAssembly) protege las operaciones de negocio:
1. **El Sandbox protege la infraestructura del host:** Impide leer `/etc/passwd`, acceder a `C:\Windows`, invocar `cmd.exe` o saturar sockets TCP directos.
2. **El Sandbox NO comprende la semántica de negocio:** Si el script del LLM invoca `api.database.drop_table("users")` o `api.billing.transfer({ amount: 100000 })`, el sandbox lo considera una llamada legítima a un método expuesto y la ejecuta exitosamente.
3. **Ley de Oro Unificada:**  
   > *La gobernanza de autorización (RBAC), el control de concurrencia y las compuertas de intervención humana (HITL) residen exclusivamente en el **Plano de Control en el Host**, interceptando la llamada ANTES de emitirla a los sistemas externos.*

---

## 3. Contrato de Comunicación y Cruce de Fronteras

El código que corre en el sandbox nunca posee descriptores IPC nativos ni credenciales maestras:
1. **Dynamic Proxies:** El entorno inyecta objetos Proxy (`api.<namespace>.<tool>`).
2. **Serialización Local:** Al invocar un método, el Proxy empaqueta los argumentos y los despacha al host mediante un canal de mensajería en memoria.
3. **Intercepción y Validación:**
   - `ast_guard.py` ha clasificado previamente si el método es destructivo (`requiresApproval: true`).
   - El Gateway Sidecar del host inyecta las credenciales reales recuperadas de almacenes seguros (Vault/KMS), sin que jamás hayan estado expuestas en `process.env` o variables globales del sandbox.
   - Si la respuesta externa supera 1.200 tokens, el host genera un hash SHA-256 de 12 caracteres y persiste una copia de auditoría en `ccr_store.py` (`~/.mcptoon/ccr/`), vinculándola a la cadena forense (`forensic_chain.jsonl`), y devuelve la carga al sandbox para su reducción procedimental.
4. **Staging Transaccional 2PC:** Si el script produce archivos locales, estos se escriben en un directorio efímero `.staging_<executionId>`. Solo si el script culmina con éxito (`success: true`), los artefactos se promueven atómicamente a su destino final. Ante cualquier fallo o excepción, el staging se purga inmediatamente sin dejar archivos huérfanos.

---

## 4. El Estándar Canónico MCP 2026-07-28 Stateless-First y Enrutamiento L7

El Plano de Control en `core_gateway.py` adopta la especificación canónica **MCP Core 2026-07-28**:
1. **Transporte Stateless en HTTP (SEP-2575 / SEP-2567):** Supresión del apretón de manos inicial `initialize` / `notifications/initialized` y de la cabecera con estado `Mcp-Session-Id`. Cada solicitud HTTP POST transporta sus metadatos de versión y capacidades en el objeto `_meta` (`io.modelcontextprotocol/protocolVersion`).
2. **Enrutamiento L7 y Prevención de Request Smuggling (SEP-2243):** Toda petición declara cabeceras `Mcp-Method` y `Mcp-Name` validadas contra el cuerpo JSON-RPC en el edge.
3. **Descubrimiento Activo (`server/discover`):** Sustitución del antiguo handshake por la primitiva de descubrimiento declarativo de capacidades del servidor.
