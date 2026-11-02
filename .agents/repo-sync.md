---
description: Sincronización segura y verificada de repositorio entre múltiples equipos / estaciones de trabajo
---

# 🔄 Protocolo de Sincronización Multi-Equipo (Repo Sync)

> **Propósito:** Sincronizar de forma segura, atómica y verificada los cambios realizados y subidos (`push`) desde otro equipo de desarrollo hacia la estación de trabajo local, evitando descargas redundantes, colisiones o `merge commits` no deseados.

---

### 📋 Protocolo de Ejecución Sistemática

Ejecuta secuencialmente las siguientes fases:

#### Fase 1: Auditoría del Árbol de Trabajo Local (Working Tree)
1. Inspecciona el estado actual del repositorio local:
   ```powershell
   git status -sb
   ```
2. **Evaluación de Estado:**
   - **Árbol Limpio (`working tree clean`):** Proceder directamente a la Fase 2.
   - **Cambios Locales no Confirmados (Uncommitted):** Aislar preventivamente el trabajo en curso:
     ```powershell
     git stash save "sync-stash-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
     ```

#### Fase 2: Descarga de Metadatos y Auditoría Forense Pre-Integración
1. Trae deltas y referencias del remoto sin alterar los archivos de trabajo:
   ```powershell
   git fetch origin
   ```
2. Audita los commits entrantes pendientes de integración:
   ```powershell
   git log HEAD..origin/main --oneline
   ```
3. *(Opcional)* Si hay cambios críticos o migraciones, inspecciona los archivos modificados:
   ```powershell
   git diff HEAD..origin/main --stat
   ```

#### Fase 3: Integración Delta Segura (Fast-Forward)
1. Si la rama local no tiene commits propios pendientes de push:
   ```powershell
   git pull --ff-only origin main
   ```
2. Si la rama local tiene commits propios que deben integrarse ordenadamente:
   ```powershell
   git pull --rebase origin main
   ```

#### Fase 4: Restauración de Trabajo Aislado (Si aplica)
1. Si se ejecutó `stash` en la Fase 1, recupera los cambios locales:
   ```powershell
   git stash pop
   ```
2. Verifica que no existan conflictos en el working tree:
   ```powershell
   git status -sb
   ```

#### Fase 5: Sincronización de Ecosistema y Dependencias
1. Si los commits entrantes incluyeron modificaciones en `package.json` o `pnpm-lock.yaml`, actualiza las dependencias:
   ```powershell
   pnpm install
   ```

#### Fase 6: Certificación de Estado
1. Confirma que la rama local está en paridad exacta con `origin/main`:
   ```powershell
   git status
   ```

---

### 🛡️ Matriz de Casos Borde y Reglas de Contingencia

| Escenario | Diagnóstico | Acción Correctiva |
|:----------|:------------|:------------------|
| **Divergencia (Diverged)** | Commits locales y remotos separados | Usar `git pull --rebase origin main` para alinear la historia linealmente. |
| **Conflicto en Stash Pop** | Modificaciones colisionan con cambios entrantes | Resolver conflicto en archivos marcados, no abortar con reset destructivo. |
| **Lockfile Desincronizado** | `pnpm-lock.yaml` diverge | Ejecutar `pnpm install` para consolidar el árbol de dependencias. |
