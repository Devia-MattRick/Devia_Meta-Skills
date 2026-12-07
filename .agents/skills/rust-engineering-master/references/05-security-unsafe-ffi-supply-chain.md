# 05. Security, `unsafe` Rust, FFI, Modern Crypto & Supply Chain

> **Dominio SSOT:** Reglas de `unsafe` y modelos de memoria (Strict Provenance, Miri Tree Borrows), fronteras FFI, criptografía post-cuántica (`aws-lc-rs`, deprecación de `ring`), programación defensiva en Rust seguro, integridad financiera/SQL, defensa de cadena de suministro en 6 capas y Safety-Critical Rust.

---

## 1. `unsafe` Rust y Modelos de Memoria

- **Política por defecto:** `#![forbid(unsafe_code)]` / `unsafe_code = "forbid"` en `[workspace.lints.rust]`. Solo levantar puntualmente cuando sea estrictamente necesario y tras documentar alternativas seguras descartadas.
- **Aislamiento, 3 Justificaciones y Taxonomía de Reglas `unsafe` (`M-UNSAFE`, `M-UNSAFE-IMPLIES-UB`, `M-UNSOUND`):**
  - Solo 3 justificaciones válidas: (1) FFI, (2) rendimiento en ruta caliente probado con profiler, (3) primitiva inexpresable de forma segura. Nunca usar `unsafe` para silenciar al borrow checker.
  - Encapsular bloques `unsafe` mínimos detrás de abstracciones 100% *sound* (unidad de soundness = módulo con campos privados). Poner validaciones en código seguro *fuera* del bloque `unsafe` usando `assert!` (nunca `debug_assert!` para invariantes de seguridad).
  - **Supuesto adversarial:** Dentro de código `unsafe`, asumir que closures del usuario entran en pánico, `Deref` miente, `Clone` entra en pánico y `Drop` corre inesperadamente.
  - Comentario `// SAFETY:` obligatorio en **todo** bloque `unsafe` (exigido por `clippy::undocumented_unsafe_blocks = "deny"` + `multiple_unsafe_ops_per_block = "deny"`) y sección `# Safety` en toda `pub unsafe fn` (`missing_safety_doc = "deny"`).
  - **Punteros crudos, Unions e I/O Safety:** Preferir `NonNull<T>` sobre `*mut T`, `ptr::cast()` sobre `as`, `ptr::addr_of!(p.b).read_unaligned()` para campos `#[repr(packed)]`, `PhantomData<T>` para varianza/propiedad, nunca castear `*const` a `*mut` ni retornar `&mut` desde `&` (`mut_from_ref`). Evitar `union` salvo interop C. Usar `OwnedFd`/`BorrowedFd` para I/O safety.
  - **Patrones de alto escrutinio:** `transmute` (prohibido para int→enum o extensión de lifetimes; requiere 2 revisores + Miri), `unsafe impl Send/Sync`, `static mut`, `set_len`, `from_raw_parts`, `assume_init`.
  - **Auditoría estática/dinámica avanzada (`os-checker`):** Complementar Miri con `rudra` (memory safety), `lockbud` (deadlocks), `atomvchecker` (atomicidad) y `cargo-geiger` (métrica de superficie `unsafe`). Priorización: Crítico (`Miri`, `Rudra`, `Audit`) → Alto (`Lockbud(Probably)`, SemVer) → Medio (`Lockbud(Possibly)`, `Atomvchecker`) → Bajo (`Geiger`, `Outdated`).
