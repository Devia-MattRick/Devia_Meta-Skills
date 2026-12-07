---
name: rust-engineering-master
description: Skill Orquestadora Definitiva y SSOT de Ingeniería, Arquitectura, Seguridad y Prácticas Modernas de Rust (Rust 1.100.1 / Edition 2024). Consolida sin redundancia todo el conocimiento útil de 11 fuentes (rust-architect, Rust Arquitectura y Prácticas dic 2026, rust-agentic-skills, rust-by-practice, Apollo rust-best-practices, rewrite-rs/skills, rust-skills-main1, actionbook/rust-skills v2.0.9, rust-skills-master v1.7.0 con 268 reglas, fast-anything y BeautifulRust): arquitectura de workspaces Cargo y drop-in lints, ownership/lifetimes/type-driven design/Serde/Macros/Design Patterns, manejo de errores y Dictionary of Pain (E0xxx), async/Tokio/cancel-safety/actores/distribuidos, seguridad/unsafe (47 reglas)/FFI/PQC (aws-lc-rs)/supply chain, pirámide de verificación de 5 niveles, rendimiento/observabilidad OTLP, especialistas de dominio (Web/DB/CLI/Cloud/Embedded/ML/eBPF/DPDK/GPU/Pest/RON/MCP/Bevy 0.20), porting a Rust completo y quirúrgico de hot-paths (fast-anything) en 15 lenguajes, flujos agénticos (RPI/Meta-Cognición 3 Capas/Code Review 3 niveles) y resolución aislada de 32 contradicciones.
user-invocable: true
allowed-tools: Read Write Edit Glob Grep Bash
---

# Rust Engineering Master — Skill Orquestadora SSOT (Edition 2024)

> **Seguridad en Compilación. Cero Costo Oculto. Evidencia Empírica. Cero Redundancia.**
> Fuente Única de Verdad (SSOT) consolidada para diseñar, construir, depurar, auditar y escalar software en **Rust 1.100.1+ / Edition 2024**.

---

## 1. Filosofía y Estándar de Gobierno

1. **Estándar Vigente:** Todo proyecto nuevo adopta **Rust Edition 2024** (`resolver = "3"`, `rust-version = "1.85"` mínimo, objetivo 1.100.1+) con lints centralizados en `[workspace.lints]`.
2. **Seguridad por Defecto:** `#![forbid(unsafe_code)]`, `unwrap_used = "deny"`, `#[expect(lint, reason = "...")]` sobre `#[allow]`, Strict Provenance y criptografía PQC (`aws-lc-rs`, sin `ring`).
3. **Divulgación Progresiva (SSOT):** Esta `SKILL.md` actúa estrictamente como **orquestadora y router**. Carga únicamente las referencias dimensionales necesarias para la tarea activa.

---

## 2. Router de Intención y Modos Operativos

Clasificar toda solicitud Rust en una de las 5 ramas deterministas antes de actuar:

| # | Rama / Señal de Entrada | Modo Activado | Referencias y Scripts a Cargar |
| :--- | :--- | :--- | :--- |
| **1** | `error`, `fail`, `panic`, `E0xxx`, borrow checker, sintaxis, bug lógico | **Lint / Syntax / Debug Hunter** | [`03-error-handling-robustness-diagnostics.md`](references/03-error-handling-robustness-diagnostics.md) · [`scripts/explain_error.py`](scripts/explain_error.py) |
| **2** | `parse`, `grammar`, `PEG`, `.pest` | **Pest Specialist** | [`07-ecosystem-stack-domain-specialists.md`](references/07-ecosystem-stack-domain-specialists.md) |
| **3** | `config`, `.ron`, `serialize`, servidor MCP Rust | **RON & MCP Specialist** | [`07-ecosystem-stack-domain-specialists.md`](references/07-ecosystem-stack-domain-specialists.md) |
| **4** | `audit`, `unsafe`, `FFI`, `crypto`, `secrets`, `supply chain`, `CVE`, `SQL` | **Security & Supply Chain Specialist** | [`05-security-unsafe-ffi-supply-chain.md`](references/05-security-unsafe-ffi-supply-chain.md) · [`scripts/rust_audit_gate.py`](scripts/rust_audit_gate.py) |
| **5** | `port`, `migrate`, `rewrite`, `hot-path`, `fast-anything`, `C/C++/Go/Java/Python/TS/Ruby/PHP/C#/Swift/CUDA` | **Porting to Rust Specialist** | [`10-porting-to-rust-guides.md`](references/10-porting-to-rust-guides.md) · [`05-security-unsafe-ffi-supply-chain.md`](references/05-security-unsafe-ffi-supply-chain.md) |
| **6** | `create`, `implement`, `refactor`, `review`, `bevy`, `architecture`, `async`, `test`, `perf` | **Rust Core & Architect (Default)** | [`01`](references/01-toolchain-edition-workspace.md), [`02`](references/02-ownership-lifetimes-types-idioms.md), [`04`](references/04-async-concurrency-resilience.md), [`06`](references/06-testing-verification-performance-observability.md), [`07`](references/07-ecosystem-stack-domain-specialists.md), [`08`](references/08-agentic-workflows-architecture-governance.md) |

