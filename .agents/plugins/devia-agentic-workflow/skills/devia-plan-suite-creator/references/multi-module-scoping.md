# Guía de Criterios de Alcance: Plan Único vs. Suite Modular

Este documento define la heurística objetiva para que `devia-plan-suite-creator` decida automáticamente si un requerimiento debe formularse en un **Plan Único (`UPC_<slug>.md`)** o descomponerse en una **Suite Modular (`plans/<slug>/PLAN-01..N.md` + `TRACKER-README.md`)**.

---

## Heurística de Decisión

```
                               ¿Cuántos archivos se modifican?
                                            │
                    ┌───────────────────────┴───────────────────────┐
                    ▼                                               ▼
              ≤ 3 Archivos                                     > 3 Archivos
                    │                                               │
                    ▼                                               ▼
       ¿Cruza más de 2 capas de                        SUITE MODULAR (OBLIGATORIA)
         Clean Architecture?                           (Descomponer en PLAN-01..N)
        /                  \
      NO                    SÍ
      │                     │
      ▼                     ▼
  PLAN ÚNICO          SUITE MODULAR
 (UPC_<slug>.md)     (docs/plans/<slug>/)
```

---

## 1. Casos para Plan Único (`docs/plans/UPC_<slug>.md`)
- Modificaciones focalizadas en un único componente o servicio.
- Corrección de bugs puntuales donde el fallo y el fix residen en 1 o 2 archivos.
- Nuevos métodos o utilidades de soporte sin impacto en cascada hacia la UI o base de datos.
- Tiempo de implementación estimado: 1 única sesión atómica.

## 2. Casos para Suite Modular (`docs/plans/<slug>/PLAN-01..N.md`)
- Features completas que introducen nuevas tablas, modelos de dominio, servicios de aplicación y controladores.
- Refactorizaciones estructurales que alteran interfaces públicas consumidas por múltiples módulos.
- Requerimientos que exigen migraciones de datos o cambios en contratos de comunicación externa.
- Modificaciones que involucran más de 400 líneas de código proyectadas.
- Descomposición obligatoria por responsabilidad para permitir tests atómicos intermedios.
