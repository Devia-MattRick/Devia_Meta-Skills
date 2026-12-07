# 01. Toolchain, Edition 2024, Workspace Architecture & Build Scaling

> **Dominio SSOT:** Estándar de compilador y edición (Rust 1.100.1 / Edition 2024), estabilizaciones clave (1.84→1.100.1), arquitectura de workspaces Cargo, lints centralizados, configuración IDE (`rust-analyzer`) y escalado de tiempos de compilación.

---

## 1. Estándar de Producción y Edition 2024

- **Estándar vigente:** **Rust 1.100.1+** con **`edition = "2024"`** (estabilizada en Rust 1.85.0, RFC #3501; migración automatizada mediante `cargo fix --edition`).
- **Naturaleza del ecosistema:** Rust es un lenguaje de sistemas compilado con ecosistema modular sobre Cargo (no un framework monolítico), que aloja frameworks especializados (Tokio, Axum, Pingora, Embassy, Dioxus, Tauri v2, Bevy).

### 1.1 Los 5 Cambios Fundamentales de Edition 2024
1. **Captura de lifetimes en RPIT:** Return-position `impl Trait` captura por defecto todos los parámetros genéricos y lifetimes en alcance, salvo que se acote explícitamente con `use<..>`.
2. **Temporales en `if let` y tail expressions:** Los temporales en la condición de `if let` se liberan *antes* de entrar en la rama `else`, evitando deadlocks en `RwLock`/`Mutex` y habilitando `let` chains (Rust 1.88).
3. **Endurecimiento sintáctico de `unsafe`:**
   - Bloques FFI requieren `unsafe extern`.
   - Atributos sensibles a soundness requieren `#[unsafe(...)]` (ej. `#[unsafe(no_mangle)]`, `#[unsafe(naked)]`).
   - Referencias a `static mut` denegadas por defecto.
   - `unsafe_op_in_unsafe_fn` activado por defecto.
   - Mutaciones de variables de entorno del proceso (`std::env::set_var`) marcadas como `unsafe` por riesgo de data race en programas multihilo.
4. **Cargo y `rustdoc`:** `resolver = "3"` (resolución de dependencias consciente de MSRV respetando `rust-version` raíz) y doctests fusionados en un único ejecutable.
5. **Prelude y sintaxis:** `Future` e `IntoFuture` en el prelude; `Box<[T]>` implementa `IntoIterator`; `gen` es palabra reservada; cierres asíncronos `async || {}` y traits `AsyncFn`/`AsyncFnMut`/`AsyncFnOnce` (requieren `rust-version = "1.85"` en crates publicados).

### 1.2 Estabilizaciones Críticas del Compilador (1.84 → 1.100.1)
| Versión | Capacidad / Cambio Clave | Impacto Práctico |
| :--- | :--- | :--- |
| **1.84** | Strict Provenance (RFC #3559) | Abandono de `ptr as usize as *const T`; usar `ptr::addr()`, `with_addr()`, `map_addr()`. |
| **1.85** | Edition 2024, `async || {}`, `AsyncFn*` | Cierres async que capturan referencias sin `'static` ni boxing. |
| **1.86** | Trait upcasting | `&dyn Trait` / `Arc<dyn Trait>` → `&dyn Supertrait` / `&dyn Any` sin métodos manuales `as_supertrait`. |
| **1.88** | `let` chains (Edition 2024) | Combinación ergonómica de múltiples `if let` y condiciones booleanas. |
| **1.89** | Lint `mismatched_lifetime_syntaxes` | Detecta inconsistencias entre lifetimes elididos y explícitos. |
| **1.90** | `LLD` linker por defecto en `x86_64-unknown-linux-gnu` | Reducción drástica de tiempos de enlazado en Linux. |
| **1.91** | `ptr::with_exposed_provenance` en `const` | Soporte const para provenance expuesta. |
| **1.92** | Tablas de unwind emitidas incluso con `panic = "abort"` | Preserva backtraces; usar `-Cforce-unwind-tables=no` para tamaño binario mínimo absoluto. |
| **1.93** | Métodos de slice en `MaybeUninit` | `assume_init_ref`, `assume_init_mut`, `assume_init_drop`, `write_copy_of_slice`, `write_clone_of_slice`. |
| **1.94** | `slice::array_windows` | Elimina bounds checks dinámicos mediante inferencia de longitud constante. |
| **1.95** | Guardas `if let` en `match`; `cfg_select!` | `cfg_select!` reemplaza nativamente al crate `cfg-if`. |
| **1.96** | Rangos `Copy` en `core::range::Range`; parches Cargo | Corrige CVE-2026-5223 (symlinks en tarballs) y CVE-2026-5222 (auth URLs). |
| **1.97** | `CARGO_BUILD_WARNINGS=deny` + `--keep-going` | Fallo estricto de warnings en CI recopilando todos los errores en una sola pasada. |
| **1.98** | `format_into(&mut NumBuffer)`; `algebraic_*` en floats | Formateo decimal rápido (paridad `itoa`); vectorización/reordenamiento float sin UB. |
| **1.99** | Guía contra unleaking de `Box::leak`; CI sin incremental | Usar `Box::into_raw`/`into_non_null`; Cargo desactiva compilación incremental en CI automáticamente. |
| **1.100.0** | Never type (`!`), Allocator API base, `core::mem::DropGuard`, `[lints.cargo]`, `min-publish-age`, Build Dir Layout v2 | `Result<T, !>`, RAII cleanup guards nativos, prohibición de conjurar testigos ZST (ej. PyO3 `Python<'py>`), cooldown nativo supply chain. |

### 1.3 Rediseños Nightly (H2 2026) y Project Goals
- **Polonius Alpha:** Borrow checker sensible al flujo (acepta retorno de `HashMap::get_mut` + mutación en rama `None`; vigilar regresiones ocasionales de 2–3x en tiempo de compilación).
- **Next-Gen Trait Solver:** Biblioteca compartida entre `rustc` y `rust-analyzer` (reemplaza Chalk).
- **Parallel Frontend:** Paralelización de type checking y borrow checking.
- **Rust Project Goals 2026 (RFC #3935):** 90 metas en 9 arcos (*Beyond the `&`*, *Binary size reduction*, *Constify all the things*, *Fast Builds / `build-std`*, *Just add async*, *Project Zero*, *Rust for Linux*, *Safety-Critical Rust*, *The Borrow Checker Within*), más `cargo-script`.

---

## 2. Arquitectura de Proyectos y Workspaces Cargo

### 2.1 Árbol de Decisión y Checklist de 7 Puntos
Evaluar estos 7 criterios antes de elegir la topología:
1. Tamaño esperado `>20K LOC`
2. Equipo `>5` desarrolladores
3. Necesidad de modularidad estricta / límites de dominio
4. Reutilización de bibliotecas internas
5. Despliegues independientes por servicio/binario
6. Suites de tests separadas
7. Compilación paralela para acelerar builds

| Resultado Checklist | Topología Recomendada | Perfil | Build Típico |
| :--- | :--- | :--- | :--- |
| **0–1 SÍ** | **Single Crate** (`src/main.rs` o `src/lib.rs`) | `<5K LOC`, 1–2 devs, MVP/CLI simple | `<30s` |
| **1–2 SÍ** | **Binary + Library** (`[lib]` + `[[bin]]`) | `5K–20K LOC`, 2–5 devs, lógica de dominio separada de I/O | `30s–2min` |
| **3+ SÍ** | **Multi-Crate Workspace** | `>20K LOC`, 5+ devs, múltiples servicios o contextos acotados | Escalable |

**Ruta de migración natural:** Fase 1 Single Crate (0–5K) → Fase 2 Bin+Lib (5K–20K) → Fase 3 Multi-Crate Workspace (20K+).

### 2.2 Patrones de Organización de Workspaces y Red Flags
- **Estructura plana obligatoria (`M-CRATES-FLAT-FOLDER`, `M-CARGO-WORKSPACE`, `M-SMALLER-CRATES`):** Ubicar todos los crates miembros en un nivel plano `crates/<nombre>/`.
- **3 Patrones Canónicos:**
  1. **Layered (Clean Architecture):** `crates/{domain, application, infrastructure, api}` — flujo de dependencias estrictamente hacia adentro (`domain <- application <- infrastructure <- api`), cero dependencias circulares. La capa `domain` es 100% pura (sin I/O ni DB).
  2. **Service-Oriented:** `crates/{shared, user-service, order-service, notification-service}`.
  3. **Library + Multiple Binaries:** `crates/{core, cli, server, worker}`.
- **Red Flags a evitar:**
  - Nunca iniciar un MVP/prototipo con workspace multi-crate (sobreingeniería prematura).
  - Tamaño mínimo orientativo de crate: `~1K–2K LOC` salvo librerías reutilizables. Apuntar a **5–10 crates**, no 50 micro-crates artificiales.
  - Cada crate debe representar un límite de dominio o unidad de despliegue real.

### 2.3 `Cargo.toml` Raíz, Lints Centralizados y MSRV Triple Agreement
Centralizar dependencias en `[workspace.dependencies]` (siempre con **`default-features = false`** para que cada miembro opte explícitamente por sus features aditivas; en Rust 1.99+ los miembros pueden sobreescribir `default-features = false` heredado), metadatos en `[workspace.package]` y lints en `[workspace.lints]` (cada miembro hereda con `[lints] workspace = true` y `<dep>.workspace = true`):

```toml
[workspace]
resolver = "3"
members = ["crates/*"]

[workspace.package]
edition = "2024"
rust-version = "1.85"

[workspace.lints.rust]
unsafe_code = "forbid"
unsafe_op_in_unsafe_fn = "deny"
ambiguous_negative_literals = "warn"
missing_debug_implementations = "warn"
missing_docs = "warn" # "deny" en librerías públicas
unreachable_pub = "warn"
redundant_imports = "warn"
redundant_lifetimes = "warn"
trivial_numeric_casts = "warn"
unused_lifetimes = "warn"
unexpected_cfgs = "warn" # Rust 1.80+: detecta typos en #[cfg(...)]

[workspace.lints.clippy]
pedantic = { level = "warn", priority = -1 } # Grupos SIEMPRE priority = -1
unwrap_used = "deny"
expect_used = "deny" # "deny" en librerías públicas/críticas; "warn" en apps/CLIs
indexing_slicing = "warn"
undocumented_unsafe_blocks = "deny"
multiple_unsafe_ops_per_block = "deny"
missing_safety_doc = "deny"
map_err_ignore = "deny"
cast_possible_truncation = "warn"
cast_sign_loss = "warn"
allow_attributes = "warn"
allow_attributes_without_reason = "deny"
large_futures = "warn"
fn_params_excessive_bools = "warn"
clone_on_ref_ptr = "warn"
redundant_clone = "warn"
dbg_macro = "warn"
todo = "warn"
```

- **Regla de Prioridad en `[lints]`:** Los grupos (`pedantic`, `all`, `rust_2018_idioms`) **deben** llevar `priority = -1` para que las anulaciones individuales funcionen; nunca habilitar `clippy::restriction` completo.
- **`clippy.toml` (solo perillas/knobs):** Configurar `msrv`, `max-fn-params-bools = 1` (bloquea pares posicionales de booleanos sin penalizar setters unarios claros; combinar con regla semántica de `enum` si 1 `bool` es ambiguo), `allow-unwrap-in-tests = true`, `allow-expect-in-tests = true` y `allow-panic-in-tests = true` (todos valen `false` por defecto; notar que `examples/` y `benches/` quedan fuera de `#[cfg(test)]`). Los niveles viven en `Cargo.toml`, no en `clippy.toml`.
- **Lints Adicionales Recomendados (Perfil `BeautifulRust` Drop-In):**
  - En `[workspace.lints.rust]`: `rust_2018_idioms = { level = "warn", priority = -1 }` (evita lifetimes elididos ocultos como `Formatter` en lugar de `Formatter<'_>`).
  - En `[workspace.lints.clippy]`: `all = { level = "warn", priority = -1 }`, `mod_module_files = "warn"` (impone `foo.rs`+`foo/`), `panic_in_result_fn = "warn"`, `missing_panics_doc = "warn"` (`[lib]`), `missing_errors_doc = "warn"` (`[lib]`), `missing_assert_message = "warn"`, `struct_excessive_bools = "warn"`, `rc_buffer = "warn"` (`Rc<str>`/`Rc<[T]>` en lugar de `Rc<String>`/`Rc<Vec<T>>`), `exhaustive_enums = "warn"` (`[lib]`), `string_add = "warn"`, `wildcard_imports = "warn"`, `print_stdout = "warn"` (`[lib]`), `print_stderr = "warn"` (`[lib]`), `as_conversions = "warn"`.
  - **Excepciones pragmáticas (`allow`):** `module_name_repetitions = "allow"`, `must_use_candidate = "allow"`, `module_inception = "allow"` (módulo hoja nombrado igual que su ítem principal), `enum_glob_use = "allow"` (`use Enum::*` dentro de funciones con `match`).
  - **Excepciones obligatorias para crates Bevy (`bevy` / `bevy_ecs`):** `elided_lifetimes_in_paths = "allow"` (bajo `[lints.rust]`), y `needless_pass_by_value = "allow"`, `type_complexity = "allow"`, `too_many_arguments = "allow"` (bajo `[lints.clippy]`; ver `references/07` §5).
- **MSRV Triple Agreement:** `rust-version` en `Cargo.toml` (piso `1.85` en librerías públicas, `1.94` si usa `sqlx 0.9`; en workspaces virtuales declarar siempre `resolver = "3"` explícitamente en `[workspace]`), `msrv` en `clippy.toml` y el job más antiguo de CI deben coincidir exactamente. Subir MSRV solo en releases minor (nunca patch). Fijar `channel = "1.100.1"` en `rust-toolchain.toml` para CI/apps.
- **Regla `M-LINT-OVERRIDE-EXPECT`:** Usar siempre `#[expect(lint, reason = "...")]` (1.81+); reservar `#[allow(..., reason = "...")]` únicamente para macros, código generado y compilación condicional `#[cfg]`. Nunca escribir `#![deny(warnings)]` en código fuente.
- **Lints de Cargo y Warnings de Build:** En Rust 1.97+, usar `CARGO_BUILD_WARNINGS=deny` + `--keep-going` en CI con `rust-toolchain.toml` fijado (sin invalidar caché ni afectar dependencias transitivas; nunca `RUSTFLAGS="-Dwarnings"`). Si `linker_messages` genera falsos positivos, silenciarlo puntualmente. En Rust 1.100+, habilitar `[workspace.lints.cargo]` con `unused_dependencies = "deny"`.
- **Formato (`rustfmt.toml`) y Orden de Imports:** Mantener `edition = "2024"`, `max_width = 100` en estable (omitir `imports_granularity` y `group_imports` de `rustfmt.toml` pues siguen siendo nightly-only). Si se ejecuta un paso opcional de CI con `cargo +nightly fmt`, pasar `--config imports_granularity=Module,group_imports=StdExternalCrate`.
- **Higiene de `build.rs` y Módulos:** `build.rs` debe ser mínimo, determinista, idempotente, sin llamadas de red y siempre emitir `cargo::rerun-if-changed=...`. Organizar módulos **por feature** (no por tipo `models/`/`handlers/`); usar **`foo.rs` + `foo/`** por defecto (`clippy::mod_module_files = "warn"`) y nunca mezclar con `foo/mod.rs` en el mismo workspace.
- **Postura del Repositorio (`docs/agents/rust.md`):** Documentar en cada repo su postura autoritativa (Edition, MSRV, runtime async, `no_std`, política `unsafe`, validez de `--all-features`, herramientas instaladas) para que agentes y revisores no impongan defaults incompatibles.

---

## 3. Plugins Cargo, IDE, Pre-commit y Escalado de Compilación

- **Instalación rápida de plugins:** Usar **`cargo-binstall`** para evitar compilar herramientas CLI desde fuente.
- **Suite esencial de plugins Cargo:**
  - *Desarrollo y Tests:* `bacon`, `cargo-nextest`, `cargo-llvm-cov`, `cargo-hack`, `cargo-expand`.
  - *Seguridad y Supply Chain:* `cargo-deny`, `cargo-vet`, `cargo-audit`, `cargo-auditable`, `cargo-cyclonedx`, `cargo-geiger`, `cargo-careful`.
  - *Calidad y Tamaño:* `cargo-semver-checks`, `cargo-machete`, `cargo-bloat`, `cargo-llvm-lines`.
- **Pre-commit (presupuesto ≤ 2 segundos):** Conveniencia local, nunca reemplaza CI. Formatear/lintear solo `.rs` en staging (`git diff --cached --name-only --diff-filter=ACM -- '*.rs'`) vía `.githooks/pre-commit`, `lefthook.yml` (`parallel: true`) o `.pre-commit-config.yaml` (`pass_filenames: false` para clippy). Nunca correr `cargo test`, `--release` ni `cargo audit` en pre-commit; si reformatea y re-stagea, abortar si hay cambios unstaged en el mismo archivo.
- **Configuración de `rust-analyzer`:**
  - `check.command = "clippy"`.
  - Directorio de target dedicado (`analyzerTargetDir: true` / `target/rust-analyzer`) para no bloquear locks con compilaciones CLI.
  - En workspaces masivos, desactivar `check.workspace` para acotar el análisis al crate activo (`-p`).
- **Aceleración de Compilación y Monorepos:**
  - **Linkers rápidos:** `LLD` (default Linux x86_64 desde 1.90), **`mold`**, o **`wild`** (linker en Rust con soporte LTO directo).
  - **Diagnóstico y caché:** `cargo build --timings`, **`sccache`**, **`cargo-hakari`** (`workspace-hack` para unificar features y evitar recompilaciones duplicadas), backend **`Cranelift`** en nightly para builds debug.
  - **Monorepos políglotas:** **Bazel** (`rules_rust`/`rules_rs`) o **Buck2**.
  - **Objetivo de compilación incremental:** `< 2 minutos`.
