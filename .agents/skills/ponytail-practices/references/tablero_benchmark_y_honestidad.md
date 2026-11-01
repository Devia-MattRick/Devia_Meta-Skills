# Tablero de Benchmarks y Frontera de Honestidad de Ponytail

Registro empírico de rendimiento de Ponytail v5.0 a través de evaluaciones de ingeniería de software con agentes autónomos.

---

## 1. Marcador de Impacto Medido

Evaluado en Claude Code headless (Opus 5.5, esfuerzo por defecto) en 39 tareas de desarrollo de software del mundo real (incorporación de funcionalidades sobre una aplicación real FastAPI + React, corrección de bugs, endurecimiento de seguridad y micro-herramientas), 5 ejecuciones cada una, comparado de forma estricta contra el agente de referencia base sin la skill de Ponytail.

```text
  Marcador de Impacto Ponytail · 39 tareas × 5 ejecuciones · Opus 5.5

  Línea base (Sin Skill)  ████████████████████  100%
  Líneas de código        █████████···········   47%   ▼ -53%
  Tokens de salida        ███████████·········   55%   ▼ -45%
  Coste total de tarea    ███████████████·····   74%   ▼ -26%
  Tiempo de reloj         ████████████········   59%   ▼ -41%
  Pruebas ocultas pasadas 97%  (Línea base: 96%)
  Tests en lógica crítica 98%  (Línea base: 68%)
```

---

## 2. Hallazgos Clave

1. **Menos Código es Código Más Seguro:**
   En las 6 evaluaciones dedicadas a seguridad (inyección SQL, path traversal, tokens falsificados, evasión de rate-limiting, registros CSV malformados y envenenamiento de caché), Ponytail superó el 100% de las pruebas ($30/30$). Eliminar capas superficiales innecesarias reduce drásticamente la superficie de ataque.
2. **Calidad Real sin Métricas de Vanidad:**
   Los agentes convencionales sin skill suelen generar más de 300 líneas de andamiaje y boilerplate especulativo, omitiendo pruebas para la lógica de negocio central. Ponytail entrega la implementación nativa de 10 líneas asegurando a la vez que el $98\%$ de las rutas de riesgo (parsers, transacciones de dinero, bifurcaciones de control) cuenten con un test de regresión automatizado.
3. **Preferencia en Comparación a Ciegas:**
   En evaluaciones independientes a ciegas con desarrolladores, las respuestas producidas bajo el modo Ponytail fueron preferidas por 110 frente a 67 sobre las respuestas sin Ponytail, debido a su legibilidad inmediata y ausencia de código prescindible.

---

## 3. La Frontera de Honestidad (*The Honesty Boundary*)

* **Prohibido inventar ahorros por repositorio:**
   Nunca le digas a un usuario: *"Ponytail te ahorró 412 líneas de código en este proyecto"*. El código que nunca se escribió jamás existió, por lo que no existe una línea base honesta para restar en un repositorio activo.
* **Las métricas reales por proyecto provienen únicamente del libro de deuda:**
   La única métrica per-repo verificable y honesta es el recuento de atajos y simplificaciones deliberadas registrados mediante `/ponytail debt` (`ponytail_debt.py`).
