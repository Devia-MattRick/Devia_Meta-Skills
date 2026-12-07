# 02. Ownership, Lifetimes, Type-Driven Design & Idiomatic Rust

> **Dominio SSOT:** Mecánicas de memoria (ownership, borrowing, NLL, reborrowing, lifetimes, HRTB), diseño guiado por tipos (Newtype, Typestate, Zero-Copy), generics/traits/closures/iteradores, matriz de mutabilidad interior, Rust API Guidelines (`C-*`), Microsoft Pragmatic Rust Guidelines (`M-*`), colecciones, conversiones, documentación ejecutable y SemVer.

---

## 1. Ownership, Borrowing, NLL y Combate al Compilador

- **Regla de Oro de Propiedad y Test de una Frase para `.clone()`:** Preferir siempre préstamo (`&T`, `&str`, `&[T]`, `Option<&T>` sobre `&Option<T>`) sobre `.clone()`. Todo `.clone()` debe poder explicarse en una frase que **no** sea *"el borrow checker se quejó"*. Excepción legítima: handles `Arc<Inner>` baratos (`ApiClient`, `reqwest::Client`), snapshots inmutables o cachés. Si una función necesita propiedad, recibir `T` por valor para que decida el llamador; diferir `.clone()` al último momento posible y usar `.cloned()`/`.copied()` o `clone_from()` para reutilizar buffers.
- **Escalera de Punteros y Test de 4 Preguntas para `Rc<RefCell<T>>`:** `&T`/`&mut T` → `Box<T>` → `Rc<T>` (`Weak<T>` para romper ciclos, `Rc::make_mut` para COW) → `Arc<T>` → `Cell`/`RefCell` → `Mutex`/`RwLock`. Antes de usar `Rc<RefCell<T>>`, responder Sí/Sí/Sí/No a: ¿múltiples dueños?, ¿lifetimes independientes?, ¿mutabilidad interior estrictamente necesaria?, ¿serviría un arena `Vec` con índices + generación?
- **Regla de Escalación de 3 Strikes:** Si corregir un error del borrow checker falla 3 veces en Capa 1 (sintaxis), escalar a Capa 2/3 (diseño de dominio): Entidad → propiedad única; Value Object → `Copy`/`Clone`/Newtype; Datos de auditoría compartidos → `Arc<T>`; Aggregate Root → el padre posee a los hijos.
- **Trampa de Stack en `Box::new([0u8; 65536])`:** Aloca primero en el stack antes de mover al heap (riesgo de stack overflow). Usar `vec![0u8; 65536].into_boxed_slice()` para buffers grandes.
- **Aliasing XOR Mutability:** En cualquier instante existen múltiples `&T` **o** una única `&mut T`, nunca ambas. No se puede prestar como `&mut` una variable inmutable; sí se puede prestar como `&` una variable `mut`.
- **NLL (Non-Lexical Lifetimes):** El tiempo de vida de un préstamo termina en su **último uso**, no al cierre de la llave léxica `{}`.
- **Reborrowing:** Desde `r: &mut T` se puede re-prestar temporalmente `let rr: &T = &*r;` o `let r2 = &mut *r;`. Cuando termina el último uso del reborrow, `r` vuelve a ser utilizable (sin intercalar usos de `r` y `r2`).
- **Partial Move:** Al desestructurar (`let Person { name, ref age } = person;`) o mover un campo (`let _s = t.0;`), el padre completo queda inutilizable, pero los campos no movidos (`person.age`, `t.1`) siguen siendo válidos.
- **Resolución de conflictos con el Borrow Checker (sin `.clone()` reflexivo):**
  - *Problema clásico:* `for i in self.list.iter() { self.do_something(*i); }` falla porque `&mut self` presta toda la estructura mientras `self.list` está prestado inmutablemente.
  - *Soluciones idiomáticas:*
    1. **Split borrows:** Pasar `&mut self.campo_a` a una función libre o asociada en lugar de `&mut self`.
    2. **Ámbitos léxicos estrechos (`{}`):** Liberar el préstamo inmutable antes de mutar.
    3. **`std::mem::take` / `std::mem::replace`:** Extraer propiedad dejando un valor por defecto sin clonar.
    4. **Índices en `Vec` / Arenas:** Para grafos o estructuras con referencias cruzadas.
    5. **`Cow<'a, T>`:** Propiedad condicional en rutas calientes (evita asignaciones si no hay mutación).
  - Si `.clone()` es estrictamente necesario (ej. caché o acceso concurrente), documentar la justificación.

