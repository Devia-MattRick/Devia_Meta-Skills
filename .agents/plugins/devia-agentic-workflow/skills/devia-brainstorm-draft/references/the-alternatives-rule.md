# The Alternatives Rule — Estándar de Exploración Obligatoria

Inspirada en el modelo EGM (`feature-spec-standard.md`) y el rigor arquitectónico de DeviaCRM, **The Alternatives Rule** establece que ninguna propuesta técnica es válida si solo presenta una única opción (sesgo de anclaje).

---

## Directiva Canónica

Todo `concepts_brief` **DEBE documentar exactamente 2 o 3 alternativas descartadas** antes de considerar cerrada la fase de ideación o diagnóstico.

### Estructura de Cada Alternativa Descartada

Para cada alternativa se debe registrar:
1. **Nombre / Enfoque Técnico:** ¿Qué estrategia o patrón alternativo se evaluó? (ej. uso de SQLite en disco, implementación en memoria pura, polling HTTP cada 5s, librería externa NPM).
2. **Hipótesis Inicial:** ¿Por qué parecía una buena idea en primera instancia?
3. **Razón Concreta de Rechazo:** ¿Qué límite técnico, cuello de botella empírico o violación arquitectónica provocó su descarte?

---

## Criterios Válidos de Rechazo
- **Sobrecarga de Memoria / CPU:** Medición empírica o complejidad asintótica inaceptable ($O(N^2)$ vs $O(N \log N)$).
- **Vendor Lock-in / Dependencia Frágil:** Dependencia innecesaria de una biblioteca de terceros pesada o con mantenimiento dudoso.
- **Violación de Arquitectura Limpia:** Acoplamiento directo de la capa de dominio con la base de datos o el framework UI.
- **Complejidad Cognitiva Excesiva (Gold Plating):** Solución que introduce 5 capas de abstracción cuando una función pura resuelve el 100% de la necesidad.
- **Riesgo de Regresiones en Cascada:** Afectación colateral a módulos existentes sin garantía de aislamiento.

---

## Anti-Patrones Prohibidos
- ❌ *"No consideramos alternativas porque esta es la forma estándar de hacerlo."*
- ❌ Inventar alternativas deliberadamente absurdas o ridículas para justificar la opción elegida (Straw Man).
- ❌ Rechazar alternativas con adjetivos vagos ("es más fea", "no me gusta") en lugar de razones técnicas comprobables.
