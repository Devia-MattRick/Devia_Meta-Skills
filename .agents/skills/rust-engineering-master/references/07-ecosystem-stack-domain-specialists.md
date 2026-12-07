# 07. Production Ecosystem Stack & Domain Specialists (Pest, RON, MCP)

> **Dominio SSOT:** Mapa oficial de frameworks y crates de producción (2026), patrones de PostgreSQL/SQLx, y especialistas de dominio migrados de `rust-agentic-skills-main` (Pest PEG Parsing, RON Configuration, MCP Stdio Hygiene).

---

## 1. Mapa de Frameworks y Crates de Producción (2026)

| Dominio | Elección Principal (SSOT) | Alternativas / Notas Técnicas |
| :--- | :--- | :--- |
| **Async Runtime** | **`tokio`** (`features = ["full"]` o selectivas) | `smol` para huella mínima `std`; `embassy-executor` en `no_std`; `compio`/`monoio` para `io_uring`. **PROHIBIDO `async-std`** (`RUSTSEC-2025-0052`). |
| **Web / HTTP / gRPC** | **`axum 0.8.9`** + `tower` + **`tonic`** (gRPC) | Axum 0.8: `axum::serve(listener, router)` (nunca `axum::Server::bind`), rutas `/{id}`, `OptionalFromRequestParts`, `#[debug_handler]`. Alt: `actix-web 4.20`. GraphQL: `async-graphql`. |
| **HTTP Client** | **`reqwest 0.13`** (TLS `rustls >= 0.23.48` + `aws-lc-rs` PQC) | Reutilizar una única instancia de `reqwest::Client`. Alt síncrona: `ureq 3.6.0` (PQC por defecto). |
| **SQL / Persistencia** | **`sqlx 0.9.1`** (`transact-rs/sqlx`, MSRV `1.94`, `SqlSafeStr`, features desacoplados `runtime-tokio` + `tls-rustls-aws-lc-rs-native-roots`) | Verificación en compilación (`cargo sqlx prepare` + `SQLX_OFFLINE=true`). Alts: **`Diesel 2.3`** + `diesel-async 0.9`, **`SeaORM 2.0`**, `rusqlite`. |
| **Serialización** | **`serde`** (`derive`) + `serde_json` | Zero-copy binario: **`rkyv`** + `bytecheck`. Config: `ron`, `toml`. |
| **Fecha / Hora** | **`Jiff 1.1+`** (`BurntSushi/jiff`, `jiff 1.0` nov 2026, TZDB `2026e`, `jiff-sqlx` con `sqlx 0.9`) | **PROHIBIDO `chrono` nuevo** (`RUSTSEC-2026-0543` *unmaintained*, 17 nov 2026). Usar `time 0.3` solo en `no_std` sin TZDB o bloqueo temporal en `sqlx 0.8`. |
| **IDs, Aleatorios y Dinero** | **`uuid`** (`v4`/`v7`), **`rand 0.10.4`** (`RngExt`, `rand::rng()`, corrige `RUSTSEC-2026-0097`), **`rust_decimal`** | Dinero: `rust_decimal::Decimal` o `i64` en centavos (nunca `f32`/`f64`). Allocator prod: `mimalloc` o `tikv-jemallocator 0.8` (nunca `jemallocator`). |
| **Data / Analytics** | **`Polars`** + Apache Arrow / **`DataFusion`** | Integración híbrida con Python vía `PyO3`. |
| **Embedded (`no_std`)** | **`Embassy`** + `embedded-hal` + `probe-rs` | Alts: `RTIC`, `Hubris`. |
| **Wasm / WASI** | **`Wasmtime 46`** + Component Model (WIT) + **WASI 0.3** | Async nativo en WASI 0.3. Tooling: `cargo-component`, `wit-bindgen`, `workers-rs`. |
| **CLI / TUI / Desktop / UI** | **`clap v4`**, **`Ratatui`**, **`Tauri v2`** | Web UI: `Leptos`, `Dioxus`. Native GUI: `Iced`, `egui`, `GPUI` (pre-1.0). Juegos: `Bevy` (pre-1.0). |