---

## 2. Lifetimes (`'a`, `'static`, Elision, HRTB)

- **Principios:** Toda referencia devuelta debe ligarse al lifetime de una referencia de entrada o a `'static`. Nunca devolver referencias a datos locales (devolver `String` propio o `&'static str`). Usar elisión de lifetimes siempre que sea posible; declarar lifetimes explícitos solo cuando el diseño de API lo exija.
- **Structs y Enums con referencias:** Deben declarar parámetros de lifetime (`struct Excerpt<'a> { part: &'a str }`). En bloques `impl` donde no se usa el nombre, emplear lifetime anónimo (`impl Reader for BufReader<'_>`).
- **Distinción Crítica: `&'static T` vs `T: 'static`:**
  - `&'static T`: Los datos viven durante todo el programa (literales, `static`).
  - `T: 'static`: El tipo `T` **no contiene referencias no-`'static`**. Todo tipo propietario (`i32`, `String`, `Vec<u8>`) satisface `T: 'static` aunque se libere pronto. Pasar `&local` a `fn f<T: 'static>(x: T)` falla, pero pasarlo a `fn f<T: 'static>(x: &T)` tiene éxito.
- **Bounds y Coerción:** `'a: 'b` significa que `'a` sobrevive a `'b`. `'static` puede coercionar a cualquier `'a` más corto, nunca al revés.
- **HRTB (`for<'a>`):** Obligatorio cuando un cierre o trait bound debe operar sobre *cualquier* lifetime creado dentro de la función invocada (`where F: for<'a> Fn(&'a i32)`).
- **Trampa `&'a mut Self<'a>`:** Nunca escribir `fn get_interface(&'a mut self)` sobre `struct List<'a>`; eso bloquea `self` de forma mutable durante todo `'a`. Usar siempre un lifetime de préstamo distinto: `pub fn get_interface<'b>(&'b mut self) -> Interface<'b, 'a>`.

---

## 3. Diseño Guiado por Tipos (Type-Driven Design) y Zero-Copy

- **Hacer irrepresentables los estados inválidos:** Prohibido usar APIs *stringly-typed* (`&str`) o flags `bool` ambiguos para estados mutuamente excluyentes; modelar con `enum` y pattern matching exhaustivo (evitar `_` en enums críticos).
- **Newtype Pattern (`M-STRONG-TYPES`, `M-STRONG-TYPES-GUARD`, `M-DONT-LEAK-TYPES`):**
  - Struct tupla con campo privado único (`pub struct Email(String);`), costo cero en runtime.
  - Previene mezclas de IDs/unidades (`Years(i64)` vs `Days(i64)`), oculta tipos de crates de terceros en la API pública, valida invariantes una única vez en la frontera vía `TryFrom` y permite superar la **Orphan Rule** (implementar un trait externo sobre un tipo externo envuelto).
  - *Nota:* `type Alias = T;` no crea un tipo distinto.
- **Typestate Pattern:** Marcadores de estado ZST + `PhantomData<State>` (`Order<Created>` → `Order<Paid>`) consumiendo `self` por valor en cada transición.
  - *Cuándo usar Typestate:* Transiciones críticas conocidas estáticamente en tiempo de compilación.
  - *Cuándo usar `enum`:* Estados dinámicos (DB/red), colecciones heterogéneas o serialización directa.
- **Interfaces Zero-Copy (`M-IMPL-ASREF`, `M-IMPL-RANGEBOUNDS`):** Aceptar `&str`, `&[T]`, `&Path`, `impl AsRef<Path>`, `impl RangeBounds<usize>`. Usar `Pin` solo para estructuras autorreferenciales inevitables.
- **DSTs (`?Sized`):** `str`, `[T]` y `dyn Trait` no tienen tamaño conocido en compilación; viven detrás de punteros anchos (*fat pointers*, 2 `usize` = 16 bytes en 64-bit: puntero + longitud o vtable).

---

## 4. Generics, Const Generics, Traits, Closures e Iteradores

