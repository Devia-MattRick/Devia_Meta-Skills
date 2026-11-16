# Taxonomía de Resolución Estructurada (Discrepancias Brief vs. Código)

Inspirada en el modelo de resolución de EGM (`egm-resolve`), esta taxonomía prohíbe las discusiones ambiguas o informales cuando surgen contradicciones entre lo solicitado en el brief y la realidad del código en el repositorio.

Toda discrepancia debe clasificarse en exactamente uno de los siguientes **4 estados deterministas**:

---

## Los 4 Estados de Resolución

### 1. `CONTEST` (Impugnación Técnica)
- **Definición:** El brief asume una premisa técnica que es físicamente falsa, imposible o contraproducente en la base de código viva.
- **Ejemplo:** El brief propone extender una clase o tabla que fue eliminada o reemplazada por un micro-servicio/función pura hace 2 semanas.
- **Acción Obligatoria:** Documentar la evidencia empírica (líneas de código exactas o commit que lo refuta) y proponer la actualización formal del brief antes de redactar el plan.

### 2. `PROPOSE FIX` (Propuesta de Enmienda Superior)
- **Definición:** El objetivo del brief es válido, pero la implementación propuesta es sub-óptima, introduce fricción innecesaria o existe una utilidad existente en el codebase que resuelve el 90% del requerimiento.
- **Ejemplo:** El brief sugiere crear un nuevo parser de JSON, pero el repo ya cuenta con un servicio tipado y probado con Zod/Serde.
- **Acción Obligatoria:** Ajustar la arquitectura del plan para reutilizar el componente existente (Escalón VVG de menor impacto) y documentar el beneficio en el header del plan.

### 3. `ESCALATE` (Escalamiento por Decisión Mutua)
- **Definición:** La discrepancia toca una decisión fundamental de negocio, un breaking change en la API pública o un cambio en el alcance del proyecto que requiere aprobación del usuario.
- **Ejemplo:** Corregir el bug exige romper la retrocompatibilidad de un endpoint público consumido por clientes externos.
- **Acción Obligatoria:** Pausar la ejecución, presentar las opciones con trade-offs objetivos al usuario y aguardar su decisión explícita.

### 4. `DECLINE` (Rechazo Fundamentado)
- **Definición:** La propuesta del brief viola directamente las invariantes de arquitectura limpia, introduce deuda técnica letal o degrada críticamente la seguridad/rendimiento sin justificación.
- **Ejemplo:** El brief pide omitir una validación perimetral de seguridad para acelerar un test.
- **Acción Obligatoria:** Rechazar la inclusión del cambio en el plan, citando la regla SSOT o principio de arquitectura violado.
