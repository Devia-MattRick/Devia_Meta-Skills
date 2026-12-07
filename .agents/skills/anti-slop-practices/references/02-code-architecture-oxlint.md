# Anti-Slop: Arquitectura de Código TypeScript y JavaScript (Reglas Oxlint)

> Especificación autoritativa para código TypeScript y JavaScript limpio, de alta señal y con seguridad estricta de tipos. Parte del Sistema Definitivo Anti-Slop.
> Reemplaza notas de linting fragmentadas. Rechaza patrones de baja evidencia y baja señal, garantizando integridad estructural.

---

## 1. Filosofía Fundamental de Ingeniería: Evidencia Sobre Suposiciones

Los agentes de programación basados en IA suelen introducir vicios sutiles de código:
1. **Blanqueo de tipos (type laundering):** Aserciones dobles forzadas (`x as object as T`), descarte de tipos conocidos hacia `unknown`, o uso indiscriminado de `Record<string, unknown>`.
2. **Mocks artificiales:** Empleo de `vi.mock()` / `jest.mock()` en lugar de crear interfaces desacopladas y costuras reales de inyección de dependencias.
3. **Transformaciones ineficientes:** Reducciones con coste cuadrático $O(N^2)$ (`acc.concat()`), pasos adyacentes ansiosos de filter-map y desestructuración condicional de objetos vacíos (`{ ...(c ? { a } : {}) }`).
4. **Comprobaciones ad-hoc de `typeof`:** Verificaciones dispersas en la lógica de dominio en lugar de validar en las fronteras de entrada de datos mediante esquemas.

Estas reglas utilizan el motor de AST y alcance léxico de Oxlint para exigir disciplina de ingeniería estricta.

> **Cohesión Lean (Modo Ponytail):** Estas reglas AST en TypeScript/JavaScript se complementan en el nivel de diseño y dependencias con la **Escalera de Decisión de 6 peldaños** y el catálogo de **11 primitivas nativas vs. dependencias** (`<dialog>`, `structuredClone`, `Object.groupBy`, `Intl`, `URLSearchParams`, `IntersectionObserver`) en [12-lean-engineering-ponytail.md](12-lean-engineering-ponytail.md), así como con los protocolos de revisión/auditoría en 6 dimensiones de [13-code-review-audit-debt.md](13-code-review-audit-debt.md). En proyectos TypeScript que ya cuentan con Zod, ArkType o Effect Schema instalado (peldaño 4), la validación de fronteras siempre utiliza el esquema existente en lugar de expresiones regulares manuales sueltas.

---

## 2. Catálogo de Reglas Genéricas de Código

### 1. `anti-slop/no-array-filter-map`
- **Infracción:** Pasos contiguos y ansiosos de `.filter().map()` o `.map().filter()` que asignan memoria para arreglos intermedios innecesarios.
  ```ts
  // ❌ SLOP: Asigna un arreglo intermedio en memoria
  const emails = users.filter(u => u.active).map(u => u.email);
  const found = users.map(lookup).filter(v => v !== undefined);
  ```
- **Remedio:** Usa ayudantes de iteradores perezosos cuando el entorno los soporte, un único `.flatMap()`, o un reductor acumulador local:
  ```ts
  // ✅ LIMPIO: Iterador perezoso (cero asignación intermedia)
  const emails = users.values()
    .filter(u => u.active)
    .map(u => u.email)
    .toArray();

  // ✅ LIMPIO: Un solo flatMap
  const activeEmails = users.flatMap(u => (u.active ? [u.email] : []));
  ```

### 2. `anti-slop/no-reduce-accumulator-copy`
- **Infracción:** Copiar el acumulador dentro de una función reductora (`Object.assign({}, acc, ...)`, `acc.concat(...)`, `acc.slice()`, `Array.from(acc)`). Complementa la regla nativa `oxc/no-accumulating-spread`. Genera cuellos de botella de asignación cuadrática $O(N^2)$.
  ```ts
  // ❌ SLOP: Copia cuadrática dentro del reductor
  items.reduce((acc, item) => Object.assign({}, acc, { [item.id]: item }), {});
  items.reduce((acc, item) => acc.concat([item]), []);
  ```
