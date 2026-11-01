# Gobernanza de Ingeniería y Reglas Inmutables

Esta referencia codifica las directivas de calidad, compatibilidad de plataforma y resiliencia que rigen la operación de `mcptoon` y su motor unificado.

---

## 1. La Ley Fundamental: Cero Dependencias Externas (Zero Dependencies)

Todo código, script y herramienta dentro del ecosistema opera **exclusivamente sobre la biblioteca estándar de Python (Standard Library Only)**.
- El campo `dependencies` de cualquier empaquetado permanece estrictamente vacío `[]`.
- Prohibido incorporar librerías como `requests`, `pydantic`, `fastapi`, `click`, `rich` o `tiktoken` en los flujos principales de ejecución.
- **Razón Arquitectónica:** Garantiza que cualquier agente, contenedor o máquina sin acceso a internet o sin permisos para instalar paquetes mediante `pip` pueda ejecutar las herramientas de compresión, puente y sincronización en milisegundos sin riesgo de dependencias rotas.

---

## 2. Windows como Ciudadano de Primera Clase

Toda manipulación de rutas, procesos en segundo plano y enlaces debe funcionar de manera impecable en entornos Windows y POSIX:

1. **Rutas y Separadores:**
   - Usar siempre `pathlib.Path` o normalizar separadores con `os.path.normpath`. Prohibido asumir que `/` o `\` son universales en llamadas de consola o expresiones regulares.
2. **Codificación de Stdio y Subprocesos:**
   - La consola de Windows y los subprocesos por defecto pueden utilizar codificaciones legacy como `cp1252`.
   - Todas las llamadas a subprocesos o lectura de descriptores `stdin/stdout` deben forzar explícitamente `encoding="utf-8", errors="replace"`.
3. **Enlaces de Directorios sin Administrador:**
   - En Windows, los enlaces simbólicos estándar (`mklink /D`) requieren privilegios de administrador.
   - Es obligatorio el uso de **Junctions NTFS** (`mklink /J` o `_winapi.CreateJunction`), las cuales se crean instantáneamente en modo usuario regular.

---

## 3. Análisis Defensivo de Esquemas (Defensive Parsing)

Los servidores MCP comunitarios y externos con frecuencia violan la especificación de JSON Schema o emiten estructuras anómalas:
- **`inputSchema` nulo o faltante:** Algunos servidores devuelven `null` o una cadena vacía en lugar de `{"type": "object", "properties": {}}`. El parser debe normalizar automáticamente estos casos sin arrojar excepción.
- **Esquemas no estructurados:** Propiedades sin campo `type` o con tipos polimórficos deben degradarse con seguridad a `type: any`.
- **Valores circulares:** Las referencias complejas `$ref` deben ser aplanadas o limitadas en profundidad a un máximo de 5 niveles para evitar bucles infinitos.

---

## 4. Compuerta de Detección de Deriva (Drift Gate)

Para evitar que un caché desactualizado exponga herramientas que ya cambiaron en el servidor upstream:
1. **Huella Digital de Contenido (Content Fingerprint):**
   Cada servidor genera un hash SHA-256 corto basado en:
   `sha256("tool1:propA,propB|tool2:propC")`
2. **Invalidación Inteligente:**
   Si la huella digital cambia, el puente invalida la caché y actualiza la lista de herramientas inmediatamente.
3. **Salida con Código 2 ante Deriva Desincronizada:**
   En flujos de verificación y CI, la presencia de una desincronización no resuelta finaliza con código de salida `2`, alertando al agente para que intervenga de forma autónoma.

---

## 5. Validación Estricta de Frontmatter YAML en Skills

El frontmatter YAML de cualquier `SKILL.md` debe ser analizable por un parser estricto de YAML (como PyYAML):
- **Cero comillas dobles sin escapar dentro de escalares con comillas:**
  Un error clásico es escribir:
  ```yaml
  description: "Usa el comando "mcptoon docs" para buscar" # ¡INVÁLIDO!
  ```
  Debe escribirse con comillas simples o barras de escape:
  ```yaml
  description: 'Usa el comando "mcptoon docs" para buscar' # VÁLIDO
  ```
- Un frontmatter inválido provoca que hosts estrictos descarten la skill silenciosamente sin mostrar errores en consola.
