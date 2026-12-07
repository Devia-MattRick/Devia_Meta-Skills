# 06. Testing, Verification Pyramid, Performance, Observability & CI/CD

> **Dominio SSOT:** Disciplina TDD, Pirámide de Verificación de 5 niveles, optimización de rendimiento y tamaño binario, benchmarking/profiling determinista, observabilidad `tracing` + OTLP y Blueprint CI/CD en 3 cadencias.

---

## 1. Disciplina TDD y Calidad de Tests

- **Ciclo TDD obligatorio (Red-Green-Refactor):** Escribir test que falla → implementación mínima → refactor → `cargo fmt --all && cargo clippy -- -D warnings && cargo nextest run`.
- **Prohibidos los tests tautológicos (`M-TAUTOLOGICAL-TESTS`):** Nunca escribir tests que no puedan fallar; usar aserciones específicas (`assert_eq!`, `matches!(res, Err(MyErr::...))`), probar casos borde (vacío, `None`, límites, cero, negativos) y rutas de error.
- **Convenciones y Disciplina (DAMP > DRY):**
  - Compartir fixtures/setup, pero mantener la acción y aserción de cada test explícitas e inline. Observar siempre el test fallar (rojo) antes de aceptarlo.
  - Tests unitarios en `#[cfg(test)] mod tests` (lógica pura sin I/O); tests de integración en `tests/` (preferir sobre unitarios cuando ambos sirven; usar **`testcontainers`** para DB/Redis).
  - Tests parametrizados con **`rstest`** o tablas con contexto de fallo (`"input: {input:?}"`), **`pretty_assertions`**, **`trybuild`** (compile-fail de macros), `#[tokio::test(flavor = "multi_thread", worker_threads = 2)]` para rutas async, `#[should_panic(expected = "...")]`. Asertar variantes de error, nunca strings de `Display`.
  - **Test doubles sin sobre-abstracción:** Para relojes/syscalls/entropía en librerías, usar un `enum Core { System, #[cfg(feature = "test-util")] Fake(FakeClock) }` privado detrás de la feature `test-util` en lugar de introducir traits artificiales solo para mocks.
  - **Testing Diferencial (migraciones/ports):** 3 formas — corpus grabado (baseline permanente CI), ejecución lado-a-lado (reportar toolchain faltante vía `--nocapture`, nunca omitir silenciosamente) y `proptest` diferencial; documentar toda normalización (orden de mapas, tolerancia float, `\n`).
  - **Cobertura en 3 Niveles (`cargo-llvm-cov` + `cargo-mutants`):** Rechazar cuotas globales rígidas (`>95%`) que incentivan tests tautológicos. Aplicar: (1) `cargo-llvm-cov` multiplataforma como señal diagnóstica + **cobertura delta (`Δ Cov`)** visible en cada PR (alerta revisable `<80%` en líneas nuevas), (2) **`cargo-mutants` (v27.1+) incremental** sobre módulos de lógica crítica integrado con `cargo-nextest`, y (3) control estricto `M-TAUTOLOGICAL-TESTS`. Recordar que `cargo nextest` **no** ejecuta doctests (`cargo test --doc` obligatorio por separado).

---

## 2. Pirámide de Verificación de 5 Niveles

1. **Nivel 1 — Unit, Integration, Snapshot & Feature Matrix:**
   - **`cargo-nextest`** (aislamiento proceso-por-test y ejecución paralela rápida).
   - **`insta`** (snapshot testing), **`cargo-hack`** (matriz combinatoria de features), verificación `no_std` (`thumbv6m-none-eabi`).
2. **Nivel 2 — Property-Based & Mutation Testing:**
   - **`proptest`** (generación aleatoria con *shrinking* de contraejemplos para invariantes).
   - **`cargo-mutants --test-tool=nextest`** (valida que los tests realmente detectan mutaciones del código).
3. **Nivel 3 — Continuous Fuzzing:**
   - **`cargo-fuzz`** (`libFuzzer`) obligatorio en todo parser, decodificador o protocolo expuesto a input no confiable.