- **Strict Provenance (RFC #3559, Rust 1.84+):** Prohibido `ptr as usize as *const T`. Usar `ptr::addr()`, `ptr::with_addr()`, `ptr::map_addr()` (incluyendo **pointer tagging**), `ptr::without_provenance()`/`without_provenance_mut()`. Reservar `expose_provenance`/`with_exposed_provenance` (`const fn` desde 1.91) **únicamente** para MMIO/direcciones físicas fijas o FFI opaco.
- **No-Unleaking de `Box::leak` (Rust 1.99+):** Usar `Box::leak` únicamente para memoria genuinamente permanente hasta fin del proceso; prohibido recuperar/liberar punteros de `Box::leak`. Para propiedad transferida a punteros crudos o FFI, usar **`Box::into_non_null` / `Box::from_non_null`** (1.99+) o `Box::into_raw` / `Box::from_raw`.
- **Modelos de Aliasing en Miri:** Probar crates críticos bajo **Stacked Borrows** y **Tree Borrows** (`MIRIFLAGS="-Zmiri-tree-borrows -Zmiri-strict-provenance -Zmiri-symbolic-alignment-check" cargo +nightly miri test`).
- **Buffers binarios y memoria sin inicializar:**
  - Prohibido usar `std::mem::transmute` sin `#[repr(C)]` (layout por defecto indefinido = UB). Preferir **`zerocopy`** (`FromZeros`, `FromBytes`, `IntoBytes`, `KnownLayout`, `Immutable`, `Unaligned`) o **`bytemuck`**.
  - Usar `MaybeUninit<T>` con los métodos de slice estabilizados en Rust 1.93 (`assume_init_ref`, `assume_init_mut`, `assume_init_drop`, `write_copy_of_slice`, `write_clone_of_slice`).
  - Reconstruir `String::from_raw_parts` exige envolver el original en `mem::ManuallyDrop::new` para evitar double-free.
  - Nunca conjurar testigos de capacidad ZST (ej. `Python<'py>` en PyO3; prohibido explícitamente en Rust 1.100).
- **Ensamblador inline (`std::arch::asm!`):** Siempre `unsafe`; especificar `in(reg)`, `out(reg)`, `inout(reg)` explícitamente.

---

## 2. Fronteras FFI (Foreign Function Interface)

- **Separación de capas (`M-FFI-TRANSLATES`, `M-ISOLATE-DLL-STATE`):** La lógica de negocio vive en crates Rust puros; la capa FFI únicamente traduce tipos, valida entradas y aísla estado global/thread-locals/`TypeId` entre DLLs.
- **Pánicos y ABI en Edition 2024 / Rust 1.100:** Nunca hacer unwind a través de `extern "C"` (aborta el proceso desde Rust 1.81); envolver con `std::panic::catch_unwind` traduciendo a códigos de error/null, o usar `extern "C-unwind"` si el unwind es intencional. En Edition 2024 son obligatorios (hard-error) `unsafe extern "C" { ... }` (RFC 3484) y los **4 atributos `unsafe`** (RFC 3325): `#[unsafe(no_mangle)]`, `#[unsafe(export_name = "...")]`, `#[unsafe(link_section = "...")]` y `#[unsafe(naked)]`. Rust 1.100 estabiliza `extern "custom"` (debe ser `unsafe`, sin parámetros, retorno `!`, `naked`).
- **Propiedad, Layout y Cadenas C:** Quien aloca debe exportar su `*_free` correspondiente (`Box::into_raw`/`Box::from_raw`, nunca punteros al stack); `#[repr(C)]` en structs, `#[repr(transparent)]` en handles opacos (en lugar de `c_void`); prefijar símbolos exportados (`mylib_client_new`); validar discriminantes de enums externos con `TryFrom` (nunca `transmute`); mantener vivo el `CString` antes de llamar `.as_ptr()`; nunca pasar trait objects ni `String` directamente a C.
- **Crates `-sys` y Puentes:** Un crate `*-sys` solo expone declaraciones crudas + linking (wrapper seguro en crate hermano). Compilar C con `cc` en `build.rs`, verificar hashes de fuentes vendoreadas, pre-generar `bindgen` con `--allowlist-*` y verificar deriva en CI; soportar estático por defecto + `libloading` opcional. Puentes: `bindgen`/`cbindgen` (C), **`cxx`** / `autocxx` (C++), **`PyO3`** (Python), **`napi-rs`** (Node/Deno/Bun), **`UniFFI`** / **`Diplomat`** (multi-lenguaje).

---

## 3. Criptografía Moderna y Transición Post-Cuántica (PQC)

- **Cambio crítico (Dic 2026):** **`rustls 0.23.48`** impone preferencia estricta por intercambio de claves PQC y **depreca oficialmente `ring`** (sin soporte PQC). `ureq 3.6.0`, `hyper-rustls` y `reqwest 0.13` usan **`aws-lc-rs`** con PQC habilitado por defecto.
- **Auditoría de `ring` y Compilación de `aws-lc-rs`:** Ejecutar `cargo tree --workspace --prefix none -f "{p} {f}" | grep -E '^ring v'`. Migrar a **`aws-lc-rs`** (`X25519MLKEM768` PQC): en modo **non-FIPS** (default) **no requiere CMake ni Go** (solo compilador C/C++ y NASM/`prebuilt-nasm` en Windows x64); el feature `fips` sí requiere CMake + Go (+ Ninja/LLVM en Windows). Alternativas: `RustCrypto` (`ml-kem`, `ml-dsa`, `slh-dsa`) o `rustls-graviola`. Vigilar `quinn` (`rustls-aws-lc-rs`), `rcgen` (`aws_lc_rs`) y `sqlx 0.9.1` (`tls-rustls-aws-lc-rs-native-roots`).
- **Bloqueos obligatorios en `deny.toml`:** Denegar `async-std` (`RUSTSEC-2025-0052`), `rust-crypto` (`RUSTSEC-2016-0005`/`2022-0011`), `rustls-pemfile` (`RUSTSEC-2025-0134`), `chrono` directo (`RUSTSEC-2026-0543`), `rand < 0.10.1` (`RUSTSEC-2026-0097`) y `jemallocator` histórico.
- **Higiene de secretos y contraseñas:**
  - Aleatoriedad criptográfica: `OsRng`.
  - Hashing de contraseñas: **`argon2`** (formato PHC; ej. memoria=19MB, iteraciones=2) o `bcrypt`, nunca texto plano.
  - Secretos en memoria: **`secrecy::SecretBox<T>`** (redacta `Debug`), **`zeroize`** (`Zeroize`/`ZeroizeOnDrop` — nota: best-effort, copias previas en stack pueden persistir) y comparación en tiempo constante con **`subtle`**.
  - Nunca hardcodear secretos ni registrarlos en logs o mensajes de error; cargar vía variables de entorno o secret manager.

---

## 4. Programación Defensiva en Rust Seguro

- **Asimetría de Overflow Entero:** `+`, `-`, `*` entran en pánico en `debug` pero **hacen wrap silencioso en `--release`**. Usar `checked_*`, `saturating_*`, `wrapping_*`, `overflowing_*`, reemplazar casts `as` truncantes por `TryFrom`/`TryInto` y activar `overflow-checks = true` en `[profile.release]` cuando la seguridad prime sobre unos pocos % de CPU.
- **Deserialización `serde` (CWE-502):**
  - Imponer límites estrictos de tamaño de body antes de parsear.
  - Nunca habilitar `unbounded_depth` en `serde_json`.
  - Usar `#[serde(deny_unknown_fields)]` en DTOs de frontera (incompatible con `flatten`).
  - Fijar límites explícitos de longitud en formatos binarios con prefijo (`bincode`, `postcard`, MessagePack) y evitar `#[typetag]` sobre input no confiable.
  - Patrón obligatorio: deserializar a DTO crudo → validar invariantes de dominio con `TryFrom`.
- **Fronteras OS y Web:**
  - Path traversal: rechazar `..` y rutas absolutas validando con `canonicalize()` + `starts_with()`.
  - Subprocesos: invocar siempre con `Command::arg()`, nunca interpolación de strings de shell.
  - **Transporte, Auth y Políticas (JWT / API Keys / XACML):** TLS con validación de certificados, CORS restrictivo (nunca `allow_origin("*")` con `supports_credentials`). JWT con `jsonwebtoken` prefiriendo **`EdDSA` (Ed25519)** por defecto, `exp` + `validate_exp = true`, almacenado en cookies `HttpOnly; Secure; SameSite=Strict` (nunca `localStorage`). API Keys estructuradas `{prefix}_{key_id}_{signature}` con scopes, expiración y revocación; sesiones concurrentes acotadas en Redis. Para autorización compleja, motor PDP estilo XACML/RBAC (`Permit`/`Deny`/`NotApplicable`/`Indeterminate`, algoritmos `DenyOverrides`/`PermitOverrides`/`FirstApplicable`, caché con TTL).
- **SQL e Integridad Financiera:**
  - **SQL Injection:** Usar siempre queries parametrizadas (`sqlx::query!` / `sqlx::query_as!` o `.bind()`). Nunca `format!()` con input de usuario; sanitizar `LIKE`.
  - **Dinero:** **Jamás `f32`/`f64`** (`0.1 + 0.2 != 0.3`). Usar **`rust_decimal::Decimal`** o `i64` en centavos; columnas DB `NUMERIC` o `BIGINT`. Redondeo explícito, operaciones idempotentes, bloqueo optimista (`WHERE id = $1 AND version = $2` incrementando `version`), transacciones explícitas (`pool.begin().await?`) y logs de auditoría append-only inmutables.

---

## 5. Defensa de Cadena de Suministro (6 Capas) y Safety-Critical

1. **Trusted Publishing (OIDC, RFC #3691):** Publicar desde GitHub Actions / GitLab en modo *Trusted Publishing Only* (desactivar tokens API estáticos de 90 días).
2. **Cooldown nativo (`min-publish-age`):** Disponible en Cargo 1.100.0 contra troyanos recién publicados (ojo: `cargo install` lo ignora → fijar versiones exactas `cargo install foo@1.2.3`).
3. **Bloqueo, Políticas (`deny.toml`) y Decisiones:** Commitear `Cargo.lock` en binarios (opcional en libs), compilar con `--locked`, ejecutar **`cargo-deny`** (`advisories`, `bans`, `licenses`, `sources` — no duplicar con `cargo-audit` si `cargo-deny` ya cubre advisories). Starter `deny.toml`: `yanked = "deny"`, `wildcards = "deny"`, `unknown-registry = "deny"`, `unknown-git = "deny"`, `multiple-versions = "warn"` (reducir antes de pasar a `deny`). Usar rangos caret (`"1.4"`), nunca exact-pin (`=x.y.z`) en librerías salvo proc-macros hermanas; licencia dual estándar `MIT OR Apache-2.0`. Todo hallazgo termina en decisión trazable: actualizar, reemplazar, vendorear, `[patch.crates-io]` (nota: invisible para consumidores downstream de librerías) o aceptar con razón y fecha de expiración.
4. **Revisión humana proactiva (`cargo-vet`):** Priorizar crates con `build.rs`, proc-macros, `unsafe` o exposición a input no confiable; importar auditorías delta de Mozilla/Google/Bytecode Alliance.
5. **Sandboxing de Build en CI:** `build.rs` y proc-macros ejecutan código arbitrario al compilar → ejecutar builds CI sin red saliente y **nunca exponer secretos en jobs que escriben a cachés compartidas de PR** (lección de la fuga de Miri en GitHub Actions, sept 2026).
6. **SBOM y Builds Reproducibles:** **`cargo-cyclonedx`** (ECMA-424), **`cargo-auditable`** (embebe grafo de deps comprimido en el binario), `SOURCE_DATE_EPOCH` y `--remap-path-prefix`.
- **Safety-Critical Rust:** Despliegues certificados en IEC 61508 SIL 2 e IEC 62304 Class B; Ferrocene Language Specification (FLS) donada al Rust Project; Safety-Critical Rust Consortium (MISRA / ISO 26262). Para ASIL B+: internalizar/aislar deps frente a deriva MSRV, medir cobertura MC/DC y evitar runtimes async complejos hasta su cualificación.
