# Rúbrica Determinista de Auditoría Previa: plan-test (100 Puntos)

La auditoría **`plan-test`** es ejecutada por un **subagente stateless de solo lectura**. Su único propósito es refutar la viabilidad del plan antes de que se escriba una sola línea de código.

Nadie aprueba su propio plan: solo planes con puntuación **$\ge 90$** son autorizados para implementación (`plan-go`).

---

## Desglose de los 100 Puntos

| Categoría | Puntos Máx. | Criterio de Evaluación |
| :--- | :--- | :--- |
| **1. Fidelidad de Rutas & Existencia** | 20 pts | Todas las rutas de archivos existen físicamente en disco o tienen declarada la carpeta destino exacta. Deducción: -10 pts por ruta ambigua. |
| **2. Exhaustividad de Tipos & Firmas** | 25 pts | Cero tipos `any`, cero firmas incompletas. Parámetros de entrada, salida y errores están tipados estrictamente. Deducción: -15 pts por tipos implícitos. |
| **3. Zero-Decision Compliance** | 25 pts | Cero decisiones diferidas a la fase de código. No hay comentarios `// TODO`, `// implement later` ni nombres provisionales. Deducción: -25 pts (Fallo crítico directo). |
| **4. Trazabilidad de Invocadores** | 15 pts | La sección Caller Mapping documenta quién llama a la función y el impacto aguas arriba y aguas abajo. Deducción: -10 pts si falta análisis de impacto. |
| **5. Viabilidad de Rollback & Tests** | 15 pts | Procedimiento de reversión atómica definido y comando de test focalizado ejecutable. Deducción: -10 pts si el comando de test es genérico o ausente. |

---

## Escala de Calificación y Veredicto
- **90 a 100 Puntos:** **APROBADO.** El plan pasa directamente a `plan-go`.
- **70 a 89 Puntos:** **REQUIERE FIX.** Se activa el bucle `plan-fix` para ajustar las deficiencias específicas señaladas.
- **< 70 Puntos:** **RECHAZO ESTRUCTURAL.** El plan es descartado y devuelto a Fase 2 (`devia-plan-suite-creator`) por falta de preparación técnica.