- **Remedio:** Muta un acumulador local recién instanciado y devuélvelo (rendimiento lineal $O(N)$):
  ```ts
  // ✅ LIMPIO: Mutación local de acumulador aislado
  items.reduce((acc, item) => {
    acc[item.id] = item;
    return acc;
  }, {} as Record<string, Item>);

  items.reduce((acc, item) => {
    acc.push(item);
    return acc;
  }, [] as Item[]);
  ```

### 3. `anti-slop/no-chained-type-assertions`
- **Infracción:** Encadenar aserciones de tipo (`as X as Y` o `<Y><X>val`) para forzar tipos sin validación real en tiempo de ejecución.
  ```ts
  // ❌ SLOP: Fabrica evidencia sin comprobación en ejecución
  const user = input as object as User;
  const data = <User><unknown>response;
  ```
- **Remedio:** Parsea y valida los límites con esquemas (Zod, ArkType, Effect Schema) o usa una aserción única verificada con comentario obligatorio `SAFETY:`:
  ```ts
  // ✅ LIMPIO: Validación de frontera en tiempo de ejecución
  const user = UserSchema.parse(input);
  ```

### 4. `anti-slop/no-conditional-empty-object-spread`
- **Infracción:** Esparcir un objeto vacío condicionalmente: `{ ...(condition ? { foo } : {}) }`. Omitir un campo no equivale semánticamente a asignar `undefined`, y esta práctica degrada las clases ocultas de V8 y la optimización JIT.
  ```ts
  // ❌ SLOP: Truco de esparcimiento de objeto vacío
  const options = {
    ...(timeout !== undefined ? { timeout } : {}),
  };
  ```
- **Remedio:** Construye propiedades condicionalmente o define campos explícitos:
  ```ts
  // ✅ LIMPIO: Asignación explícita o patrón constructor
  const options: Options = {};
  if (timeout !== undefined) {
    options.timeout = timeout;
  }
  ```

### 5. `anti-slop/no-known-value-widening`
- **Infracción:** Descartar tipos literales o conocidos al ensancharlos hacia `unknown`, `object` o diccionarios abiertos.
  ```ts
  // ❌ SLOP: Pierde el conocimiento exacto de las claves 'start' y 'stop'
  const handlers: Record<string, Handler> = {
    start: startHandler,
    stop: stopHandler,
  };
  ```
- **Remedio:** Preserva la inferencia exacta o usa el operador `satisfies`:
  ```ts
  // ✅ LIMPIO: Preserva las claves exactas garantizando el contrato
  const handlers = {
    start: startHandler,
    stop: stopHandler,
  } satisfies Record<string, Handler>;
  ```

### 6. `anti-slop/no-module-mocking`
- **Infracción:** Usar `vi.mock()`, `jest.mock()`, `doMock()` o `unstable_mockModule()`. El mockeo de módulos acopla las pruebas a rutas de archivos, contamina los registros globales de módulos y encubre acoplamientos arquitectónicos deficientes.
  ```ts
  // ❌ SLOP: Intercepción global frágil de módulos
  vi.mock("./user-store");
  ```
- **Remedio:** Diseña costuras desacopladas mediante inyección de parámetros, interfaces funcionales o capas de contexto:
  ```ts
  // ✅ LIMPIO: Costura explícita de inyección de dependencias
  interface UserStore {
    findById(id: string): Promise<User>;
  }

  function createUserService(store: UserStore) {
    return {
      getUser: (id: string) => store.findById(id),
    };
  }

  // En pruebas unitarias:
  const testStore: UserStore = { findById: async () => fakeUser };
  const service = createUserService(testStore);
  ```

### 7. `anti-slop/no-object-parameters`
- **Infracción:** Usar `object`, `{}` o uniones amplias que contengan `object` como tipos de entrada en firmas de funciones.
  ```ts
  // ❌ SLOP: Contrato de parámetro vagamente inútil
  function save(value: object): void {}
  ```
