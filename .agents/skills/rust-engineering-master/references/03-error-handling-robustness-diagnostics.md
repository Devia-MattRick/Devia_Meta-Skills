# 03. Error Handling, Compiler Diagnostics & Anti-Patterns

> **Dominio SSOT:** Filosofía de errores (`panic!` vs `Result`), arquitectura de crates de error (`thiserror`, `anyhow`, `snafu`, Canonical Error Struct), Dictionary of Pain (`E0502`, `E0382`, `E0597`), protocolos Syntax Hunter y Debug Helper, y catálogo de los 10 anti-patrones críticos en Rust.

---

## 1. Filosofía de Errores: `panic!` vs `Result<T, E>`

- **`M-PANIC-IS-STOP` / `M-PANIC-ON-BUG`:** `panic!` se reserva estrictamente para bugs de programación o violaciones irrecuperables de invariantes; **nunca** para control de flujo mediante `catch_unwind`. Todo método conveniente que pueda entrar en pánico debe tener un hermano falible `try_*` (el método que entra en pánico envuelve al `try_*`).
- **`catch_unwind` (únicos 3 usos legítimos):** (1) Fronteras FFI (`extern "C"`), (2) aislamiento por request en servidores seguido de reinicio controlado, (3) defensa en profundidad no dependiente. Inútil bajo `panic = "abort"`.
- **Seguridad mínima ante pánicos:** Ejecutar primero el trabajo falible y confirmar cambios con pasos infalibles al final para que un unwind jamás deje invariantes a medio actualizar.
- **`Result<T, E>` y `Option<T>`:** Todo fallo esperado se modela como valor y se propaga con `?` y combinadores perezosos (`ok_or_else`, `map_or_else`, `unwrap_or_else`, `with_context`, `inspect_err`), evitando asignaciones tempranas en la ruta feliz y pirámides de `if let` / `match`.
- **Prohibiciones de producción:**
  - Bloquear `.unwrap()` en producción vía `clippy::unwrap_used = "deny"` (permitido solo en `#[cfg(test)]`).
  - Restringir `.expect("razón")` vía `clippy::expect_used = "warn"` exclusivamente a invariantes demostrables por construcción.
  - Nunca silenciar errores con `let _ = ...`.
  - Nunca propagar errores sin contexto accionable (qué falló, por qué, cómo resolverlo).
  - Nunca usar `assert!` sobre input no confiable si importa la resiliencia ante DoS, ni `debug_assert!` para invariantes de seguridad (se elimina en `--release`).
- **`fn main() -> Result<(), E>`:** Soportado nativamente; imprime `Debug` del error y retorna código de salida distinto de cero. Usar `RUST_BACKTRACE=1` o `full` para diagnóstico.

---

## 2. Arquitectura de Manejo de Errores

| Contexto | Estándar Recomendado | Reglas Clave |
| :--- | :--- | :--- |
| **Librerías públicas (errores enumerables)** | **`thiserror` 2.0** | `#[derive(thiserror::Error, Debug)]`, `#[error("...")]`, `#[from]`. Soporta `no_std` vía `core::error::Error`. Envolver fuentes duplicadas (ej. dos `io::Error`). |
| **SDKs / Librerías corporativas (SemVer estricto)** | **Canonical Error Struct (`M-ERRORS-CANONICAL-STRUCTS`)** | Struct por dominio con `Backtrace`, `source` y `ErrorKind` privado para evolucionar sin romper SemVer. |
| **Aplicaciones, CLIs y Servicios** | **`anyhow` / `eyre` (`color-eyre`) / `ohno`** | `M-APP-ERROR`: propagación ergonómica con `.context("...")` / `.with_context(|| format!(...))`. |
| **Sistemas distribuidos grandes** | **`snafu`** | Pila virtual de errores + `snafu::Location` (~100 KB overhead en `.rodata`). |

