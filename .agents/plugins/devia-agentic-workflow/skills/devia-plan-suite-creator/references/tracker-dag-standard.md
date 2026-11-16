# Estándar de Suite de Planes y Orquestación por DAG: TRACKER-README.md

Cuando un requerimiento técnico abarca múltiples módulos o capas de la arquitectura, `devia-plan-suite-creator` genera una **Suite Modular** gobernada por un **Grafo Acíclico Dirigido (DAG)** plasmado en `docs/plans/<slug>/TRACKER-README.md`.

---

## Estructura Invariable de un TRACKER-README.md

```markdown
# TRACKER SUITE: [Nombre del Requerimiento / Feature]

- **Slug:** `[slug]`
- **Brief Origen:** `docs/briefs/concepts_brief_[slug].md`
- **Git Commit Base:** `[SHA-12]`
- **Estado General:** `[PENDING | IN_PROGRESS | COMPLETED | BLOCKED]`

---

## 1. Grafo de Dependencias (DAG de Ejecución)

```mermaid
flowchart TD
    PLAN-01["PLAN-01: Tipos & Dominio Base"] --> PLAN-02["PLAN-02: Implementación de Servicio"]
    PLAN-01 --> PLAN-03["PLAN-03: Adaptador de Persistencia"]
    PLAN-02 --> PLAN-04["PLAN-04: Controladores & UI"]
    PLAN-03 --> PLAN-04
    PLAN-04 --> PLAN-05["PLAN-05: Tests E2E & Hardening"]
```

---

## 2. Matriz de Planes y Control de Estado

| Plan ID | Archivo de Plan | Capa / Alcance | Dependencias | Score Test | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PLAN-01** | [`PLAN-01_types.md`](PLAN-01_types.md) | Capa 1 Dominio | Ninguna | 95/100 | `[DONE]` |
| **PLAN-02** | [`PLAN-02_service.md`](PLAN-02_service.md) | Capa 2 Casos Uso | PLAN-01 | -- | `[PENDING]` |
| **PLAN-03** | [`PLAN-03_adapter.md`](PLAN-03_adapter.md) | Capa 3 Persistencia | PLAN-01 | -- | `[PENDING]` |
| **PLAN-04** | [`PLAN-04_controllers.md`](PLAN-04_controllers.md) | Capa 4 Interfaces | PLAN-02, PLAN-03 | -- | `[PENDING]` |
| **PLAN-05** | [`PLAN-05_e2e_qa.md`](PLAN-05_e2e_qa.md) | Capa QA & PPV | PLAN-04 | -- | `[PENDING]` |

---

## 3. Reglas de Transición de Estados
- `[PENDING]`: El plan está redactado pero sus dependencias previas aún no están completas.
- `[READY]`: Todas las dependencias previas están en `[DONE]`; el plan puede someterse a `plan-test`.
- `[IN_PROGRESS]`: El plan superó `plan-test` ($\ge 90$) y se está ejecutando en `plan-go`.
- `[DONE]`: El plan fue implementado, validado por `PPV` y certificado con tests en verde.
- `[BLOCKED]`: El plan falló `plan-test` o `PPV`, requiriendo intervención de `plan-fix`.
```
