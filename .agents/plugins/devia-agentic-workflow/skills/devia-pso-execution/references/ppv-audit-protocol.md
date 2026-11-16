# Protocolo de Post-Plan Verification (PPV) & Certificación de Cierre

La verificación post-plan (**PPV**) es el último y más riguroso gate de calidad. Es ejecutada por un **subagente independiente** para certificar que el código implementado en `plan-go` cumple con todas las garantías técnicas y no introduce regresiones colaterales.

---

## Los 5 Gates de Certificación PPV

```
[ Implementación plan-go completada ]
                  │
                  ▼
1. Git Status & Untracked Files Gate (Cero basura)
                  │
                  ▼
2. Git Diff Hygiene Gate (Diff quirúrgico sin líneas espurias)
                  │
                  ▼
3. Full Test Suite Execution Gate (100% Tests en verde)
                  │
                  ▼
4. Linter & Typecheck Gate (Cero advertencias ni errores de tipos)
                  │
                  ▼
5. DAG State Transition Gate (Actualización de TRACKER-README a [DONE])
```

---

## Procedimiento Paso a Paso

### Gate 1: Git Status & Archivos No Rastreados
Ejecutar `git status --porcelain`.
- Comprobar que únicamente se han modificado o creado los archivos estipulados en el plan.
- **Fallo:** Si hay archivos temporales (`.tmp`, `.log`, `.orig`), deben eliminarse antes de certificar.

### Gate 2: Auditoría del Git Diff
Ejecutar `git diff`.
- Verificar que no hay cambios de whitespace innecesarios, reordenamiento ciego de imports ni eliminación accidental de código circundante.
- Confirmar que las ediciones corresponden exactamente al diff proyectado en el plan.

### Gate 3: Ejecución de la Suite de Pruebas
Ejecutar el comando canónico de tests descubierto por el *Stack Detector* (`test_cmd`):
```bash
{test_cmd}
```
- Todos los tests existentes deben continuar pasando al 100%.
- El nuevo test unitario asociado a la feature o bug debe ejecutarse y pasar.

### Gate 4: Linters y Verificación Estática
Ejecutar `lint_cmd` y `typecheck_cmd`.
- Cero errores de sintaxis, reglas de estilo o advertencias de compilador.

### Gate 5: Cierre del Plan en el DAG
- Si todos los gates pasan, actualizar el estado del plan en `TRACKER-README.md` a `[DONE]`.
- Habilitar el siguiente nodo dependiente del DAG.
- Si algún gate falla, ejecutar el procedimiento de Rollback del plan o activar un fix focalizado.