**Reglas transversales y Taxonomía de Dominio:**
1. Definir `impl From` en lugar de repetir `.map_err(...)` (`M-FROM-ERROR`).
2. **Estilo de mensajes (`err-lowercase-msg`):** Mensajes cortos, en minúscula inicial, una sola cláusula, sin punto final ni prefijo `error:`. `Display` imprime únicamente su propia capa (no duplicar `Error::source()`); el reporter de nivel superior recorre `source()` o `{:#}`. Capturar `std::backtrace::Backtrace::capture()` en structs de error, pero nunca imprimirlo dentro de `Display`.
3. **Contrato público de errores:** Implementar siempre `std::error::Error + Send + Sync + 'static` (nunca `()`, `String` o `&str`). Devolver entradas consumidas dentro del error (`into_items(self)`) para permitir reintentos sin pre-clonar. Mantener `Err(E)` en `<= 128 bytes` (`clippy::result_large_err`) usando `Box<ErrorInner>` si crece.
4. **Taxonomía por audiencia y recuperación:** Separar errores *User-facing* (`Validation`, `NotFound`), *Internal* (`DatabaseError` — loguear detalle interno con `tracing::error!`, devolver mensaje genérico al cliente), *System/Ops* (`Timeout`, `RateLimited`), *Transient* (reintentables vía `is_retryable(&self) -> bool`) y *Permanent* (fallo rápido). Para operaciones en lote con éxito parcial, usar `BatchResult<T> { succeeded, failed, skipped }`.
5. Definir alias de módulo: `pub type Result<T> = std::result::Result<T, AppError>;`.

---

## 3. Diagnóstico del Compilador: Dictionary of Pain, Syntax & Debug

> **Filosofía Lint Hunter:** *"No adivines; rastrea lifetimes."* Consultar primero con `python scripts/explain_error.py <E0xxx>`.

### 3.1 Dictionary of Pain (Errores Frecuentes del Borrow Checker)
- **`E0502`: Cannot borrow `x` as mutable because it is also borrowed as immutable**
  - *Causa:* Existe una referencia inmutable `&x` activa al intentar tomar `&mut x` o mutar `x`.
  - *Fix 1 (Re-scoping):* Encerrar el préstamo inmutable en un bloque `{}` para que se libere antes de la mutación.
  - *Fix 2 (Split borrow):* Separar el préstamo por campos individuales en lugar de prestar toda la estructura.
  - *Fix 3 (Clonación previa justificada):* Clonar el valor escalar/pequeño antes del préstamo mutable (`let val = x[0].clone(); x.push(val);`).
- **`E0382`: Use of moved value**
  - *Causa:* Se pasó `x` por valor a una función o bucle (`for item in vec`) y luego se volvió a usar.
  - *Fix 1 (Préstamo):* Pasar `&x` o iterar con `&vec` / `.iter()`.
  - *Fix 2 (Derive `Copy`):* Si el tipo es pequeño y trivial, derivar `Copy, Clone`.
  - *Fix 3 (Clonación):* `x.clone()` solo si el consumidor requiere propiedad independiente.
- **`E0597`: `x` does not live long enough**
  - *Causa:* Se intenta devolver o retener una referencia a una variable local que se destruye al salir del ámbito.
  - *Fix 1 (Propiedad):* Devolver el valor propietario (`String`) en lugar de `&str`.
  - *Fix 2 (Lifetime Lifting):* Declarar el almacenamiento *fuera* del ámbito donde se toma la referencia.
- **Mapa extendido Error → Pregunta de Diseño:**
  - `E0499` (múltiples `&mut`) → Split borrow por campos (`let Self { a, b, .. } = self;`) o rediseño de fronteras.
  - `E0506` / `E0507` / `E0509` (mutar/mover desde préstamo o `Drop`) → `std::mem::take` / `Option::take()` o mutabilidad interior justificada.
  - `E0515` (retornar referencia local) → ¿El llamador debe poseer el valor? Retornar propietario.
  - `E0716` (valor temporal destruido) → Ligar el temporal a una variable `let`.
  - `E0106` / `E0621` (lifetime faltante/desalineado) → Nombrar lifetimes con intención (`'src`, `'ctx`).
  - `E0038` (trait no dyn-compatible) → Quitar retorno `Self`/métodos genéricos, acotar con `where Self: Sized` o usar adaptador en capas.