4. **Nivel 4 — Dynamic UB & Concurrency Testing:**
   - **`Miri`**: `MIRIFLAGS="-Zmiri-tree-borrows -Zmiri-strict-provenance -Zmiri-symbolic-alignment-check" cargo +nightly miri test`.
   - **`cargo-careful`** y sanitizers (`ASan`, `MSan`, `TSan`).
   - **`Loom`** (exploración exhaustiva de estados concurrentes pequeños) y **`Shuttle`** (scheduling aleatorizado para sistemas concurrentes grandes).
5. **Nivel 5 — Formal Verification:**
   - **`Kani`** (bounded model checker de AWS sobre MIR/CBMC; secuencial dentro de cotas del harness, sin hilos/async ni recursión mutua con contratos).
   - **`Creusot`** (verificación deductiva no acotada vía Pearlite/Why3/SMT) y **`Verus`** (deductiva para sistemas concurrentes y mutabilidad interior).

---

## 3. Rendimiento en Runtime, Memoria y Tamaño Binario

- **Principio y Jerarquía de 5 Niveles:** Medir primero (`--release`); optimizar en orden de retorno: (1) Algoritmo (10x–1000x) → (2) Estructura de datos (2x–10x) → (3) Reducción de asignaciones (2x–5x) → (4) Localidad de caché (1.5x–3x) → (5) SIMD/Paralelismo (2x–8x). Comentar los hot spots optimizados para que ediciones futuras no los reviertan.
- **Objetivos de referencia (servicios web):** Latencia `<10ms` (p50), `<50ms` (p95), `<200ms` (p99); throughput `>10,000 RPS`; `<1KB` de asignaciones por request.
- **Optimizaciones de alto impacto:**
  - **Allocator global (`M-MIMALLOC-APPS`):** **`mimalloc`** (o `tikv-jemallocator`, nunca el deprecado `jemallocator`) vía `#[global_allocator]` en aplicaciones (hasta 25% de mejora; medir primero).
  - **Compilación release (solo apps, nunca defaults de libs):** `-C target-cpu=x86-64-v3` (baseline de despliegue, nunca `native` en config commiteada), `lto = true`, `codegen-units = 1`, PGO instrumentado o **sample-based PGO (`-C profile-sample-use`, estable en Rust 1.100)** / BOLT vía `cargo-pgo`. Usar `#[cold] #[inline(never)]` en rutas de error/fallback.
  - **Memoria, Caché y Estructuras:** `Vec::with_capacity` (`M-INITIAL-CAPACITY`), `clear()` + reutilización fuera de bucles, `write!` en `&mut String` o `fmt::NumBuffer::format_into` (1.98), `shrink_to_fit` (`M-SHRINK-TO-FIT`), `Box<[T]>`/`Box<str>` (`M-BOX-DST`), **`Arc<str>`/`Rc<str>`** (1 asignación vs 2 en `Arc<String>`), `SmallVec`/`ArrayVec`/`ThinVec`/`CompactString`, `Vec` ordenado + `binary_search` para conjuntos pequeños estáticos, arenas `bumpalo`, `foldhash`/`rustc-hash` (`M-FAST-HASHER`, solo claves confiables), **`rkyv`** + `bytecheck` zero-copy. Evitar `Iterator::chain` en hot loops (rama por elemento).
  - **False Sharing y NUMA:** Alinear contadores atómicos adyacentes con `#[repr(align(64))]` (diagnosticar con `perf stat -d`: `LLC-load-misses`); fijar afinidad con `numactl` en cargas NUMA.
  - **Símbolos y Layout Cargo (1.97–1.100):** Rust 1.97 usa `v0` symbol mangling por defecto (actualizar profilers/demanglers); Rust 1.100 cambió el layout intermedio de `target/` (nunca scrapear rutas internas; usar `--message-format=json`).
- **Perfil de tamaño binario mínimo:**
  ```toml
  [profile.min-size]
  inherits = "release"
  opt-level = "z"
  lto = true
  codegen-units = 1
  panic = "abort"
  strip = true
  ```
  Añadir `RUSTFLAGS="-Cforce-unwind-tables=no"` desde Rust 1.92 para eliminar las tablas de unwind emitidas por defecto.