- **Generics y Const Generics:** Despacho estático de costo cero por monomorfización. Sintaxis turbofish `func::<T>()`. Const generics `<T, const N: usize>` eliminan bounds checks en tiempo de compilación (ej. `MinSlice<T, N>`).
- **Traits y Trait Objects (`dyn Trait`):**
  - `impl Trait` en retorno solo puede devolver **un único tipo concreto**; usar `Box<dyn Trait>` para retornos o colecciones heterogéneas (`Vec<Box<dyn Trait>>`). Regla: *"estático donde puedas, dinámico donde debas"*; preferir `&dyn Trait` sobre `Box<dyn Trait>` cuando no se requiere propiedad.
  - **Object Safety (dyn compatibility, más estricta en 1.100):** Un trait es dyn-compatible si sus métodos no retornan `Self` ni tienen parámetros de tipo genérico (o están acotados con `where Self: Sized`).
  - **GAT + Object Safety (Adaptador en Capas):** Los traits con GATs (`type Row<'a>`) no son dyn-compatibles. Separar `InternalRepo` (con GAT) + `PublicRepo: Send + Sync` (retornando DTOs propietarios) unidos por un `impl<T: InternalRepo> PublicRepo for T`.
  - **Trait Upcasting (Rust 1.86+):** Conversión nativa `&dyn SubTrait` → `&dyn SuperTrait` / `&dyn Any`.
  - **Desambiguación:** Sintaxis totalmente cualificada `<Type as Trait>::method(&x)`.
  - **RPITIT y AFIT (`async fn` en traits):** Reemplazan `#[async_trait]`. Hasta estabilizar Return Type Notation (`where T::foo(..): Send`, RFC #3654), usar `#[trait_variant::make(SendMyTrait: Send)]` (nota: no vuelve dyn-compatible al trait; usar adaptador de futuros boxed para `dyn`) o retorno explícito `-> impl Future<Output = T> + Send`.
  - **Cierres asíncronos (1.85+):** Preferir `async || {}` y `AsyncFn*` sobre `Fn() -> impl Future` para capturar referencias sin `'static`. En Rust 1.100+, las capturas disjuntas en `let`/patrones son más precisas.
- **Control de Flujo, Patrones y Tipos Especiales:**
  - Preferir `let Some(x) = expr else { return; };` (1.65+), `matches!`, `std::assert_matches::assert_matches!` (1.96), `if let` chains (1.88) y guardas `if let` en `match` (1.95; no cuentan para exhaustividad).
  - **Tipos Lineales y RAII:** Emular tipos lineales con wrappers no-`Copy`/no-`Clone` y métodos consumidores `commit(self)`/`rollback(self)`, `ManuallyDrop` o `core::mem::DropGuard` (1.100). Nunca hacer `let _ = guard;` (destruye de inmediato); usar `let _guard = ...;`.
  - **Never Type (`!`, Rust 1.100) y `#[repr(transparent)]`:** `!` es estable en toda posición de tipo (`Infallible` es alias de `!`, fallback global a `!`). Desde 1.98, tipos ZST con campos privados o `#[non_exhaustive]` ya no cuentan como triviales en `#[repr(transparent)]`; 1.100 advierte `#[repr]` duplicados.
- **Closures (`Fn` / `FnMut` / `FnOnce`):**
  - El compilador captura variables en el orden menos restrictivo: `&T` → `&mut T` → `T`.
  - El trait implementado depende de **lo que hace el cuerpo** con las capturas, no de `move` (`move || println!("{s}")` sigue siendo `Fn`).
  - Jerarquía `Fn: FnMut: FnOnce`: aceptar `FnOnce` es lo más permisivo para el llamador.
  - Tipos de entrada/salida se infieren en la primera llamada y quedan fijados. Cada cierre tiene un tipo anónimo único (usar `Box<dyn Fn(...)>` para devolver cierres distintos por rama).
- **Iteradores:** Perezosos (*lazy*) por defecto; `into_iter()` consume, `iter()` presta `&T`, `iter_mut()` presta `&mut T`. **Nunca implementar `Copy` e `Iterator` en el mismo tipo** (avanzar una copia no avanza el original). Preferir `.sum()` sobre `.fold()` para sumas numéricas, cadenas de combinadores sobre bucles con índices, y **nunca `.collect()` en un `Vec` intermedio** si basta encadenar. Conservar `for` cuando haya efectos secundarios, `break`/`continue` tempranos o >4–5 adaptadores.
- **Extracción de Funciones (Regla de Tres & Wrong Abstraction):** *"La duplicación es mucho más barata que la abstracción equivocada"* (Sandi Metz). DRY aplica a conocimiento de dominio, no a texto coincidente; nunca unificar llamadores divergentes con parámetros `bool` (usar `enum`). Para deshacer una mala abstracción: re-inline → eliminar ramas muertas → re-evaluar conocimiento compartido real.
- **Idioms y Patrones de Diseño Canónicos (`Rust Design Patterns` / `Effective Rust` / `Google Style`):**
  - **Mutabilidad temporal (*Freeze after setup*):** Construir con `let mut data = ...;` y congelar inmediatamente con `let data = data;` para impedir mutaciones accidentales posteriores.
  - **Despacho dinámico en el stack (Rust 1.79+):** Usar extensión de lifetimes temporales en `if`/`match` para obtener `&mut dyn Trait` sin `Box`: `let r: &mut dyn io::Read = if arg == "-" { &mut io::stdin() } else { &mut fs::File::open(arg)? };`.
  - **Iterar sobre `Option`:** `Option<T>` implementa `IntoIterator` (0 o 1 elemento): usar `vec.extend(opt)`, `iter.chain(opt.iter())` o `std::iter::once(v)`.
  - **Cierres con capturas mixtas:** Re-ligar en un bloque interno antes de `move`: `let job = { let cfg = cfg.clone(); move || run(cfg, data) };`.
  - **Devolver argumento consumido en error (`C-INTERMEDIATE`):** Si una función falible consume propiedad (`T`), devolver el valor dentro del error para permitir reintentos sin clonar (ej. `FromUtf8Error::into_bytes`).
  - **Anti-patrón `Deref` Polymorphism:** Jamás implementar `Deref<Target = Base>` para simular herencia (rompe trait bounds y sorprende a lectores). Usar composición, traits explícitos o crates de delegación (`delegate`, `ambassador`).
  - **Patrones clásicos en Rust:** *Command* (`fn()`, `Fn` o `Box<dyn Command>`), *Visitor* (trait `Visitor<T>` con `visit_*` + helpers `walk_*` para AST heterogéneos), *Fold* (`Folder` trait mapeando árbol→árbol), *Strategy* (generic bound o closure), *RAII Guards* (`Deref` ligado a lifetime del guard).
  - **Contrato de consistencia de traits de orden/igualdad:** Si implementas `Ord` manualmente, **debes** implementar `PartialEq`, `PartialOrd` y `Hash` manualmente sobre los mismos campos; un `PartialEq` derivado junto a un `Ord` manual corrompe silenciosamente `BTreeMap`, `HashMap`, `sort` y `dedup`.
  - **Sin bounds derivables en definiciones de structs (`C-STRUCT-BOUNDS`):** Escribir `#[derive(Clone, Debug)] struct Good<T>`, nunca `struct Bad<T: Clone + Debug>`. Colocar los bounds solo en los bloques `impl` que los necesiten.
  - **Familia completa de accesores (`Google Style`):** `foo()`, `foo_mut()`, `take_foo()`, `set_foo(T)`, `replace_foo(T) -> T`, y accesores por closure `with_foo(|f| ..)` / `with_mut_foo(|f| ..)` para wrappers con mutabilidad interior (`Mutex`/`RefCell`).
  - **Estilo de imports y calificación:** Calificar funciones libres por módulo (`mem::take`, `fs::read`); importar tipos y traits sin calificar (`Regex`, salvo nombres ambiguos como `io::Error`). Importar traits dentro del cuerpo de la función si solo se usan localmente.
  - **Refactorización de código ajeno:** Si el módulo carece de tests, fijar primero el comportamiento actual con tests de caracterización; preservar *quirks* no solicitados y señalarlos en lugar de "arreglarlos" silenciosamente; corregir todos los smells del alcance y documentar antes/después si cambia alguna firma pública.

---

## 5. Matriz de Selección de Mutabilidad Interior

Todas las primitivas de mutabilidad interior se apoyan en `UnsafeCell<T>`:

| Primitiva | `Sync` | Mecanismo | Uso Canónico |
| :--- | :--- | :--- | :--- |
| `Cell<T>` | No | Tiempo de compilación (`Copy`/move) | Contadores/flags locales en un solo hilo. |
| `RefCell<T>` | No | Borrow check en runtime (`try_borrow*` o panic) | Mocks de tests, grafos locales (`Rc<RefCell<T>>` con moderación). |
| `OnceCell<T>` / `LazyCell<T>` | No | Inicialización perezosa 1-hilo | Recursos perezosos sin locks ni atómicos. |
| `OnceLock<T>` / `LazyLock<T>` | Sí | `std`, inicialización única thread-safe | Configuración/recursos globales de solo lectura. |
| `Atomic*` | Sí | Hardware lock-free | Contadores/flags concurrentes (`Ordering` estricto; `update`/`try_update` desde 1.95, `fetch_update` deprecado en 1.99). |
| `std::sync::Mutex<T>` | Sí | Futex Linux (8 bytes), con poisoning | Secciones críticas síncronas cortas (incluso dentro de Tokio). `RwLockWriteGuard::downgrade` atómico desde 1.92. |
| `parking_lot::Mutex<T>` | Sí | 1 byte inline, sin poisoning | Alta contención donde se quiere evitar starvation. |
| `tokio::sync::Mutex<T>` | Sí | Cola justa async, **NO cancel-safe** | Solo recursos I/O mantenidos a través de `.await` (preferir canales/actores). |

---

## 6. Guías de API (`C-*` / `M-*`), Colecciones, Conversiones y SemVer

- **Convenciones de Nombres y API:**
  - `C-CONV`: `as_` (ref→ref barata), `to_` (costosa/asigna), `into_` (consume).
  - `C-GETTER`: Omitir prefijo `get_` en getters simples (`user.name()`); reservar `get_` para búsquedas falibles/indexadas (`map.get(&k)`).
  - `C-CTOR`: Constructor inherente `Foo::new()` incluso si existe `Default`.
  - `C-COMMON-TRAITS`, `M-PUBLIC-DEBUG`, `M-PUBLIC-DISPLAY`: Derivar proactivamente `Debug`, `Clone`, `PartialEq`, `Eq`, `Hash`, `Default` (redactar manualmente secretos en `Debug`).
  - `M-WEASEL-WORDS`: Evitar nombres vacíos (`Manager`, `Factory`); `Drop` gobierna el ciclo de vida.
  - `M-ESSENTIAL-FN-INHERENT`: Exponer funcionalidad nuclear como métodos inherentes y delegar desde traits.
  - `M-PARAMETER-CONSISTENCY`: Argumentos específicos primero, transversales (loggers) al final, cierres siempre al último.
  - `M-DI-HIERARCHY`, `M-SIMPLE-ABSTRACTIONS`, `M-AVOID-WRAPPERS`: Preferir tipos concretos > generics > `dyn Trait`.
  - `M-INIT-BUILDER`, `M-BUILD-RESULT`: ≤2 opciones → métodos inherentes (`new`, `with_a`); ≥3 opciones reutilizables → Borrowing Builder (`&mut self -> &mut Self`, terminal `&self`); transferencia de valores no-`Clone` o typestate en compilación → Consuming Builder (`self -> Self`, o `bon 3.10`). Setters sin prefijo `set_` y validación en `.build() -> Result<Foo, Err>`.
  - **Calidad de funciones y naming:** `<50` líneas, responsabilidad única, `<3` niveles de anidación, sin números mágicos, nombres descriptivos (`PascalCase` tipos, `snake_case` funciones/vars, `SCREAMING_SNAKE_CASE` constantes y `static` **sin prefijo `G_`** ni palabras iniciales de 1 letra, RFC 430).
- **Colecciones y Tipos Básicos:**
  - Pre-asignar siempre cuando se conoce el tamaño (`Vec::with_capacity`, `String::with_capacity`, `HashMap::with_capacity`).
  - `String`/`&str` son UTF-8 válido: nunca indexar por entero (`&s[a..b]` indexa bytes y entra en pánico fuera de límite de carácter); usar `.chars()`/`.char_indices()`. `char` ocupa siempre 4 bytes; `()` ocupa 0 bytes; tuplas derivan `Debug` solo hasta 12 elementos.
  - `HashMap`: Usa SwissTable + `SipHash 1-3` (resistente a HashDoS); claves requieren `Eq + Hash` (no `f32`/`f64`); usar `.get(&k)` (evitar `map[k]`) y Entry API (`entry(k).or_insert_with(...)`).
- **Conversiones:** Implementar `From<T>` (obtiene `Into<U>` gratis), `TryFrom<T>` para conversiones falibles, `Display` (obtiene `ToString` gratis) y `FromStr` para `.parse::<T>()`. Evitar `as` truncantes y `std::mem::transmute` (usar `from_{ne,le,be}_bytes`).
- **Numéricos y Clasificación:** Clasificar como *counted* (unsigned), *measured* (float, comparar con tolerancia / ordenar con `total_cmp`), *identified* (newtype sin aritmética) o *money* (`rust_decimal`/centavos `i64`). Usar `NonZero<T>` (1.79+) e implementaciones `LowerHex`/`UpperHex`/`Octal`/`Binary` en newtypes numéricos.
- **Serde Idiomático (`#[serde(...)]`):**
  - Validar en la frontera con `#[serde(try_from = "RawConfig")]` (el error debe implementar `std::error::Error`).
  - Usar `#[serde(rename_all = "camelCase")]` a nivel de tipo; distinguir `#[serde(default)]` (ausente → default, `null` → error), `Option<T>` (ausente y `null` → `None`) y `#[serde(skip_serializing_if = "Option::is_none")]`.
  - 4 representaciones de enum: Externa (default), Interna (`tag = "type"`, sin newtypes no-struct), Adyacente (`tag` + `content`), Untagged (último recurso, malos errores).
  - En librerías, exponer `serde` como feature opcional (`#[cfg_attr(feature = "serde", derive(Serialize, Deserialize))]`). Probar contra payloads reales de la contraparte, no solo roundtrips propios.
- **Macros (`M-MACRO-LAST-RESORT`):**
  - Escalera: código ordinario (generics+traits) → `macro_rules!` → `build.rs` codegen → proc-macro (`M-EXAMPLE-OVER-PROC`). Revisar `strum`/`num_enum` antes de escribir macros de enums.
  - Higiene `macro_rules!`: calificar rutas con `$crate`, ligar `$x:expr` una sola vez (`match ($a, $b) { (a, b) => ... }`) contra doble evaluación, elegir el especificador más estrecho (`ty`/`ident`/`expr`, nunca `:tt` perezoso), pasar `$(#[$meta:meta])*` y `$vis:vis`, sin control de flujo oculto (`return`/`?`) ni mentir sobre firmas (`M-MACROS-DONT-LIE`). Usar `cfg_select!` (1.95) en lugar de `cfg-if`.
  - Proc-macros: arquitectura de 3 crates (`foo` fachada, `foo_proc` entrypoints, `foo_proc_impl` lógica testeable) fijados con versión exacta `=x.y.z` (`M-MACRO-VERSION-PIN`), helpers en `#[doc(hidden)] pub mod _private`, errores con `syn::Error::new_spanned(...).to_compile_error()` (nunca `panic!`), verificados con `cargo expand`, `insta` y `trybuild`.
- **Módulos, Visibilidad, Sans-IO y Documentación:**
  - Campos de struct privados por defecto; `pub(crate)` para uso interno; `pub` solo para superficie pública mínima. Mantener `main.rs` delgado y mover lógica a `lib.rs`. Aceptar `impl Read`/`impl Write` (*sans-IO*) antes que rutas de archivo para I/O de un solo paso.
  - Documentación: `//!` por módulo (`#![doc = include_str!("../README.md")]` en raíz de crate), `///` en toda API pública con frase resumen de ~15 palabras (`M-FIRST-DOC-SENTENCE`), intra-doc links (`[`Type`]`), secciones `# Examples`, `# Errors`, `# Panics`, `# Safety`, y `no_run`/`compile_fail` en lugar de `ignore`. Usar `#[doc(alias = "...")]` (desde Rust 1.99, `rustc` usa estos alias en sugerencias de método no encontrado). Nota 1.99: `#[doc(cfg(...))]` ya no omite doctests y atributos colgantes en doctests son error de compilación. Verificar con `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps` y `cargo test --doc`.
- **SemVer:** Añadir un campo privado a un struct de campos públicos, añadir una variante a un enum público, remover `const` de `pub const fn`, añadir `#[non_exhaustive]` *después* del release, sellar un trait post-release, romper dyn-compatibility o introducir un `Rc` privado (perdiendo `Send`/`Sync`) son rupturas major. Defender con `#[non_exhaustive]` desde el primer release + constructores/builders (`bon` o borrowing `&mut self`), *sealed traits* (supertrait privado), aserciones estáticas `const _: fn() = assert_send_sync::<T>;` y **`cargo-semver-checks`**.