- **Remedio:** Define interfaces explícitas, uniones discriminadas o restricciones genéricas:
  ```ts
  // ✅ LIMPIO: Forma explícita y verificable
  interface EntityPayload {
    readonly id: string;
    readonly data: Record<string, JsonValue>;
  }
  function save(value: EntityPayload): void {}
  ```

### 8. `anti-slop/no-reflect-apply`
- **Infracción:** Utilizar `Reflect.apply` para invocar funciones, eludiendo la comprobación estática de tipos.
  ```ts
  // ❌ SLOP: Invocación reflectiva sin comprobación de tipos
  const result = Reflect.apply(fn, target, args);
  ```
- **Remedio:** Invoca la función directamente con parámetros tipados o usa `fn.apply` con tuplas tipadas.

### 9. `anti-slop/no-reflect-get`
- **Infracción:** Emplear `Reflect.get` para eludir la comprobación de acceso a propiedades.
  ```ts
  // ❌ SLOP: Extracción de propiedades sin tipado
  const value = Reflect.get(target, key);
  ```
- **Remedio:** Usa acceso a propiedades tipado, firmas de índice o esquemas de validación de frontera.

### 10. `anti-slop/no-runtime-typeof`
- **Infracción:** Utilizar comprobaciones dispersas de `typeof x === "string"` dentro de la lógica de negocio como sustituto de la validación en frontera.
  ```ts
  // ❌ SLOP: Estrechamiento de tipos improvisado en lógica de dominio
  if (typeof input === "string") {
    processText(input);
  }
  ```
- **Remedio:** Valida en los puntos de entrada mediante esquemas (Zod, ArkType). Nota: Se permiten comprobaciones de existencia de identificadores (`typeof window === "undefined"`).

### 11. `anti-slop/no-shape-in-symbol-names`
- **Infracción:** Usar el término `*Shape` en nombres de símbolos locales (`interface UserShape`).
  ```ts
  // ❌ SLOP: Hábito genérico de nombrado de IA
  interface UserShape {
    id: string;
  }
  ```
- **Remedio:** Nombra los símbolos directamente según la entidad (`User`, `UserDTO`, `UserAttributes`). Los miembros estáticos de terceros (como `schema.shape` en Zod) están exentos.

### 12. `anti-slop/no-unknown-parameters`
- **Infracción:** Aceptar `unknown` en parámetros de funciones (excepto en convenciones estándar de `cause` para errores o en el sujeto directo de un predicado de tipo).
  ```ts
  // ❌ SLOP: Traslada la responsabilidad de tipado a los llamadores
  function process(payload: unknown): void {}
  ```
- **Remedio:** Tipa el parámetro con precisión o realiza el parseo dentro de la función de frontera.

### 13. `anti-slop/no-unknown-returns`
- **Infracción:** Declarar explícitamente el retorno de una función como `unknown`, `Promise<unknown>` o `PromiseLike<unknown>`.
  ```ts
  // ❌ SLOP: Anula la inferencia de retorno de TypeScript
  function loadUser(): unknown {
    return fetchUser();
  }
  ```
- **Remedio:** Retorna el tipo concreto validado o el resultado del parseo de esquema.

### 14. `anti-slop/no-unknown-type-aliases`
- **Infracción:** Crear alias de tipo cuyo valor subyacente sea `unknown`: `type ExternalValue = unknown`.

### 15. `anti-slop/no-unsafe-dictionary-type`
- **Infracción:** Usar `Record<string, unknown>`, `Record<string, any>` o `{ [k: string]: object }` para valores de diccionarios.
  ```ts
  // ❌ SLOP: Contrato de diccionario peligroso y laxo
  type Config = Record<string, unknown>;
  ```
- **Remedio:** Utiliza tipos concretos o uniones explícitas de valores JSON (`JsonValue = string | number | boolean | null | JsonValue[] | { [k: string]: JsonValue }`). Las restricciones genéricas como `<T extends Record<string, unknown>>` siguen estando permitidas.

### 16. `anti-slop/no-widen-then-assert`
- **Infracción:** Ensanchar evidencia conocida hacia `unknown`/`any`/`object` para luego volver a forzarla con una aserción más estrecha.
  ```ts
  // ❌ SLOP: Ensancha y luego vuelve a afirmar
  const loaded: User = loadUser();
  const stored: unknown = loaded;
  const user = stored as User;
  ```