> **Flujo de Ejecución:** Para tareas complejas, aplicar el bucle **RPI (`Research -> Plan -> Implement -> Verify`)** con compuertas humanas o el proceso **Architect en 9 fases / Director-Implementor** documentado en [`08-agentic-workflows-architecture-governance.md`](references/08-agentic-workflows-architecture-governance.md).

---

## 3. Índice Maestro de Referencias SSOT (`references/`)

| # | Archivo de Referencia | Dimensión / Área que Gobierna |
| :--- | :--- | :--- |
| **01** | [`references/01-toolchain-edition-workspace.md`](references/01-toolchain-edition-workspace.md) | **Toolchain, Edition 2024 y Workspaces:** 5 cambios de Edition 2024, estabilizaciones 1.84→1.100.1, árbol de decisión Single/Bin+Lib/Workspace, `[workspace.lints]`, plugins Cargo, `rust-analyzer` y escalado de compilación. |
| **02** | [`references/02-ownership-lifetimes-types-idioms.md`](references/02-ownership-lifetimes-types-idioms.md) | **Ownership, Lifetimes, Tipos e Idioms:** Borrowing, NLL, split borrows, `'static` vs `T: 'static`, HRTB, Newtype, Typestate, Zero-Copy, Generics/Traits/AFIT, Closures/Iteradores, matriz de mutabilidad interior, guías `C-*`/`M-*`, colecciones, conversiones, `rustdoc` y SemVer. |
| **03** | [`references/03-error-handling-robustness-diagnostics.md`](references/03-error-handling-robustness-diagnostics.md) | **Errores, Diagnóstico y Anti-Patrones:** `panic!` vs `Result`, `thiserror 2.0` / Canonical Error Struct / `anyhow` / `snafu`, Dictionary of Pain (`E0502`, `E0382`, `E0597`), protocolos Syntax Hunter y Debug Helper, y catálogo de 10 trampas críticas. |
| **04** | [`references/04-async-concurrency-resilience.md`](references/04-async-concurrency-resilience.md) | **Async, Concurrencia y Resiliencia:** Tokio (prohibición de `async-std`), jerarquía de primitivas (Atomics → Canales → `RwLock` → `Papaya` → `Mutex`), cancel-safety en `tokio::select!`, retries/circuit breaker/backpressure, health checks K8s y Graceful Shutdown. |
| **05** | [`references/05-security-unsafe-ffi-supply-chain.md`](references/05-security-unsafe-ffi-supply-chain.md) | **Seguridad, `unsafe`, FFI, Cripto y Supply Chain:** `// SAFETY:`, Strict Provenance, Miri Tree Borrows, `zerocopy`, FFI (`cxx`, `PyO3`, `UniFFI`), PQC `aws-lc-rs` (deprecación de `ring`), defensa contra overflow/`serde` CWE-502/SQLi/dinero (`rust_decimal`), supply chain en 6 capas y Safety-Critical Rust. |
| **06** | [`references/06-testing-verification-performance-observability.md`](references/06-testing-verification-performance-observability.md) | **Testing, Verificación, Performance y Observabilidad:** TDD, pirámide de 5 niveles (`nextest`, `proptest`, `cargo-mutants`, `cargo-fuzz`, `Miri`/`Loom`/`Shuttle`, `Kani`/`Creusot`/`Verus`), `mimalloc`, PGO, perfil `min-size`, `Gungraun`/`Divan`, `tracing` + 5 reglas OTLP y CI/CD en 3 cadencias. |
| **07** | [`references/07-ecosystem-stack-domain-specialists.md`](references/07-ecosystem-stack-domain-specialists.md) | **Ecosistema 2026 y Especialistas de Dominio:** Stack de producción (Axum 0.8, SQLx 0.9, Diesel 2.3, Jiff 1.0, Polars, Embassy, Wasmtime 46/WASI 0.3, Clap v4, Tauri v2), especialista PEG (`pest`), especialista `RON`, higiene `stdio` para servidores MCP y **especialista ECS `Bevy 0.20`** (convenciones, bugs `B0001`/`B0002`, `ApplyDeferred`, testing headless). |
| **08** | [`references/08-agentic-workflows-architecture-governance.md`](references/08-agentic-workflows-architecture-governance.md) | **Flujos Agénticos y Gobernanza Arquitectónica:** Bucle RPI/Beast Mode, Intent Router, proceso Architect en 9 fases, fronteras Director vs Implementor, Superpowers Plans, ADRs, Code Review 3 niveles (`Must fix`/`Should fix`/`Consider` + `"What's already good"`), arquitectura AI de 3 capas y reglas `M-DESIGN-FOR-AI`. |
| **09** | [`references/09-contradictions-resolution.md`](references/09-contradictions-resolution.md) | **Registro de Contradicciones Pendientes:** Cola limpia (**0 pendientes**; las 32 resoluciones históricas `C-01`..`C-32` ya fueron verificadas y remediadas directamente en `01`–`10` con corte Rust 1.100.1 / dic 2026). |
| **10** | [`references/10-porting-to-rust-guides.md`](references/10-porting-to-rust-guides.md) | **Porting a Rust (Completo + Quirúrgico `fast-anything`):** Espina dorsal en 5 fases, 3 End States (A/B/C), tests 1-a-1 primero, `PORTING.md`, playbooks para C/C++/Go/Java/Python/TS y **Porting Quirúrgico de Hot-Paths (`fast-anything`)** en **15 lenguajes** (PyO3, napi-rs, Fiddle, FFM, cgo, PHP FFI, CUDA host/device `nvptx64`, Swift, P/Invoke, R, PowerShell, Android ART). |

