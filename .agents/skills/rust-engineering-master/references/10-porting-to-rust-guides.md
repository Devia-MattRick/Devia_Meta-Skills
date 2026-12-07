# 10. Porting to Rust Guides (15 Lenguajes: Full-Module & Hot-Path Surgical)

> **Dominio SSOT:** Dos paradigmas complementarios de migración a Rust preservando comportamiento: (1) **Porting Completo de Módulos/Servicios** (5 Fases, 3 End States, Parity Contract, `PORTING.md`, tests 1-a-1 primero; de `rewrite-rs/skills` y `BeautifulRust/rust-port`) y (2) **Porting Quirúrgico de Hot-Paths** (`fast-anything`: perfilar, grabar 500 llamadas reales + holdout 1-de-5, portar solo el 5% lento a Rust y verificar equivalencia diferencial reversible en **15 lenguajes**).

---

## 1. Espina Dorsal del Porting Completo (5 Fases y 3 End States)

- **Regla de Oro:** El port es un movimiento **estrictamente preservador de comportamiento** (*behaviour-preserving*). Correcciones de bugs o mejoras de diseño van a una lista de seguimiento **después** de probar paridad. **Portar los tests primero** (1 test Rust por cada test original con nombre mapeable) antes de escribir la implementación.
- **No reimplementar el runtime del lenguaje origen:** Usar `str::lines`, `str::trim`, `str::parse` y métodos `char` de `std` en lugar de clonar `splitlines`/`strip`/`strtol` del lenguaje origen; documentar divergencias en entradas exóticas en `PORTING.md` en lugar de añadir shims innecesarios. No inflar la API con builders o `Extend` si los llamadores originales no los necesitan.
- **Definir el End State antes de cortar la costura (*seam*):**
  - **End State A — Reemplazo Standalone:** Sin bindings; el código fuente original se elimina al finalizar.
  - **End State B — Core Rust + Bindings Permanentes:** Producto con API pública, SemVer y wheels/prebuilds multiplataforma.
  - **End State C — Bindings como Andamiaje Temporal:** Usados para migración incremental y eliminados en la Fase 5.
- **Las 5 Fases Obligatorias:**
  1. **Inventario y Costura (*Seam*):** Mapear módulos, dependencias y frontera de integración.
  2. **Caracterización del Comportamiento Actual:** Capturar tests y corpus (incluyendo *quirks* y bugs existentes que formen parte del contrato).
  3. **Port Leaf-First:** Migrar desde módulos hoja hacia arriba (1 módulo por sesión, ambos lados en verde).
  4. **Ejecución Dual (Testing Diferencial):** Correr implementación origen y Rust lado a lado; triar toda diferencia y documentar normalizaciones (orden de mapas, tolerancia float, `\n`).
  5. **Corte y Eliminación:** Conmutar tráfico/llamadores, eliminar código fuente original y andamiaje temporal.
- **Proporcionalidad y Anti-Patrones:** Nunca transliterar ni portar abstracciones del lenguaje origen (`throw_if_null`, traits con 1 sola implementación). Referencia de tamaño (sin tests ni docs): `~1x` para C/C++, `~2–3x` para Python/JS/TS.
- **Entregable `PORTING.md`:** Tabla de correspondencia API y tests, divergencias intencionales, *quirks* conservados, lista de seguimiento y evidencia de verificación con denominador del corpus.

---

## 2. Playbooks por Lenguaje Origen (Trampas y Costuras)

### 2.1 Desde C
- **End State típico:** C o B.
- **Trampas y traducciones:** Recuperar propiedad oculta (`Box`/`&`), lifetimes, nulabilidad (`Option<&T>`), longitud (`&[T]`) y codificación (`CStr`/`&str`/`&[u8]`). **Mayor ganancia:** `tag + union` → `enum`. `0`/`-1` + out-param + `errno` → `Result<T, E>`. `goto cleanup` → `?` + `Drop`. Rediseñar `setjmp`/`longjmp`.
- **Pre-requisito:** Ejecutar ASan + UBSan sobre el código C original primero (**el UB no es contrato**).
- **Costura:** `bindgen` hacia adentro (envolver de inmediato en capa segura), `cbindgen` hacia afuera (`staticlib`/`cdylib` en Make/CMake).

### 2.2 Desde C++
- **End State típico:** C.
- **Trampas:** UB haciendo trabajo útil, `std::move` en C++ deja objeto válido vs movimiento bitwise en Rust, conversiones implícitas, invalidación de iteradores, excepciones invisibles (`noexcept` vs `Result`).
- **Mapeo RAII:** `unique_ptr` → `Box`, `shared_ptr` → `Arc`/`Rc` (solo si realmente se comparte), `std::variant` → `enum`.
- **Pre-requisito y Costura:** Correr ASan + UBSan + TSan primero. Costura con **`cxx`** (por defecto) o shim `extern "C"`.