- **Remedio:** Mantén la continuidad del tipo a lo largo de todo el grafo de llamadas.

### 17. `anti-slop/require-readable-spacing`
- **Aplicación:** Inserta automáticamente líneas en blanco entre declaraciones de nivel superior, asignaciones multilínea, límites de control de flujo (`if`, `for`, `return`) y tras bloques de código. Preserva las importaciones agrupadas de una sola línea y las sobrecargas de funciones.

### 18. `anti-slop/require-safety-comment-for-type-assertion`
- **Aplicación:** Exige que toda aserción de tipos no constante (`as Type`) esté precedida de inmediato por una justificación de invariante no vacía que comience con `// SAFETY: ` o `// INVARIANT: `.
  ```ts
  // ❌ SLOP: Aserción de tipo desnuda sin justificación
  const id = value as UserId;

  // ✅ LIMPIO: Aserción justificada
  // SAFETY: value fue verificado con la regex de UUID v4 durante el parseo de frontera.
  const id = value as UserId;
  ```

---

## 3. Reglas Opcionales para Effect-TS

Para proyectos que utilizan el ecosistema Effect (`effect`), estas reglas garantizan una arquitectura pura de servicios y capas:

- **`anti-slop-effect/no-manual-effect-error-tag`:** Rechaza inspecciones manuales de `_tag` dentro de manejadores amplios `Effect.catchAll`. Utiliza `Effect.catchTag("NotFound", ...)` o `Effect.catchTags(...)`.
- **`anti-slop-effect/no-manual-tag-comparison`:** Rechaza comparaciones directas tipo `if (res._tag === "Ready")`. Usa `Predicate.isTagged("Ready")(res)` o `Match.value(res)`.
- **`anti-slop-effect/no-manual-tagged-construction`:** Rechaza `{ _tag: "Ready", value }`. Emplea constructores etiquetados, p. ej. `Ready.make({ value })`.
- **`anti-slop-effect/no-service-constructor-imports`:** Rechaza importar `makeService` directamente en módulos de producción. El llamador debe importar la capa (`Layer`) correspondiente y acceder al servicio por contexto.
- **`anti-slop-effect/prefer-effect-match`:** Rechaza ternarios anidados sobre el mismo identificador. Usa `Match.value(...)`.

---

## 4. Plantilla de Configuración: `oxlint.config.ts`

```ts
import { defineConfig } from "oxlint";

export default defineConfig({
  ignorePatterns: [
    ".agent/**",
    ".agents/**",
    ".claude/**",
    ".cursor/**",
    ".gemini/**",
    "tools/oxlint/anti-slop/**",
    "dist/**",
    "node_modules/**"
  ],
  jsPlugins: [
    { name: "anti-slop", specifier: "./tools/oxlint/anti-slop/index.ts" },
  ],
  rules: {
    "oxc/no-accumulating-spread": "error",
    "anti-slop/no-array-filter-map": "error",
    "anti-slop/no-reduce-accumulator-copy": "error",
    "anti-slop/no-chained-type-assertions": "error",
    "anti-slop/no-conditional-empty-object-spread": "error",
    "anti-slop/no-known-value-widening": "error",
    "anti-slop/no-module-mocking": "error",
    "anti-slop/no-object-parameters": "error",
    "anti-slop/no-reflect-apply": "error",
    "anti-slop/no-reflect-get": "error",
    "anti-slop/no-runtime-typeof": "error",
    "anti-slop/no-shape-in-symbol-names": "error",
    "anti-slop/no-unknown-parameters": "error",
    "anti-slop/no-unknown-returns": "error",
    "anti-slop/no-unknown-type-aliases": "error",
    "anti-slop/no-unsafe-dictionary-type": "error",
    "anti-slop/no-widen-then-assert": "error",
    "anti-slop/require-readable-spacing": "error",
    "anti-slop/require-safety-comment-for-type-assertion": "error"
  }
});
```
