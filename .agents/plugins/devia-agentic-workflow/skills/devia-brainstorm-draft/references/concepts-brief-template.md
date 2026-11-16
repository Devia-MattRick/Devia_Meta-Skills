# CONCEPTS BRIEF: {TITLE}

## 1. Metadata & Control
- **Slug:** `{slug}`
- **Tipo:** `{Feature | Bug-RCA | Refactor | Arquitectura}`
- **Fecha:** `{YYYY-MM-DD}`
- **Base Git Commit:** `{SHA-12}`
- **Estado:** `{Draft | Goldfish-Audited | User-Approved}`
- **Target Files / Modules:**
  - `{ruta/archivo1}`
  - `{ruta/archivo2}`

---

## 2. Catecismo de Heilmeier (Problem & Value Statement)
- **Objetivo en Lenguaje Llano:**
  > {¿Qué intentamos lograr explicado sin jerga técnica, acrónimos oscuros ni suposiciones ocultas?}
- **Estado Actual & Fricciones:**
  > {¿Cómo se resuelve hoy el problema y cuáles son sus limitaciones, cuellos de botella o defectos?}
- **Innovación / Nuevo Enfoque:**
  > {¿Qué tiene de novedoso o diferenciador esta propuesta?}
- **Métricas de Éxito & Criterios de Aceptación:**
  - [ ] `{Métrica o comportamiento verificable 1}`
  - [ ] `{Métrica o comportamiento verificable 2}`
  - [ ] `{Métrica o comportamiento verificable 3}`

---

## 3. Matriz de Contradicciones TRIZ
- **Parámetro a Mejorar:** `{ej. Velocidad de ejecución / Rendimiento / Concurrencia}`
- **Parámetro que se Degrada (Tensión):** `{ej. Consumo de RAM / Complejidad de API / Seguridad}`
- **Principio Inventivo Aplicado:** `{ej. Segmentación / Inversión / Acción Previa / Copia Barata}`
- **Resolución Técnica (Sin Compromisos Mediocres):**
  > {Explicación detallada de cómo se supera la contradicción técnica sin caer en un punto medio degradado.}

---

## 4. The Alternatives Rule (Enfoques Rechazados)
| Enfoque Alternativo | Hipótesis Técnica Evaluada | Razón Empírica del Rechazo |
| :--- | :--- | :--- |
| **Alternativa 1** | `{Descripción técnica}` | `{Evidencia concreta de por qué fue descartada}` |
| **Alternativa 2** | `{Descripción técnica}` | `{Evidencia concreta de por qué fue descartada}` |
| **Alternativa 3 (Opcional)** | `{Descripción técnica}` | `{Evidencia concreta de por qué fue descartada}` |

---

## 5. Fronteras de Clean Architecture & Invariantes
- **Capa Dominio / Entidades:** `{Modelos, tipos fundamentales, invariantes de negocio}`
- **Capa Casos de Uso / Servicios:** `{Orquestación, reglas de aplicación}`
- **Capa Adaptadores / Interfaces:** `{Controladores, repositorios, gateways}`
- **Capa Infraestructura / Frameworks:** `{Librerías externas, persistencia, red}`
- **Invariantes Inquebrantables:**
  - `{Invariante 1: ej. Cero dependencias de framework en el dominio}`
  - `{Invariante 2: ej. Tipos estrictos sin any}`

---

## 6. Diagnóstico y Aislamiento de Falla (Exclusivo para Modo Bug/RCA)
*(Omitir o marcar N/A si el tipo es Feature o Refactor)*
- **Comportamiento Esperado:** `{Qué debería ocurrir}`
- **Comportamiento Observado (Bug):** `{Qué ocurre en realidad}`
- **Comando / Test de Reproducción Mínimo:**
  ```bash
  {comando reproducible}
  ```
- **Análisis de Causa Raíz (5 Whys):**
  1. *¿Por qué falló el sistema?:* `{Respuesta 1}`
  2. *¿Por qué ocurrió eso?:* `{Respuesta 2}`
  3. *¿Por qué no lo previno la validación?:* `{Respuesta 3}`
  4. *¿Por qué el diseño permitió esa condición?:* `{Respuesta 4}`
  5. *Causa Raíz Fundamental:* `{Causa raíz estructural}`
- **Estrategia de Blindaje / Prevención de Regresiones:** `{Qué test o tipo impedirá que vuelva a ocurrir}`

---

## 7. Dictamen de Auditoría Stateless (Goldfish Critique)
- **Fecha de Auditoría:** `{YYYY-MM-DD}`
- **Subagente:** `Goldfish-Critique-01`
- **Puntos Ciegos Identificados:**
  - `{Punto ciego 1}`
  - `{Punto ciego 2}`
- **Ajustes Aplicados en el Brief:**
  - `{Ajuste 1}`
- **Veredicto:** `{APROBADO PARA FASE 2 / REQUIERE REVISIÓN}`
