# Catecismo de Heilmeier para Ingeniería de Software

El Catecismo de George H. Heilmeier (director de DARPA) es el estándar definitivo para formular proyectos e iniciativas de ingeniería de alto impacto, eliminando la jerga vacía y la sobreingeniería.

---

## Las 5 Preguntas Canónicas

### 1. ¿Qué estás intentando hacer?
- **Regla:** Formular el objetivo usando lenguaje común y directo, sin acrónimos, jerga de marketing ni buzzwords (ej. "IA de última generación", "arquitectura ultra-escalable").
- **Prueba de Fuego:** Un desarrollador junior o un stakeholder no técnico debe entender exactamente el resultado final tras leer una sola oración.

### 2. ¿Cómo se hace hoy y cuáles son los límites de la práctica actual?
- **Regla:** Describir con rigor el estado del arte y la solución existente en el repositorio.
- **Evidencia Empírica:** Señalar cuellos de botella específicos (latencia en ms, consumo de RAM, complejidad ciclomatica, fragilidad ante errores, acoplamiento de capas).

### 3. ¿Qué tiene de nuevo este enfoque y por qué creemos que tendrá éxito?
- **Regla:** Identificar la hipótesis central o mecanismo técnico diferenciador (un nuevo algoritmo, inversión de dependencias, paralelismo, compresión de estructuras, tipos estáticos estrictos).
- **Justificación:** ¿Por qué ahora es viable si antes no se hizo?

### 4. ¿A quién le importa y qué diferencia real provocará si se tiene éxito?
- **Regla:** Explicar el impacto tangible en los usuarios, la mantenibilidad del sistema o el negocio.
- **Métricas:** Reducción de tiempos de compilación, cero memory leaks, respuesta <100ms, erradicación de una clase entera de bugs.

### 5. ¿Cuáles son los riesgos y los payoffs?
- **Regla:** Mapear los peores escenarios técnicos (rotura de contratos de API, degradación de rendimiento en caliente, complejidad de migración) y cómo se mitigan preventivamente.

---

## Anti-Patrones Prohibidos
- ❌ *"Vamos a refactorizar para que el código quede más limpio"* (Sin métrica ni dolor claro).
- ❌ *"Implementar una solución state-of-the-art basada en microservicios"* (Jerga vacía).
- ❌ Omitir los límites de la práctica actual asumiendo que "todo lo anterior estaba mal".