### 1.1 Patrones de Capa de Datos (PostgreSQL 16+ / SQLx) y Especialistas de Dominio (Layer 3)
- **Enums PostgreSQL y Optimistic Locking:** Derivar `sqlx::Type` con `#[sqlx(type_name = "...")]` y `#[sqlx(rename_all = "lowercase")]`; columna `version: i32` actualizada con `WHERE id = $1 AND version = $2 SET version = version + 1`.
- **Rendimiento DB y Transacciones:** Índices en toda columna `WHERE`/`JOIN` (incluyendo parciales), `EXPLAIN ANALYZE`, batch inserts, paginación obligatoria, cero queries N+1, **transacciones cortas y jamás llamadas de red dentro de una transacción**, reintento acotado en deadlocks/serialization failures y migraciones aditivas para despliegues zero-downtime.
- **Web & Middleware (`axum 0.8` / `tower`):** Orden estricto de capas (externa → interna): `Request-ID` → `CORS` (lista blanca estricta en prod) → `Compression` (gzip/br/zstd) → `Rate Limiting` (sliding window / Redis) → `Auth Guard` → `Handler`. Layout Hexagonal DDD: `src/bootstrap/app_builder.rs`, `src/domains/{domain}/{http,app,entity,value,policy,port,repo,cache,errors,tests}.rs`. OpenAPI con `utoipa`, validación con `validator`.
- **CLI (`clap v4`):** Errores a `stderr` (`eprintln!`), datos a `stdout` (`println!`), precedencia estricta `CLI > env > file > defaults`, códigos de salida no-cero. Crates: `figment`/`config`, `indicatif`, `dialoguer`, `ratatui`/`crossterm`.
- **Cloud-Native:** 12-Factor, pods stateless, `kube`/`kube-runtime`, `tonic`, `bollard`.
- **Embedded (`no_std`) e IoT:** `#![no_std]` + `#![no_main]`, sin heap (`heapless::Vec<T, N>`), PAC → HAL (`embedded-hal 1.0`) → `Embassy`/`RTIC`; ISRs con `cortex_m::interrupt::free` + `Mutex<RefCell<Option<T>>>`, `write_volatile` para MMIO, cero asignaciones en ISR, logging `defmt` + `probe-rs`. IoT: cola local store-and-forward offline-first, `rumqttc`, OTA firmada con rollback.
- **ML / AI:** `tract` (inferencia ONNX), `candle`/`burn` (entrenamiento+inferencia puro Rust), `tch-rs` (PyTorch), `ndarray` (vistas zero-copy), `fastembed`, `OnceLock<Model>` para singletons de modelos.
- **Sistemas de Bajo Nivel:**
  - **eBPF:** `aya`/`aya-bpf` (`#[xdp]`, `#[tracepoint]`, `#[kprobe]`, `PerCpuHashMap`, `bpf_tail_call`).
  - **DPDK:** Poll-mode drivers, `rte_mempool_create`, zero-copy `rx/tx_burst`, RSS multi-queue, core pinning (`pthread_setaffinity_np`), hugepages 2MB/1GB.
  - **GPU:** `rust-cuda`, memoria pineada `cudaMallocHost`, streams `cudaMemcpyAsync`, acceso coalescente alineado a 256B.
  - **RISC-V & WASM Threads:** crate `riscv` (`fence iorw, iorw`); WASM threads con `wasm-bindgen` + `SharedArrayBuffer` (cabeceras COOP/COEP) + `Atomic*`.

---

## 2. Especialista de Parsing PEG (`pest`)

Aplicar al definir gramáticas `.pest` o parsers estructurados:
1. **Reglas Sintácticas vs Léxicas:**
   - **Atómicas (`rule = @{ ... }`):** **No** consumen espacios en blanco internos implícitamente (ideal para identificadores, números, literales).
   - **Compuestas (`rule = { ... }`):** **Sí** consumen `WHITESPACE` implícitamente entre tokens si la regla especial está definida.
2. **Reglas Silenciosas Especiales (prefijo `_`):**
   ```pest
   WHITESPACE = _{ " " | "\t" | "\n" | "\r" }
   COMMENT    = _{ "//" ~ (!NEWLINE ~ ANY)* }
   ```
3. **Anclas Obligatorias (`SOI` / `EOI`):** Toda regla raíz de documento debe comenzar con `SOI` (Start of Input) y terminar con `EOI` (End of Input) para rechazar basura residual:
   ```pest
   file = { SOI ~ (stmt)* ~ EOI }
   ```
4. **Voracidad (*Greediness*) y Elección Ordenada (`|`):**
   - `*` y `+` son voraces (*eager*).
   - `|` es **first-match-wins** (no más largo): colocar siempre las alternativas más específicas primero (ej. `"<=" | "<"`, nunca `"<" | "<="`).

---

## 3. Especialista de Configuración (`RON` — Rusty Object Notation)

Aplicar para archivos `.ron`, configuración tipada y serialización legible para humanos:
- Derivar `serde::Serialize` y `serde::Deserialize` en structs de configuración; usar `#[serde(default)]` y `#[serde(deny_unknown_fields)]` en fronteras para evitar claves silenciosamente ignoradas.
- Preferir `ron::de::from_str` / `ron::ser::to_string_pretty(&cfg, PrettyConfig::default())` para archivos editables por humanos.
- Validar invariantes de negocio tras la deserialización mediante `TryFrom<RawConfig> for Config`.

---

## 4. Higiene Stdio para Servidores MCP en Rust

