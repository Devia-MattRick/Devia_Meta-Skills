# Protocolo de Auditoría de Deriva contra Git HEAD (Drift Check)

El **Drift Check Protocol** (inspirado en `egm-drift-report`) garantiza que el plan de implementación se construya sobre el estado real, vivo y exacto de la base de código, y no sobre memoria obsoleta, alucinaciones o commits desactualizados.

---

## 1. El Riesgo de la Deriva (Code Drift)
Entre el momento en que se escribe un requerimiento o brief y el momento en que se redacta el plan de implementación, pueden haber ocurrido:
- Cambios en ramas de Git o commits concurrentes.
- Refactorizaciones previas que cambiaron firmas o movieron archivos.
- Nuevas dependencias agregadas o eliminadas.

Si se redacta un plan asumiendo el código previo, la implementación fallará inevitablemente.

---

## 2. Los 3 Pasos del Drift Check

### Paso A: Captura del Commit SHA Base
Ejecutar:
```bash
git rev-parse HEAD
```
Registrar el SHA completo en el header de los planes y compararlo con el commit registrado en `concepts_brief_<slug>.md`.

### Paso B: Inspección de Archivos Afectados
Para cada archivo o módulo referenciado en el brief:
1. Comprobar su existencia física actual en disco (`Test-Path` o `git ls-files`).
2. Comprobar si sufrió modificaciones recientes:
   ```bash
   git log -n 3 --oneline -- <ruta/archivo>
   ```
3. Inspeccionar las líneas específicas que se pretenden modificar para confirmar que las firmas, imports y estructuras coinciden exactamente con lo esperado.

### Paso C: Detección de Discrepancias
Si se detecta que el código vivo difiere de lo que describe el brief:
- **No ignorar la diferencia.**
- Registrar formalmente la discrepancia en el Paso 1 de `devia-plan-suite-creator` y aplicar la Taxonomía de Resolución.