### 2.3 Desde Go
- **End State típico:** A (strangler por proceso/HTTP/gRPC; evitar `cgo` por sobrecosto y ruptura de `CGO_ENABLED=0`).
- **Trampas:** Wraparound silencioso de enteros, valores cero (`Default` vs constructor validador), distinción de `nil` (puntero, slice nil, map nil, interfaz nil tipada), aliasing de slices, `encoding/json` slice `nil` (`null`) vs vacío (`[]`), sentinels `errors.Is`.
- **Concurrencia:** `go f()` → `tokio::spawn` (I/O) o `std::thread` (CPU); `context.Context` → `CancellationToken` + `timeout` + parámetros explícitos.

### 2.4 Desde Java
- **End State típico:** A (costura de proceso; JNI es costoso y puede tumbar la JVM).
- **Trampas:** Wraparound silencioso de enteros, indexación UTF-16 en `String` (emojis/CJK), `null` ubicuo, `equals`/`hashCode` manuales parciales, excepciones unchecked capturadas.
- **Mapeo:** Herencia → `enum` (cerrada) o composición + trait (abierta). Eliminar contenedores DI (Spring) → construcción explícita de `App` en `main`. `BigDecimal` → `rust_decimal`; `LinkedHashMap` → `IndexMap`; parallel streams → `rayon`.

### 2.5 Desde Python
- **End State típico:** A (proceso) o B/C (**`PyO3` + `maturin` + `abi3` wheels**).
- **Trampas:** Enteros de precisión arbitraria (`>2^63` → `i128`/`num-bigint`), división/módulo piso (`//`, `%` → `div_euclid`/`rem_euclid`), indexación por code-point vs bytes UTF-8, *truthiness*, excepciones invisibles, `NaN`/`Infinity` en JSON.
- **Mapeo y Rendimiento FFI:** `dict` de claves fijas → `struct` (ordenado → `IndexMap`/`BTreeMap`); `Decimal` → `rust_decimal`. Liberar el GIL (`Python::allow_threads`), **portar el bucle completo y no el cuerpo del bucle**, usar protocolo de buffer zero-copy.

### 2.6 Desde TypeScript / JavaScript
- **End State típico:** A (proceso) o B/C (**`napi-rs`** para Node/Deno/Bun; **`wasm-bindgen`/`wasm-pack`** para navegador/edge).
- **Trampas:** Todo `number` es `f64` (pérdida de precisión `>2^53`, bitwise `| 0` trunca a `i32`), `undefined` vs `null`, `Array.sort` por defecto es lexicográfico UTF-16, lookaround/backreferences de `RegExp` no soportados por el crate `regex`, `throw` acepta cualquier valor, `Promise` eager vs `Future` lazy. Uniones discriminadas → `enum`.

---

## 3. Porting Quirúrgico de Hot-Paths (`fast-anything` — 15 Lenguajes)

> **Principio:** *"Don't rewrite it in Rust. Rewrite the 5% that's slow."* En lugar de reescribir una app completa, perfilar una carga representativa, portar únicamente las funciones puras/deterministas más calientes (`>2%` self-time) y probar equivalencia bit-a-bit en llamadas reales grabadas de forma reversible.

### 3.1 Bucle Operativo (CLI & MCP Tools)
Herramientas MCP equivalentes: `fast_scan`, `fast_port`, `fast_verify`, `fast_enable`, `fast_bench`, `fast_report`, `fast_languages`, `fast_doctor`.
1. **Scan (`fast-anything scan -- <cmd>`):** Perfilar con una carga representativa (no la suite de tests; `--duration 30` para servidores/GUIs, `--calibrate` para overhead del profiler, `--explain` para dry-run, `--keep-failed` en Python). **Omitir toda función `<2%` del tiempo total** y las marcadas `"time is in callees/I/O"` (DB, red o librerías externas no se aceleran portando el wrapper).
2. **Port (`fast-anything port <id>`):** Re-ejecuta la app, graba hasta **500 llamadas reales** + casos borde derivados (`NaN`, `±∞`, `-0.0`, vacíos, no-ASCII, entradas grandes), reservando **1 de cada 5 llamadas como holdout oculto** al agente para evitar sobreajuste, y crea `.fast/ports/<id>/` con `TASK.md` y stub (`src/lib.rs` en Python/JS/TS; `src/port.rs` en el resto). *Seguridad:* si la carga real tiene datos sensibles, grabar con datos sintéticos o sanitizados.
3. **Implementar en Rust:**
   - **Portar el bucle más externo posible** para cruzar la frontera FFI una sola vez (y paralelizar con `available_parallelism` cuando aplique).
   - **Semántica exacta de strings por lenguaje origen:**
     - Unicode code points (`.chars()`): Python, Ruby, PHP, Go, R, C/C++.
     - **Unidades UTF-16 (`encode_utf16()`):** JavaScript/TypeScript, Java, Kotlin, C#, PowerShell.
     - **Grafemas (*grapheme clusters*):** Swift.
   - Preservar rangos enteros, orden de operaciones flotantes y casos de error; usar fast-paths ASCII, `with_capacity`, préstamos y validar con `cargo check`. **Nunca** editar la función original manualmente ni alterar las grabaciones.