---

## 4. Índice de Scripts Deterministas (`scripts/`)

| Script | Propósito | Uso |
| :--- | :--- | :--- |
| [`scripts/explain_error.py`](scripts/explain_error.py) | Diagnóstico rápido de códigos `E0xxx` (consulta Dictionary of Pain local y hace fallback a `rustc --explain`). | `python scripts/explain_error.py E0502` |
| [`scripts/rust_audit_gate.py`](scripts/rust_audit_gate.py) | Quality Gate local: `rustfmt`, `clippy -D warnings`, `nextest`/`cargo test`, `cargo-deny`/`audit` y escaneo estático (`unwrap()`, `unsafe` sin `// SAFETY:`, `ring` en `Cargo.lock`). | `python scripts/rust_audit_gate.py [ruta]` |
| [`scripts/init_rust_workspace.py`](scripts/init_rust_workspace.py) | Scaffolding de workspace Rust Edition 2024 con `[workspace.lints]` SSOT y dependencias base. | `python scripts/init_rust_workspace.py <nombre> [--dir <ruta>]` |

---

## 5. Las 12 Leyes Inmutables de Ingeniería Rust

1. **Edition 2024 & `resolver = "3"`** en todo proyecto nuevo; lints centralizados en `[workspace.lints]`.
2. **`#![forbid(unsafe_code)]`** por defecto; todo bloque `unsafe` aislado requiere `// SAFETY:` y validación bajo Miri Tree Borrows + Strict Provenance.
3. **Cero `.unwrap()` en producción** (`clippy::unwrap_used = "deny"`); errores tipados con `thiserror 2.0` en librerías y `anyhow` + `.context()` en aplicaciones.
4. **Usar `#[expect(lint, reason = "...")]`** en lugar de `#[allow(...)]`.
5. **Prestar antes que clonar** (`&str`, `&[T]`, `Cow`); resolver conflictos del borrow checker con split borrows o ámbitos `{}`.
6. **Estados inválidos irrepresentables:** `enum`, Newtypes (`TryFrom` en fronteras) y Typestate; cero APIs *stringly-typed*.
7. **Nunca bloquear Tokio:** prohibido `std::thread::sleep` o `std::sync::MutexGuard` a través de `.await`; prohibido `async-std`.
8. **Cancel-safety y Backpressure:** operaciones no cancel-safe protegidas en `tokio::select!`; nunca `tokio::spawn` sin acotar.
9. **Criptografía PQC y Dinero Seguro:** `aws-lc-rs` (sin `ring` en TLS público); `rust_decimal` o `i64` centavos para dinero (nunca `f32`/`f64`).
10. **Supply Chain Blindada:** `--locked`, `cargo-deny`, `cargo-vet`, Trusted Publishing (OIDC) y builds CI sin red saliente ni secretos en cachés de PR.
11. **Verificación Escalonada:** TDD sin tests tautológicos, `cargo-nextest` + `cargo test --doc`, `cargo-llvm-cov` (diagnóstico + delta PR), `cargo-mutants`, `proptest`, `cargo-fuzz` y `Gungraun 0.20` en CI Linux.
12. **Código Optimizado para Humanos e IA (`M-DESIGN-FOR-AI`):** ruta canónica única por ítem, sin glob re-exports ni comentarios de historia editorial.
