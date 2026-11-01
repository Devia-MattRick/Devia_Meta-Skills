# Anti-Slop: Especificación de Vendoring y Migración del Plugin Oxlint

> Especificación autoritativa para integrar (vendoring), configurar y actualizar plugins AST anti-slop. Parte del Sistema Definitivo Anti-Slop.
> Reemplaza guías de instalación fragmentadas. Trata el código integrado como política soberana del repositorio.

---

## 1. Filosofía de Vendoring: Política Propia Sobre Dependencias Externas

El plugin AST anti-slop de Oxlint se **integra directamente en los repositorios de destino** (p. ej. en `tools/oxlint/anti-slop/`), no como una dependencia volátil de npm.
- El repositorio de destino es el dueño de sus reglas, diagnósticos, suites de pruebas y configuración.
- Las personalizaciones locales reflejan el criterio del equipo de desarrollo; no son "deriva" a ser borrada.
- Las actualizaciones se realizan mediante una **fusión de 3 vías revisada**, nunca mediante sobrescritura ciega.

---

## 2. Procedimiento de Instalación Limpia

### Paso 1: Copiar Recursos Integrados
Ejecuta el script instalador desde la raíz del repositorio de destino:
```bash
node <ruta-a-la-skill>/scripts/oxlint-installer.mjs tools/oxlint/anti-slop
```
Esto transfiere las 18 reglas AST genéricas, los ayudantes compartidos de alcance AST y las reglas opcionales de Effect a `tools/oxlint/anti-slop/`.

### Paso 2: Instalar Dependencias Compatibles Exactas
1. Si el repositorio ya utiliza `oxlint`:
   - Revisa `package.json` o el lockfile para conocer la versión exacta de `oxlint`.
   - Instala `@oxlint/plugins` como dependencia de desarrollo fijada a esa **misma versión exacta**:
     ```bash
     pnpm add -D -E @oxlint/plugins@<version-oxlint>
     ```
2. Si el repositorio aún no usa `oxlint`:
   - Consulta la versión más reciente: `npm view oxlint version`.
   - Instala ambos paquetes fijados a la versión idéntica:
     ```bash
     pnpm add -D -E oxlint@latest @oxlint/plugins@latest
     ```

### Paso 3: Configurar `oxlint.config.ts`
Combina los patrones de exclusión y registra el plugin:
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

---

## 3. Actualización de una Instalación Integrada Existente

Al incorporar mejoras o parches desde el upstream, sigue el protocolo de fusión de 3 vías:

### 1. Aislar los Tres Estados
- **Local:** Código actual en el repositorio (incluyendo modificaciones y excepciones del equipo).
- **Entrante (Incoming):** Nueva versión descargada desde los recursos de la skill anti-slop.
- **Base:** La versión upstream original registrada previamente en `UPSTREAM.md`.

### 2. Matriz de Fusión de Tres Vías

| Cambio Upstream frente a Local | Acción a Tomar |
| :--- | :--- |
| Entrante sin cambios | Preservar modificaciones locales. |
| Solo Entrante cambió | Aplicar actualización upstream tras revisar pruebas. |
| Solo Local cambió | Preservar personalizaciones locales. |
| Ambos cambiaron idénticamente | Conservar versión unificada. |
| Ambos cambiaron con diferencias | Fusionar sintaxis compatible; consultar al usuario en conflictos de política. |
| Upstream eliminado, Local modificado | Conservar la regla local bajo propiedad del repositorio. |

### 3. Verificación y Procedencia
1. Ejecuta `oxlint` y las suites de pruebas: `pnpm test` / `pnpm check`.
2. Actualiza `tools/oxlint/anti-slop/UPSTREAM.md` registrando:
   - Commit o etiqueta de versión de upstream.
   - Fecha de fusión.
   - Características de upstream incorporadas.
   - Excepciones locales y reglas personalizadas conservadas.
