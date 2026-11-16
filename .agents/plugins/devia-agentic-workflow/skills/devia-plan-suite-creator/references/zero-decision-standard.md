# The Zero-Decision Rule — Estándar Canónico de Preparación para Implementación

Inspirado en el estándar de EGM (`implementation-readiness-standard.md`) y el rigor del protocolo UPC de DeviaCRM, **The Zero-Decision Rule** prohíbe taxativamente transferir cualquier decisión de diseño o arquitectura al momento de la escritura de código.

---

## 1. El Principio Fundamental

> **"Un plan de implementación listo para ejecutarse no debe requerir que el programador (o agente implementador) invente, elija o decida nada durante la codificación."**

Si durante la implementación de un plan el desarrollador tiene que preguntarse:
- *"¿Cómo debería llamar a este archivo o método?"*
- *"¿Qué tipo de retorno debería tener esta función?"*
- *"¿Dónde coloco esta lógica o constante?"*
- *"¿Cómo manejo este caso de error?"*

👉 **El plan no estaba listo para implementación y violó la Zero-Decision Rule.**

---

## 2. Checklist de Verificación de Cero Decisiones

Antes de que un plan sea aprobado, debe cumplir al 100% con los siguientes ítems:

- [ ] **Nombres Exactos:** Todos los nombres de archivos, carpetas, clases, funciones, métodos, variables de entorno y constantes están explícitamente escritos.
- [ ] **Firmas Completas:** Cada nueva función o modificación incluye la firma exacta con tipos estrictos (parámetros de entrada, tipos de salida y excepciones controladas).
- [ ] **Rutas Absolutas Relativas al Repo:** Las rutas de los archivos a crear o modificar están especificadas de forma inequívoca (ej. `src/modules/billing/domain/invoice.ts`, no `en billing`).
- [ ] **Contratos de Frontera:** DTOs, esquemas de serialización/deserialización y validadores están definidos con sus tipos y campos exactos.
- [ ] **Tratamiento Exhaustivo de Errores:** Todos los estados de error posibles tienen su código, tipo o mensaje definido (cero `// TODO: handle error`).
- [ ] **Comandos de Verificación:** Cada cambio tiene asociado el comando de test o compilación exacto para comprobar su funcionamiento.

---

## 3. Acciones ante Violaciones
Si durante la revisión previa se detecta una decisión abierta en el brief o borrador del plan:
1. No proceder a codificar con asunciones.
2. Formular la propuesta técnica concreta en el plan o aplicar la **Taxonomía de Resolución** (`PROPOSE FIX` / `CONTEST`).
3. El plan debe ser autosuficiente y determinista.
