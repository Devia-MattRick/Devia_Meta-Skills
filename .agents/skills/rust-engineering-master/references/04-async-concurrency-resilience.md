# 04. Async, Concurrency, Resilience & Graceful Shutdown

> **Dominio SSOT:** Runtime asíncrono Tokio, jerarquía de primitivas de concurrencia, seguridad ante cancelación en `tokio::select!`, patrones de resiliencia (retries, circuit breaker, backpressure), health checks Kubernetes y apagado elegante (Graceful Shutdown).

---

## 1. Reglas del Runtime Asíncrono y Concurrencia

- **Runtime estándar:** **Tokio** (o `smol` para huella mínima). **Prohibido usar `async-std`** (descontinuado el 1 de marzo de 2025, `RUSTSEC-2025-0052`).
- **Nunca bloquear el runtime async:**
  - Jamás llamar a `std::thread::sleep` ni a `std::fs` bloqueante dentro de `async fn`; usar `tokio::time::sleep(...).await` y `tokio::fs`.
  - Delegar trabajo CPU-intensivo o I/O bloqueante a `tokio::task::spawn_blocking(move || ...).await` (manejar tanto `JoinError` por pánico como el `Result` interno) o a **Rayon** para paralelismo de datos (solo si el costo por elemento compensa el scheduling, ej. `len >= 1000`).
  - En bucles async largos sin I/O, insertar puntos de cesión (`tokio::task::yield_now().await` cada ~10–100 µs, regla `M-YIELD-POINTS`).
- **Librerías agnósticas de runtime:** Aceptar `futures::io::AsyncRead`/`AsyncWrite`, poner la integración con Tokio detrás de feature flags y **nunca** invocar `Runtime::block_on`, `#[tokio::main]` ni spawnear hilos propios dentro de una librería.
- **Tamaño de futuros y Lifetimes `'static` en Async:**
  - Acortar variables vivas a través de `.await` y verificar rutas calientes con `assert!(std::mem::size_of_val(&fut) <= 64);`.
  - Patrones para resolver lifetimes en `tokio::spawn` / `Stream`: (1) **Worker + Channel** (el worker posee el buffer y envía `bytes::Bytes` zero-copy vía `mpsc`, o `tokio_stream::wrappers::ReceiverStream` en Tonic gRPC), (2) **Arena + Index** (`Arc<RwLock<Vec<Arc<Vec<u8>>>>>`), (3) **`pin-project`** + `PhantomPinned` + `std::pin::pin!` para estructuras autorreferenciales.
- **Concurrencia estructurada:** Usar `tokio::join!`, `try_join!` (fail-fast), `tokio::task::JoinSet` para conjuntos dinámicos de tareas, o `futures::future::join_all` / `buffer_unordered(N)` — nunca `.await` secuencial dentro de bucles para operaciones independientes. Usar `biased =>` en `tokio::select!` cuando se requiera prioridad determinista de ramas.
- **Concurrencia por Hilos (`std::thread`):** Usar `std::thread::scope` para prestar datos del stack sin `'static`/`Arc`; preferir `thread_local!` (`LocalKey::update`) + `Cell`/`RefCell` sobre `static mut`; definir política explícita ante mutex envenenado (propagar, `into_inner()` justificado o pánico deliberado; nunca `.unwrap()` reflexivo). Regla de 2 frases para `Atomic*`: si justificar el `Ordering` (`Relaxed`/`Acquire`/`Release`/`SeqCst`) toma más de 2 frases, usar `Mutex`.
- **Reutilizar clientes y pools:** `reqwest::Client` y `sqlx::PgPool` ya son thread-safe (`Arc` interno); nunca instanciarlos por request ni envolverlos en `Arc<Mutex<_>>`.

### 1.1 Jerarquía de Primitivas de Concurrencia (No usar `Arc<Mutex<T>>` por defecto)
1. **Lock-free Atomics (`AtomicU64`, `AtomicI32`, etc.):** Para contadores, métricas y flags simples (con disciplina explícita de `Ordering`).
2. **Canales (Message Passing):** `tokio::sync::mpsc`, `oneshot`, `broadcast`, `watch` — patrón actor/coordinación preferido sobre estado compartido mutable.
3. **`Arc<RwLock<T>>`:** Estado compartido con predominio claro de lecturas (cachés, configuración).
4. **Mapas concurrentes:** Evitar sostener dos guards de `DashMap` sobre el mismo shard o a través de `.await`; para cargas async o intensivas en lectura, preferir **`Papaya`** (lock-free).
5. **`std::sync::Mutex<T>` / `parking_lot::Mutex<T>`:** Secciones críticas síncronas muy breves (soltar el guard en `{}` antes de cualquier `.await`).
6. **`tokio::sync::Mutex<T>`:** Último recurso exclusivo para recursos I/O que deban mantenerse bloqueados a través de `.await` (lento y **no cancel-safe**).

---

## 2. Seguridad ante Cancelación (`tokio::select!`)

