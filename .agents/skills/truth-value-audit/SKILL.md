---
name: truth-value-audit
description: Auditoría forense recursiva y sincronización integral de todo el repositorio, contrastando empíricamente la realidad técnica del código contra la documentación, especificaciones, skills de agentes y fuentes únicas de verdad (SSOT).
---

# Truth Value Audit — Sincronización y Auditoría Forense de Repositorio

Actúa como Senior Staff Architect & Principal Quality Engineer en este repositorio.

Tu misión es ejecutar una AUDITORÍA FORENSE RECURSIVA Y SINCRONIZACIÓN INTEGRAL de todo el repositorio, contrastando empíricamente la realidad técnica del código contra la documentación, especificaciones, habilidades/skills de agentes y fuentes únicas de verdad (SSOT).

Debes operar bajo el principio rector: "Solo el código y los tests ejecutables describen hechos; cualquier documento que los contradiga es falso o está desactualizado".

Ejecuta el trabajo de forma rigurosa y secuencial en 5 fases:

---

### FASE 1: INVENTARIO RECURSIVO Y LECTURA ESTRUCTURAL
1. Inspecciona recursivamente la topología del repositorio:
   - Configuración y dependencias (package.json, pyproject.toml, Cargo.toml, go.mod, etc.).
   - Documentación y arquitectura (README, /docs, SSOTs, ADRs, RFCs, directivas de gobernanza como AGENTS.md).
   - Entorno agéntico y flujos (skills, tools, rules, plugins, prompts, hooks).
   - Superficie de código productivo y baterías de pruebas (unitarias, integración, e2e, caos, estrés).
2. Mapea las capacidades declaradas, contratos de interfaces/herramientas, versiones de stack, denominadores métricos (conteo de tests, herramientas, endpoints) y políticas de seguridad/calidad.

---

### FASE 2: VERIFICACIÓN EMPÍRICA (PRUEBA DE REALIDAD EN VIVO)
1. Ejecuta de forma limpia y reproducible todos los mecanismos de verificación del proyecto (utilizando el gestor de paquetes canónico del repositorio):
   - Linters estáticos y reglas de higiene/anti-slop.
   - Compilación estricta y chequeo estático de tipos (typecheck).
   - Suites completas de pruebas unitarias, de integración y de estrés.
   - Scripts o gates de paridad, diagnósticos de salud (doctor) y chequeos de integridad de esquemas.
   - Proceso de build para producción.
2. Captura los resultados reales y frescos: tiempos de ejecución, número exacto de pruebas exitosas/fallidas, violaciones presupuestarias (memoria, bytes de wire contract, tamaño de bundles) y códigos de salida (exit codes).

---

### FASE 3: IDENTIFICACIÓN Y MAPEO DE DIVERGENCIAS
Compara rigurosamente la verdad empírica obtenida en la Fase 2 contra las declaraciones de la Fase 1:
- ¿Hay tests rotos, aserciones frágiles o presupuestos técnicos excedidos?
- ¿Existen herramientas, endpoints, módulos o capacidades implementadas que no están documentadas o tienen contratos desactualizados?
- ¿Hay métricas desincronizadas en la documentación (ej. conteos de herramientas, cantidad de tests, umbrales de cobertura obsoletos)?
- ¿Hay discrepancias entre esquemas de serialización/red y esquemas internos en memoria?
- ¿Existen enlaces rotos, rutas inválidas o terminología contradictoria entre documentos hermanos o skills?

---

### FASE 4: SANEAMIENTO ESTRATÉGICO Y QUIRÚRGICO (ROOT-CAUSE FIX)
1. Erradica la causa raíz de cualquier falla técnica en el código antes de alterar la documentación para "hacerla pasar":
   - Prohibido parchar síntomas, silenciar errores con try/catch vacíos o relajar aserciones sin justificación técnica demostrable.
   - Si un contrato o modelo creció y desborda un presupuesto wire format o cuota, refactoriza hacia una proyección compacta preservando compatibilidad y tipado.
2. Sincroniza atómicamente toda la documentación (README, SSOTs, Skills, directivas):
   - Refleja fielmente las capacidades actuales, parámetros, restricciones y metodologías reales.
   - Actualiza métricas a los valores exactos verificados en la Fase 2.
3. Re-ejecuta la totalidad de pruebas, verificadores de tipo y builds para garantizar CERO REGRESIONES y paridad al 100%.

---

### FASE 5: INFORME DE AUDITORÍA Y CALIDAD
Presenta al final de tu respuesta un reporte de calidad estructurado que incluya:
1. Matriz de Evidencia Empírica: comando ejecutado → resultado fresco → estado confirmado.
2. Hallazgos y Causa Raíz (RCA): qué divergencia existía, por qué se produjo y qué solución quirúrgica se aplicó.
3. Lecciones Aprendidas de Arquitectura: patrones identificados que deben preservarse o evitarse.
4. Inventario de Archivos Modificados: listado explícito de rutas modificadas con su justificación técnica.