### 3.2 Protocolo Syntax Hunter (Errores de Parseo Pre-Typecheck)
1. **Punto y coma (`;`):** Falta `;` al final de una sentencia (recordar: la última expresión de un bloque retorna valor **sin** `;`).
2. **Llaves (`{}`):** Verificar balanceo de bloques y expresiones `match`.
3. **Turbofish (`::<>`):** Llamadas a funciones genéricas requieren `collect::<Vec<_>>()`, `"5".parse::<i32>()`.
4. **Lifetimes:** Distinguir declaración (`fn f<'a>`) de uso (`x: &'a str`).

### 3.3 Protocolo Debug Helper (Pánicos y Errores Lógicos en Runtime)
1. **Reproducción:** Escribir un test que falle o crear un Minimal Reproducible Example (MRE).
2. **Aislamiento (Wolf Fence):** Búsqueda binaria sobre el flujo de ejecución usando `dbg!()` (preferido sobre `println!`).
3. **Resolución:** Corregir la lógica y eliminar **todas** las llamadas `dbg!()` antes de commitear.

---

## 4. Catálogo de los 10 Anti-Patrones y Trampas Ocultas

1. **`.clone()` reflexivo para silenciar al borrow checker:** Degrada latencia y memoria. Resolver con split borrows, ámbitos estrechos, `std::mem::take`/`replace`, índices en `Vec` o `Cow`.
2. **Abusar de `Deref` para simular herencia OOP:** Rompe expectativas idiomáticas; usar composición explícita y traits.
3. **Features de Cargo no aditivas (`M-FEATURES-ADDITIVE`):** Nunca diseñar features mutuamente excluyentes o negativas (`no-std`). Validar combinaciones con `cargo-hack`.
4. **Bloat por monomorfización:** Funciones genéricas grandes (`pub fn f<P: AsRef<Path>>`) duplican código máquina por cada tipo. Aplicar el patrón de función interna no genérica (`fn inner(path: &Path)`) o `#[momo]`; diagnosticar con `cargo-llvm-lines` y `cargo-bloat`.
5. **Sostener `std::sync::MutexGuard` a través de `.await` o bloquear workers de Tokio:** Causa deadlocks y starvation. Liberar el guard dentro de `{}` antes de `.await`; delegar CPU/bloqueo a `tokio::task::spawn_blocking` o Rayon; añadir puntos de cesión (`M-YIELD-POINTS`) en bucles largos.
6. **Inseguridad ante cancelación en `tokio::select!`:** Operaciones como `read_exact`, `write_all`, `mpsc::Sender::send` y `tokio::sync::Mutex::lock` **no son cancel-safe**. Usar reserva en 2 fases (`tx.reserve().await?.send(msg)`), fijar el futuro fuera del bucle (`pin!`) o aislar en `tokio::spawn`.
7. **Deadlocks de shards en `DashMap`:** Sostener dos guards sobre el mismo shard en un hilo o a través de `.await` produce deadlock. Liberar guards antes de la segunda consulta, o migrar cargas async/read-heavy a **`Papaya`** (lock-free).
8. **`tokio::spawn` sin acotar:** Conduce a OOM bajo picos de tráfico. Aplicar backpressure con `Semaphore` acotado, `tower::ConcurrencyLimit` y `LoadShed`.
9. **Stack overflow por futuros profundamente anidados (`M-ASYNC-STACK-SIZE`):** Detectar con `clippy::large_futures` y `-Zprint-type-sizes`; mitigar con `Box::pin(...)`.
10. **Unleaking de `Box::leak`:** Viola contratos de aliasing (guía oficial Rust 1.99). Si la memoria debe recuperarse, usar `Box::into_raw` o `Box::into_non_null`.
