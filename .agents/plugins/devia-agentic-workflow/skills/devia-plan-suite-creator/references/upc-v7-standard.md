# Estándar Canónico de Plan de Implementación: UPC v7.0 (Ultra Plan Creator)

El estándar **UPC v7.0** es el contrato formal de especificación técnica ejecutable para `devia-agentic-workflow`. Garantiza que cada cambio de código esté respaldado por un diseño quirúrgico, trazabilidad de invocadores, diffs proyectados exactos y procedimientos de rollback.

---

## Estructura Invariable de un Archivo UPC: `docs/plans/UPC_<slug>.md`

```markdown
# UPC PLAN: {TITLE}

## 1. Contexto & Metadata
- **Plan ID:** `{UPC-<slug>}`
- **Brief Asociado:** `docs/briefs/concepts_brief_{slug}.md`
- **Git Commit SHA Base:** `{SHA-12}`
- **Fecha:** `{YYYY-MM-DD}`
- **Score Predictivo IQVP:** `{Puntaje estimado 0-100, debe aspirar a >= 90}`
- **Archivos Afectados (Exact Paths):**
  - `{ruta/archivo1.ext}` (MODIFICAR)
  - `{ruta/archivo2.ext}` (CREAR)

---

## 2. Auditoría de Suposiciones Críticas (IQVP Filter 3)
| # | Suposición Técnica | ¿Validada Empíricamente? | Comando & Evidencia Ejecutada | Riesgo si es Falsa |
|---|---|---|---|---|
| 1 | `{ej. Función X exporta interfaz Y}` | Sí | `git grep "export interface Y"` $\rightarrow$ `src/...:12` | Incompatibilidad de tipos |
| 2 | `{ej. Suite de tests corre en verde}` | Sí | `pnpm test` $\rightarrow$ `100% passing` | Falsos positivos en PPV |

---

## 3. Mapeo de Invocadores e Impacto en Cascada (Caller Mapping)
- **Componente a Modificar:** `{Entidad / Función}`
- **Invocadores Aguas Arriba (Upstream Callers):**
  - `{archivo_a.ext:línea}` $\rightarrow$ consume `{función}`
  - `{archivo_b.ext:línea}` $\rightarrow$ pasa argumentos `{args}`
- **Dependencias Aguas Abajo (Downstream Impact):**
  - `{archivo_c.ext:línea}` $\rightarrow$ recibe retorno `{tipo}`
- **Riesgo de Regresiones:** `{Bajo / Medio / Alto}` con justificación.

---

## 4. Diseño Quirúrgico por Capas de Arquitectura Limpia (L1 - L7)
### L1: Tipos, Modelos & Dominio
- `{Nuevos tipos o modificaciones en entidades puras}`
### L2: Repositorios / Puertos
- `{Nuevas interfaces de acceso a datos o adaptadores}`
### L3: Casos de Uso / Servicios
- `{Lógica de negocio y orquestación pura}`
### L4: Adaptadores & Controladores
- `{Puntos de entrada CLI, HTTP, IPC o UI}`
### L5: Tests Unitarios y de Integración
- `{Nuevas suites de tests específicas que validarán el cambio}`

---

## 5. Diffs Proyectados Exactos (Zero-Decision Code Blocks)

### Archivo 1: `src/path/to/file1.ext`
```diff
@@ -45,6 +45,12 @@
 existing code context...
+    // Nuevo bloque tipado exacto
+    export function executeAction(param: ValidType): ResultType {
+      return { status: 'success' };
+    }
```

### Archivo 2: `src/path/to/file2.ext`
```diff
...
```

---

## 6. Procedimiento de Rollback Atómico
En caso de que las pruebas automatizadas fallen durante la implementación (`plan-go`):
1. **Comando de Reversión Inmediata:**
   ```bash
   git checkout -- {archivos modificados}
   git clean -fd {archivos creados}
   ```
2. **Validación de Restauración:**
   ```bash
   {test_cmd}
   ```

---

## 7. Comandos de Verificación In-Situ
- **Compilación / Build:** `{build_cmd}`
- **Test Unitario Focalizado:** `{test_file_cmd}`
- **Lint / Typecheck:** `{lint_cmd}` && `{typecheck_cmd}`
```
