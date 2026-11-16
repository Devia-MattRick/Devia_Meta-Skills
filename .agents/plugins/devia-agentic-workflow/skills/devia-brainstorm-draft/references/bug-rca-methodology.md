# Metodología de Diagnóstico Forense y Causa Raíz (RCA 5-Whys)

Cuando `devia-brainstorm-draft` opera en **Modo Bug / Incidente**, el objetivo no es parchar el síntoma visible, sino erradicar la causa raíz estructural para que esa categoría de fallo sea físicamente imposible de repetir.

---

## 1. El Protocolo RCA en 3 Fases

### Fase A: Aislamiento del Caso de Reproducción Mínimo
- Antes de proponer cualquier código o hipótesis, formular un caso de reproducción que falle consistentemente.
- Puede ser un test unitario focalizado, un script CLI de reproducción o un comando exacto.
- **Regla:** Si no se puede reproducir de forma determinista, no se puede declarar reparado.

### Fase B: Análisis de Causa Raíz (Los 5 Porqués)
Se debe responder en secuencia lógica y verificable:
1. **¿Por qué falló el sistema ante el usuario?** *(El síntoma visible: ej. HTTP 500, crash de proceso, retorno null).*
2. **¿Por qué ocurrió esa condición interna anómala?** *(El fallo de lógica: ej. variable indefinida al parsear JSON).*
3. **¿Por qué el validador perimetral o el contrato de tipos no lo previno?** *(El defecto en la frontera: ej. ausencia de esquema de validación en tiempo de ejecución).*
4. **¿Por qué los tests existentes no atraparon esta regresión?** *(El punto ciego de calidad: ej. suite de tests solo evaluaba el happy path).*
5. **¿Por qué el diseño arquitectónico permitió que este estado inválido fuera representable?** *(La causa raíz sistémica: ej. modelo de dominio permite campos nulos sin forzar manejo de errores exhaustivo).*

### Fase C: Blindaje Defensivo (Prevention Gate)
- La solución no puede consistir únicamente en un `if (x !== null)`.
- Se debe definir:
  1. **El Tipo Defensivo:** Modelar el estado para que el error sea irrepresentable en compilación.
  2. **El Test de Regresión:** Un test automatizado que falle con el código viejo y pase con el nuevo.
  3. **La Invariante:** Documentar la regla en las invariantes del proyecto para prevenir reincidencia.