4. **Verify (`fast-anything verify <id>`):** Compila en `--release` y reproduce todas las llamadas grabadas + holdout + edge cases. Si falla o es más lento por llamada, permanece desactivado.
5. **Enable, Bench & CI Check:** `fast-anything enable <id>`, `fast-anything bench` (con control de ruido A/A), `fast-anything report` (Markdown + tarjeta SVG para PR). En CI: `fast-anything check --runs 5 --max-slowdown 3` (re-compila, re-verifica y compara contra banda de ruido A/A). Rollback instantáneo: `fast-anything disable <id>` o variable de entorno `FAST_ANYTHING_DISABLE=1`.

### 3.2 Matriz de Costuras FFI para 15 Lenguajes (`fast-anything`)
| Lenguaje | Comando Típico | Puente / Costura FFI hacia Rust |
| :--- | :--- | :--- |
| **Python 3.10+** | `python app.py` | Módulo de extensión nativo **PyO3** |
| **JS / TypeScript** | `node 22+`, `bun`, `deno run -A` | Addon nativo **napi-rs** |
| **Ruby 3.3+** | `ruby app.rb` | C ABI (`cdylib` `fa_call` JSON) vía **Fiddle** |
| **Java 22+ / Kotlin JVM** | `java`, Maven, Gradle | C ABI vía **FFM API** (Foreign Function & Memory) |
| **Go 1.22+** | `go run .` | C ABI (`cgo`, o `syscall` en Windows) |
| **PHP 8.1+** | `php app.php` | C ABI vía extensión **FFI** |
| **C / C++** | `gcc`, `clang`, `icx`/`icpx` | C ABI tipado directo |
| **CUDA (Host & Device)** | `nvcc -O2 -std=c++17 app.cu` | Host: C ABI para funciones deterministas. Device (experimental): `fast-anything cuda-device` compila Rust `no_std` a target `nvptx64-nvidia-cuda` enlazado en wrapper CUDA; perfilado GPU con `cuda-trace` (**Nsight Systems** / **Nsight Compute**). |
| **Swift 6+** | `swift run -c release`, `xcodebuild` | C ABI vía librería dinámica cargada (misma arch + firma dev) |
| **C# / .NET 8+** | `dotnet run -c Release` | C ABI vía **P/Invoke** |
| **R 4.0+** | `Rscript app.R` | C ABI vía `.C()` |
| **PowerShell 5.1 / 7+** | `pwsh` / `powershell -File` | C ABI vía puente C# compilado |
| **Android (ART)** | `fast-anything scan --android <pkg>` | **Solo ranking** en dispositivo vía `simpleperf` sobre `adb` (`import gfxinfo`/`perfetto`/`simpleperf`). No portar ni comparar tiempos ART con host. |

### 3.3 Matriz Cuantitativa: Porting Quirúrgico vs Reescritura Completa (5 Fases)
| Dimensión | Elegir Porting Quirúrgico (`cdylib` / `PyO3` / `napi-rs` / Panama FFM) | Elegir Reescritura Completa (5 Fases) |
| :--- | :--- | :--- |
| **Perfil CPU** | ≤ 5–10% del código concentra ≥ 60% del tiempo CPU (`>2%` self-time acotado). | Costo distribuido, presión GC o latencia de cola `p99`. |
| **Ratio Cómputo / FFI** | Trabajo útil **≥ 10×** costo del cruce (puente **< 15%** del tiempo total); admite *batching* o *zero-copy* (`PyBuffer`, `MemorySegment`, `Uint8Array`). | Millones de micro-llamadas no agrupables (~50 µs marshaling en Python) o callbacks `C → Host` (100–200 ns en Go). |
| **Host y Build** | Python (`PyO3`), Node (`napi-rs`), Java 22+/25 LTS (**Panama FFM** con `Arena`/`MemorySegment`/`critical`). | **Go** con alto fan-out (>16 cores, `cgo` 23–44 ns en Go 1.26) o compilación cruzada sin C toolchain; Java `< 22` atado a JNI. |
| **Texto y Memoria** | Frontera binaria (`&[u8]`, structs POD) o bloques grandes amortizados. | Manipulación grano-fino de miles de strings UTF-16 ↔ UTF-8 con indexación por code units/grafemas. |
