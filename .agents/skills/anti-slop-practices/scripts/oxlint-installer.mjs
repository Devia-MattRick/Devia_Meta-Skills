#!/usr/bin/env node
/**
 * Instalador del Plugin Anti-Slop de Oxlint
 * Copia el plugin de reglas AST integrado hacia el repositorio de destino.
 */
import { cpSync, existsSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = dirname(fileURLToPath(import.meta.url));
const skillRoot = resolve(scriptDir, "..");
const source = resolve(skillRoot, "assets/anti-slop");
const arguments_ = process.argv.slice(2);
const targetArgument = arguments_.find((arg) => !arg.startsWith("--"));
const target = resolve(process.cwd(), targetArgument ?? "tools/oxlint/anti-slop");
const force = arguments_.includes("--force");

if (!existsSync(source)) {
  console.error(`Error: recursos del plugin no encontrados en ${source}`);
  process.exit(1);
}

if (existsSync(target) && !force) {
  console.error(`Operación cancelada: Se rehúsa a sobrescribir ${target}. Usa --force únicamente tras revisar los archivos existentes y planificar una fusión de 3 vías.`);
  process.exit(1);
}

mkdirSync(dirname(target), { recursive: true });
cpSync(source, target, { recursive: true, force });

console.log(`[anti-slop] Plugin de Oxlint anti-slop copiado exitosamente en: ${target}`);
console.log(`\nSiguientes pasos para oxlint.config.ts:`);
console.log(`
import { defineConfig } from "oxlint";

export default defineConfig({
  ignorePatterns: [
    ".agent/**",
    ".agents/**",
    ".claude/**",
    ".cursor/**",
    ".gemini/**",
    "${targetArgument ?? "tools/oxlint/anti-slop"}/**",
  ],
  jsPlugins: [
    { name: "anti-slop", specifier: "./${targetArgument ?? "tools/oxlint/anti-slop"}/index.ts" },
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
`);