Al implementar servidores MCP o herramientas JSON-RPC sobre `stdin`/`stdout` en Rust:
1. **Aislamiento absoluto de `stdout`:** `stdout` es exclusivo para frames JSON-RPC 2.0. Configurar todo logger (`env_logger::Builder`, `tracing_subscriber::fmt().with_writer(std::io::stderr)`) explícitamente hacia `stderr`.
2. **Subprocesos aislados:** Al lanzar comandos hijos desde el servidor MCP, usar `Stdio::piped()` para `stdout`/`stderr` y `Stdio::null()` para `stdin` para impedir contaminación de flujo.
3. **Wrappers de arranque (`bootstrap`):** Si un script compila el binario antes de ejecutarlo, redirigir toda salida de `cargo build --release --quiet >&2` a `stderr` y reemplazar el proceso shell con `exec "$BINARY" "$@"` para preservar PID y manejo de señales.

---

## 5. Especialista de Game Engine / ECS (`Bevy 0.20`)

> Activar obligatoriamente cuando `Cargo.toml` dependa de `bevy` o `bevy_ecs`. Verificar siempre la versión real en `Cargo.lock` (Bevy rompe API cada release: 0.17 renombró events→messages, 0.20 cambió generics de observers).

### 5.1 Convenciones de Bevy a Respetar (Excepciones a Reglas Generales)
1. **Parámetros de sistemas por valor:** `Res<T>`, `ResMut<T>`, `Query<D, F>`, `Single<D, F>`, `Commands`, `Local<T>`, `MessageReader<M>` y `MessageWriter<M>` ya son préstamos gestionados por Bevy. **Nunca** cambiarlos a `&Res<T>` ni reportarlos como `needless_pass_by_value` (en helpers llamados desde sistemas sí aplicar borrowing normal: pasar `&Health`, no toda la `Query`).
2. **`use bevy::prelude::*;`:** Permitido explícitamente como patrón oficial de Bevy (mantener la prohibición de globs y preludes en tus propios módulos).
3. **Componentes y recursos de datos planos con campos públicos:** `Health(pub u32)`, `Velocity(pub Vec2)` son datos pasivos leídos/escritos por múltiples sistemas. Mantener campos privados solo cuando múltiples campos deban sostener una invariante conjunta.
4. **Queries complejas y múltiples parámetros:** Permitidos por diseño. Permitir `elided_lifetimes_in_paths`, `needless_pass_by_value`, `type_complexity` y `too_many_arguments` en `[lints]` del crate Bevy (ver `references/01` §2.3). Usar `type` alias para queries repetidas y `#[derive(SystemParam)]` solo cuando un grupo de parámetros se reutiliza con identidad propia.

### 5.2 Bugs ECS que Compilan Limpio (Checks Obligatorios de Correctitud)
1. **Queries conflictivas (pánico `B0001` / `B0002` en el primer frame):** Dos `Query<&mut Health, With<Player>>` y `Query<&mut Health, With<Enemy>>` en un mismo sistema compilan pero entran en pánico en runtime si una entidad pudiera tener ambos marcadores (igual para `Res<T>` + `ResMut<T>` → `B0002`). Hacerlas disjuntas con `Without<...>` o agruparlas en `ParamSet` si se solapan y se usan secuencialmente.
2. **`Commands` diferidos (`ApplyDeferred`):** `spawn`, `insert` y `despawn` se encolan hasta el siguiente punto de sincronización. Bevy inserta `ApplyDeferred` automáticamente entre sistemas ordenados explícitamente (`.chain()`, `.before()`, `.after()`). Sin orden explícito, otro sistema puede leer el mundo anterior.
3. **Orden explícito de sistemas dependientes:** Los sistemas en una tupla sin `.chain()` corren en orden indeterminado frame a frame. Ordenar con `.chain()`, `.after()` o `SystemSet` cuando un sistema lee lo que otro escribe en el mismo frame (recursos, mensajes, componentes o spawns).
4. **Prohibido `.unwrap()` en queries (`Query::single()` / `get(entity)`):** Usar `Single<D, F>` (omite el sistema salvo que exista exactamente 1 entidad) o `let Ok(..) = .. else { return };`. Si un sistema retorna `Result`, recordar que el handler por defecto de Bevy hace panic salvo configurar `app.insert_resource(FallbackErrorHandler(warn))`.
5. **Comandos sobre entidades potencialmente despawneadas:** Evitar doble despawn en el mismo frame (dos golpes simultáneos) o usar `try_insert` / `try_despawn`.
6. **Mensajes (`MessageReader`):** Cada reader lee cada mensaje una vez; si el reader corre antes que el writer en un frame, verá el mensaje en el siguiente frame.

### 5.3 Testing de Sistemas Bevy
- Ejecutar sistemas en un `App::new()` headless sin `DefaultPlugins`, inicializando recursos manualmente y avanzando `Time` de forma determinista (`app.world_mut().resource_mut::<Time>().advance_by(Duration::from_secs(2))`).
- **Smoke test obligatorio del plugin completo:** Añadir un test que monte el plugin entero y llame a `app.update()` **al menos dos veces** (las queries conflictivas `B0001` y recursos faltantes solo explotan al ejecutar el schedule completo).
