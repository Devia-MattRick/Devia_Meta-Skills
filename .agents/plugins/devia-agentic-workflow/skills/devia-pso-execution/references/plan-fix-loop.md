# Protocolo de Autocorrección de Planes: plan-fix

Cuando un plan obtiene una calificación menor a 90 puntos en `plan-test`, no se intenta codificar con asunciones ni se ignora el resultado. Se activa el bucle determinista **`plan-fix`**.

---

## 1. El Bucle de Autocorrección

```
[ plan-test emite dictamen: Score < 90 ]
                   │
                   ▼
1. Extracción de Deficiencias y Deducciones
   (Rutas ambiguas, firmas incompletas, falta de rollback)
                   │
                   ▼
2. Modificación Quirúrgica del Plan en Disco (docs/plans/...)
                   │
                   ▼
3. Re-Ejecución de plan-test vía Subagente
                   │
                   ▼
         ¿Nuevo Score >= 90?
        /                   \
      SÍ                     NO (Máximo 3 Iteraciones)
      │                      │
      ▼                      ▼
Avanzar a plan-go      Escalamiento a Usuario / Fase 2
```

---

## 2. Reglas de Modificación en plan-fix
1. **Atacar Únicamente las Deducciones:** Si `plan-test` dedujo 10 puntos por firmas de error incompletas, se completan exactamente los tipos de error.
2. **Preservar el Alcance Original:** Prohibido agregar nuevas features o alterar el objetivo aprobado en el brief durante la fase de fix.
3. **Límite Duro:** Si tras 3 iteraciones de `plan-fix` el plan no logra superar los 90 puntos, la ejecución se detiene y se emite un reporte de bloqueo para el usuario.
