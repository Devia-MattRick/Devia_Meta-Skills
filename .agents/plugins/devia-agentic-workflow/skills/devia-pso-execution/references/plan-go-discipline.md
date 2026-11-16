# Disciplina de Implementación de Código: plan-go

La fase **`plan-go`** es la ejecución física del código aprobada por `plan-test`. Es conducida por el Agente Principal y se rige por la disciplina de mínima alteración y verificación continua.

---

## Reglas Inquebrantables de plan-go

### 1. Apego Estricto al Plan Aprobado
- Queda terminantemente prohibido improvisar o agregar "pequeñas mejoras" que no estaban en el plan UPC.
- Cada archivo se modifica siguiendo los diffs proyectados en la Sección 5 del plan.

### 2. Orden de Modificación por Capas (Inside-Out)
Las ediciones de código se realizan desde el núcleo hacia la periferia:
1. **L1:** Tipos, contratos e interfaces del dominio.
2. **L2:** Repositorios y puertos de datos.
3. **L3:** Casos de uso y lógica de aplicación.
4. **L4:** Adaptadores, endpoints HTTP, IPC o UI.
5. **L5:** Suites de tests automatizados.

### 3. Compilación Continua en Caliente
Tras modificar cada capa:
- Ejecutar el comando de verificación rápida inferido por el *Stack Detector* (ej. `cargo check`, `npx tsc --noEmit`, `mypy`).
- Si se detecta un error de sintaxis o tipo, corregirlo de inmediato antes de pasar a la siguiente capa.

### 4. Cero Deuda Técnica Residual
- No dejar archivos temporales, comentarios de debug (`console.log`, `print`), variables no utilizadas ni funciones huérfanas.