Al cancelarse una rama de `tokio::select!`, el futuro se destruye (`Drop`) en el último `.await` pendiente:

| Categoría | Operaciones | Comportamiento |
| :--- | :--- | :--- |
| **Cancel-Safe** | `mpsc::Receiver::recv`, `broadcast::Receiver::recv`, `time::Interval::tick` | Pueden cancelarse y re-invocarse sin perder datos ni corromper estado. |
| **NO Cancel-Safe** | `AsyncReadExt::read_exact`, `read_to_end`, `write_all`, `mpsc::Sender::send`, `tokio::sync::Mutex::lock`, `RwLock`, `Semaphore::acquire`, `Notify::notified` | Pueden perder bytes parciales, perder turno en colas justas o dejar invariantes corruptas. |

**Mitigaciones obligatorias:**
1. **Envío en 2 fases:** `let permit = tx.reserve().await?; permit.send(msg);` (la reserva es cancel-safe; `send` es síncrono).
2. **Fijar fuera del bucle:** Declarar `tokio::pin!(fut);` o `Box::pin(...)` fuera del `loop { tokio::select! { ... } }` para no recrear el futuro en cada iteración.
3. **Aislamiento en tarea:** Ejecutar la operación crítica dentro de `tokio::spawn` y esperar su `JoinHandle` o canal `oneshot`.

---

## 3. Patrones de Resiliencia y Backpressure

- **Backpressure obligatorio:** Nunca lanzar `tokio::spawn` sin límite por request entrante (causa OOM bajo picos). Acotar concurrencia con `tokio::sync::Semaphore`, `tower::limit::ConcurrencyLimitLayer` y `tower::load_shed::LoadShedLayer`.
- **Retries con Exponential Backoff:** Reintentar solo errores transitorios (5xx, timeouts, fallos de transporte) con `Duration::from_millis(100 * 2_u64.pow(attempt))` + jitter hasta `max_retries` (usar `futures::future::BoxFuture` en wrappers genéricos).
- **Circuit Breaker:** Obligatorio frente a dependencias externas críticas para cortar fallos en cascada.
- **Tareas periódicas de fondo:** `tokio::time::interval(dur)` + `interval.tick().await` con manejo explícito de errores y logging estructurado (nunca silenciar fallos).
- **Modelo de Actores y Árboles de Supervisión:** Para estado encapsulado con buzón acotado (`mpsc` + `oneshot` con timeout), aplicar estrategias de supervisión (`OneForOne`, `AllForOne`, `RestForOne`), políticas de reinicio (`Permanent`, `Temporary`, `Transient` con tasa máxima por ventana) y hooks de ciclo de vida (`pre_start`, `post_start`, `pre_restart`, `post_stop`).
- **Patrones Distribuidos y Caché Resiliente:**
  - **Redis / Cache-Aside (`get_or_load`):** Degradación elegante (un fallo de caché jamás bloquea la lógica de negocio), claves estructuradas (`{ns}:{entity}:{id}`), invalidación con `SCAN` + `DEL` (nunca `KEYS` bloqueante), jitter de TTL (10–20%) contra avalanchas y lock distribuido `SET NX` con TTL contra *cache stampede*.
  - **Consenso e IDs:** Raft (Follower/Candidate/Leader con timeout de elección aleatorizado), 2PC, IDs Snowflake de 64 bits (41b ts | 5b dc | 5b worker | 12b seq) y Event Sourcing (`Aggregate` + snapshots).

---

## 4. Health Checks (Kubernetes) y Graceful Shutdown

### 4.1 Endpoints de Salud
- **`GET /health/liveness`:** Retorna `200 OK` si el proceso está vivo (sin dependencias externas).
- **`GET /health/readiness`:** Verifica conectividad real a DB (`SELECT 1`) y caché (Redis). Retorna `200 OK` o `503 SERVICE_UNAVAILABLE` con JSON `HealthStatus` (`status`, `version`, `checks` con `response_time_ms`).

### 4.2 Protocolo de Graceful Shutdown
1. **Coordinación moderna:** Usar **`tokio_util::sync::CancellationToken`** + **`tokio_util::task::TaskTracker`** (preferido sobre `watch::channel(false)` manual).
2. **Captura de señales:** Escuchar `SIGINT` (`tokio::signal::ctrl_c()`) y `SIGTERM` (`tokio::signal::unix::signal(SignalKind::terminate())` en Unix; `std::future::pending()` en Windows) mediante `tokio::select!`.
3. **Drenaje HTTP:** Servir con `axum::serve(listener, app).with_graceful_shutdown(shutdown_signal)`.
4. **Drenaje de tareas y recursos (orden estricto):**
   - Activar `token.cancel()` y `tracker.close()`.
   - Esperar `tracker.wait()` con timeout duro (ej. 30s) vía `tokio::select!`.
   - Cerrar pools explícitamente (`db_pool.close().await`).
   - Vaciar exportadores OTLP en orden: **traces → metrics → logs (último)**.