- **Benchmarking y Profiling:**
  - **CI Linux (determinista):** **`Gungraun >= 0.20`** (sucesor oficial del EOL `iai-callgrind`; conteo determinista vía Valgrind/`perf` en runners compartidos; no opera en Windows). Prohibido usar puertas bloqueantes _wall-clock_ en VMs compartidas.
  - **Local / bare-metal:** **`Criterion 0.8`** (mantenido activamente, multiplataforma) o **`Divan`** para iteración rápida local.
  - **Profiling:** `samply`, `cargo-flamegraph`, `perf`+`hotspot`, `heaptrack`, **`dhat`** (tests unitarios de asignaciones heap), `hotpath.rs`, `dial9`, `tokio-console` (solo interactivo).

---

## 4. Observabilidad (`tracing` + OTLP)

- **Stack estándar y 3 Señales:** **`tracing`** + **`tracing-subscriber`** (JSON estructurado, `EnvFilter`, convenciones semánticas OTel `component.operation.state`, regla `M-LOG-STRUCTURED`); `log` para librerías con presupuesto mínimo de dependencias. Diseñar intencionalmente **Logs** (eventos estructurados con campos nombrados, cero secretos/PII), **Traces** (camino causal con `#[tracing::instrument(skip(...))]`) y **Metrics** (RED + USE con cardinalidad de labels estrictamente acotada — nunca `user_id`/`session_id`). **Regla de librerías:** las librerías emiten eventos pero **jamás** instalan un subscriber. Evaluar expresiones costosas inline (`debug!(summary = ?summarize())`) para evaluación perezosa y nunca emitir telemetría dentro de hot loops internos.
- **Las 5 Reglas OTLP de Producción:**
  1. Fijar exactamente la misma versión menor en todos los crates `opentelemetry*` y su `tracing-opentelemetry` correspondiente.
  2. Propagar contexto en tareas lanzadas con `.instrument(tracing::Span::current())` dentro de `tokio::spawn`.
  3. Extraer W3C `traceparent` mediante `axum-tracing-opentelemetry` (`OtelAxumLayer`) y habilitar `reqwest-rustls` en `opentelemetry-otlp`.
  4. Filtrar `opentelemetry=off,hyper=off,h2=off,reqwest=off` en el bridge de logs OTLP (evita bucles infinitos de telemetría) y usar exportadores batch.
  5. En apagado elegante, invocar `.shutdown()` en orden estricto: **traces → metrics → logs (último)**.

---

## 5. Blueprint CI/CD en 3 Cadencias

| Cadencia | Comandos y Controles Obligatorios | Política |
| :--- | :--- | :--- |
| **Cada PR (rápido, bloqueante)** | `cargo fmt --all -- --check` · `RUSTDOCFLAGS="-D warnings" cargo doc --workspace --no-deps` · `CARGO_BUILD_WARNINGS=deny cargo clippy --workspace --all-targets --all-features --locked --keep-going` *(con `rust-toolchain.toml` fijado)* · `cargo nextest run --workspace --locked` + `cargo test --doc` · job MSRV (`cargo build --all-features`, sin bloquear por warnings si `<1.97`) · `cargo deny check` · `cargo vet` · *(libs: `cargo hack --feature-powerset --no-dev-deps` + `no_std` + `cargo semver-checks`)* | `permissions: contents: read`, `concurrency` con `cancel-in-progress: true`, `timeout-minutes`, validar YAML con `actionlint`, sin red saliente. |
| **Nightly / Programado (profundo)** | `Miri` (`-Zmiri-tree-borrows -Zmiri-strict-provenance -Zmiri-symbolic-alignment-check`) · `cargo kani` · `cargo mutants --test-tool=nextest` · `cargo fuzz` · benchmarks `Gungraun` | **Job aislado sin secretos y sin caché `target/` compartida de PRs.** |
| **Release (inmutable, trazable)** | Trusted Publishing (OIDC) únicamente · `cargo auditable build --release --locked` (LTO, `target-cpu`, evaluar `overflow-checks = true`) · `cargo cyclonedx --format json` · `SOURCE_DATE_EPOCH` · verificar ausencia de `ring` en TLS público | Herramientas CLI fijadas a versión exacta. |
