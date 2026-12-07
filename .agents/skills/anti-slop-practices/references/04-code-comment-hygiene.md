# Anti-Slop: Especificación de Higiene de Comentarios de Código

> Especificación autoritativa para documentación de código e higiene de comentarios. Parte del Sistema Definitivo Anti-Slop.
> Elimina el ruido en comentarios generado por IA mientras preserva rigurosamente explicaciones arquitectónicas, de seguridad y algorítmicas críticas.

---

## 1. Barrera de Alcance: Regla Inviolable

> **BARRERA CRÍTICA DE PROTECCIÓN:**
> Al ejecutar tareas de Higiene de Comentarios, **ÚNICAMENTE se pueden modificar o eliminar comentarios**.
> Jamás modifiques código ejecutable, identificadores, importaciones, formateo, indentación, flujo de control ni lógica.
> En caso de duda, deja el código ejecutable intacto.

---

## 2. Patrones a Eliminar (Catálogo de Slop en Comentarios)

### 1. Separadores Decorativos y Banners de Sección
- **Manifestación:** Comentarios tipo banner construidos con caracteres repetidos, mayúsculas sostenidas o cajas ASCII:
  ```ts
  // ============================================
  // ------------- AUTENTICACIÓN ----------------
  // ============================================
  ```
- **Por qué es slop:** Ruido visual puro. La decoración grita "generado por IA" sin aportar información técnica.
- **Corrección:** Reemplaza con una sola línea simple o elimínalo si la estructura del archivo ya es evidente.

### 2. Repetición de lo Obvio
- **Manifestación:** Comentarios que solo repiten la sintaxis o el nombre del identificador:
  ```ts
  // ❌ SLOP: Repite lo evidente
  let count = 0; // Inicializar count en cero
  class User {} // Clase de usuario
  function validateUser(user: User) {} // Función para validar usuario
  ```
- **Por qué es slop:** Duplica la fatiga de lectura sin aportar un solo dato útil.
- **Corrección:** Elimina por completo.

### 3. Narración del Flujo de Trabajo
- **Manifestación:** Narración paso a paso de lo que el código hace de forma transparente:
  ```ts
  // ❌ SLOP: Narra el flujo evidente
  // Paso 1: Validar datos de entrada
  const valid = validate(req);
  // Paso 2: Consultar la base de datos
  const user = await db.find(valid.id);
  // Paso 3: Retornar respuesta al cliente
  return res.json(user);
  ```
- **Por qué es slop:** El código ya muestra los pasos. Si la lógica es ilegible sin números, lo que se necesita es refactorizar el código, no añadir andamiaje narrativo.
- **Corrección:** Elimina.

### 4. Etiquetas Vacías y Directivas sin Significado
- **Manifestación:** `// Lógica principal`, `// Función de ayuda`, `// Punto de entrada`, `// Nota: Esto es importante.`, `// Manejar errores`.
- **Por qué es slop:** Nombra una categoría abstracta en vez de una restricción concreta.
- **Corrección:** Elimina, a menos que detalle una invariante técnica (*"// Los reintentos solo se disparan ante errores HTTP 503 y cortes de red"*).

### 5. TODOs Vagos y Sin Acción
- **Manifestación:** `// TODO: Optimizar esto`, `// TODO: Agregar más validaciones`, `// Mejoras futuras`.
- **Por qué es slop:** Expresan intenciones abandonadas y ruido mental.
- **Corrección:** Elimina. Conserva un `TODO:` únicamente cuando especifique una tarea técnica clara, accionable y con condiciones concretas. *(Nota: Los marcadores deliberados de deuda con techo operativo y disparador `// shortcut: <techo>, <disparador>` o `// atajo: <techo>, <disparador>` NO son slop; están protegidos en la Sección 3 y rastreados por `scripts/ponytail_debt.py`).*

### 6. Ecos de Firma en Documentación
- **Manifestación:** Bloques JSDoc que repiten mecánicamente nombres de parámetros sin añadir contexto:
  ```ts
  // ❌ SLOP: Eco de firma
  /**
   * Calcula el precio.
   * @param price - El precio.
   * @param quantity - La cantidad.
   * @returns El precio total.
   */
  function calculateTotal(price: number, quantity: number): number;
  ```
- **Por qué es slop:** Añade líneas de código sin añadir comprensión.
- **Corrección:** Omite la redundancia de parámetros a menos que documentes unidades no evidentes, invariantes de frontera o efectos secundarios.

### 7. Emojis Decorativos
- **Manifestación:** `// 🚀 Mejora de rendimiento`, `// ✅ Formulario validado`, `// 🔒 Control de seguridad`.
- **Por qué es slop:** Ruido visual infantil propio de prompts predeterminados.
- **Corrección:** Elimina el emoji; expón el hecho técnico en prosa sobria.

### 8. Marcadores de Fin de Bloque
- **Manifestación:** `} // fin del if`, `} // end class`, `# Fin de función`.
- **Corrección:** Elimina. Los IDEs modernos gestionan el alcance visual de bloques de manera nativa.

### 9. El Comentario Excesivamente Extenso
- **Manifestación:** Un párrafo de 4 a 8 líneas que detalla el historial de Git, tickets de soporte y largas justificaciones sobre un workaround simple.
- **Por qué es slop:** Oculta la restricción operativa real bajo anécdotas históricas.
- **Corrección:** Condensa a 1 o 2 líneas centradas estrictamente en la restricción técnica:
  ```ts
  // ✅ LIMPIO: Alta señal de restricción técnica
  // Bug en WebKit #19284: las unidades de viewport dinámicas parpadean al rotar la pantalla; fijar a px absolutos.
  ```

---

## 3. Preservación Inviolable: Lo Que NUNCA Debe Eliminarse

Nunca elimines ni trunques comentarios que documenten:
1. **Lógica de Negocio e Intención de Dominio:** El porqué de un cálculo contable o empresarial atípico.
2. **Decisiones Arquitectónicas y Compensaciones:** Por qué se prefirió memoria frente a ciclos de CPU.
3. **Invariantes de Seguridad y Defensas contra Vulnerabilidades:** Sanitización de SQL, defensas CSRF, mitigaciones de timing attacks.
4. **Concurrencia y Condiciones de Carrera:** Mecanismos de cerrojo (locks), uso de mutexes, serialización de WebWorkers.
5. **Comportamientos Atípicos de Protocolos y Hardware:** Orden de bytes (endianness), alineación de memoria, peculiaridades de APIs externas.
6. **Justificaciones de Tipado Estricto:** Comentarios obligatorios de Oxlint `// SAFETY: <razón>` en aserciones de tipos.
7. **Avisos Legales y Licencias:** Declaraciones de licencias Apache-2.0, MIT, avisos de copyright.
8. **Atajos Deliberados y Deuda Técnica Rastreada (Modo Ponytail):** Comentarios `// shortcut: <techo operativo>, <disparador de actualización>`, `// atajo: <techo operativo>, <disparador de actualización>` y el histórico `// ponytail:`. Documentan compensaciones conscientes de ingeniería auditables con `scripts/ponytail_debt.py` (ver [12-lean-engineering-ponytail.md](12-lean-engineering-ponytail.md) y [13-code-review-audit-debt.md](13-code-review-audit-debt.md)).

### La Prueba de Oro del Valor:
> *"¿Explica este comentario algo que el código ejecutable no puede comunicar por sí mismo?"*
> Si la respuesta es **SÍ** (el *Por qué*, la *Restricción*, la *Trampa oculta*), se conserva.
> Si la respuesta es **NO** (solo describe *Qué* hace la sintaxis visible), se elimina.
