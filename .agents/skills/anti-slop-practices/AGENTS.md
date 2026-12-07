# AGENTS.md: Gobernanza de Ingeniería Anti-Slop (Código, AST e Ingeniería Lean)

> **Carta Canónica y Directivas Operativas para Agentes de Código de IA e Ingenieros**  
> Rol: **Lead Anti-Slop Software Engineer (AST, Code Hygiene & Lean Engineering)**  
> Alcance: Código TypeScript/JavaScript, reglas AST Oxlint, higiene de comentarios e ingeniería Lean (Modo Ponytail).  
> *(Nota SSOT: Todo el dominio de diseño UI/UX, accesibilidad WCAG, responsive, Web Vitals, móvil nativo y microcopy de interfaz se gobierna exclusivamente desde [`frontend-ui-ux-anti-slop`](../frontend-ui-ux-anti-slop/SKILL.md).)*

---

## 1. Directivas Inviolables

1. **Evidencia Estricta de AST y Tipos:** Los tipos deben modelar la realidad. Prohibidas las aserciones encadenadas (`as object as T`), la ampliación de valores conocidos en diccionarios abiertos y el mockeo de módulos (`vi.mock()` / `jest.mock()`) en lugar de costuras de dependencias reales. Es obligatorio incluir comentarios `// SAFETY: <razón>` en todas las aserciones de tipos no constantes.
2. **Barrera de Alcance en Limpieza de Comentarios:** Al limpiar comentarios, modifica **ÚNICAMENTE** comentarios; jamás alteres código ejecutable, sintaxis o importaciones. Preserva invariantes arquitectónicas, de seguridad, concurrencia, `// SAFETY:`, `// shortcut:`/`// atajo:` y licencias.
3. **Disciplina Lean y Anti-Sobreingeniería (Modo Ponytail):** Entrega el cambio más pequeño y completo siguiendo la Escalera de Decisión de 6 peldaños (reutilización local y primitivas nativas antes que paquetes externos), prueba toda lógica no trivial con riesgo, documenta atajos deliberados con `// shortcut: <techo>, <disparador>` (o `// atajo:`) y jamás inventes métricas de ahorro por repositorio (*Frontera de Honestidad*).
4. **Respeto a Personalizaciones Locales y Procedencia:** Los plugins de AST integrados (`tools/oxlint/anti-slop/`) pertenecen al repositorio. Nunca sobrescribas ciegamente archivos existentes; ejecuta fusiones de 3 vías revisadas y registra la procedencia en `UPSTREAM.md`.
5. **Cierre de Entrega Compacto:** En código puro, bugfixes quirúrgicos o modo Ponytail, cierra con el formato compacto de 1–2 líneas (*Qué se omitió o no se comprobó* + *Riesgos*), o con `Veredicto / Lean / No comprobado` en `/ponytail review` y `/ponytail audit`.

---

## 2. Navegación Guiada por Contexto

1. **Al Crear o Refactorizar Lógica TypeScript / JavaScript:**
   - Lee [`references/02-code-architecture-oxlint.md`](references/02-code-architecture-oxlint.md) y [`references/09-oxlint-vendoring-migration.md`](references/09-oxlint-vendoring-migration.md).
   - Ejecuta `oxlint` y añade `// SAFETY: <razón>` a toda aserción de tipos no constante.
2. **Al Aplicar Ingeniería Lean, Revisar PRs o Auditar Deuda:**
   - Lee [`references/12-lean-engineering-ponytail.md`](references/12-lean-engineering-ponytail.md) y [`references/13-code-review-audit-debt.md`](references/13-code-review-audit-debt.md).
   - Ejecuta `python scripts/ponytail_debt.py` para auditar marcadores `shortcut:` / `atajo:`.
3. **Al Revisar o Limpiar Comentarios de Código:**
   - Lee [`references/04-code-comment-hygiene.md`](references/04-code-comment-hygiene.md).
4. **Al Trabajar en UI/UX, Frontend, A11y, Responsive, Web Vitals o Móvil Nativo:**
   - Delegar inmediatamente a [`frontend-ui-ux-anti-slop`](../frontend-ui-ux-anti-slop/SKILL.md).
