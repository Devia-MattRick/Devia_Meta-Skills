# Anti-Slop: Especificación de Microcopy de UI y Delimitación SSOT

> Especificación canónica para textos de interfaz, microcopy de controles interactivos y delimitación de fronteras de autoridad.
> Parte del Sistema Definitivo Anti-Slop para Ingeniería FullStack y Diseño de UI.

---

## 1. Contrato Canónico de Delegación SSOT

Para evitar duplicaciones y preservar la cohesión arquitectónica del repositorio, se establece una división estricta de dominios:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      MATRIZ DE COMPETENCIA Y SSOT                      │
├────────────────────────────────┬───────────────────────────────────────┤
│ anti-slop-practices            │ Microcopy de componentes de interfaz  │
│ (Esta Skill)                   │ (botones, CTAs, pills, tooltips,      │
│                                │ modales, navegación, tags, inputs).   │
├────────────────────────────────┼───────────────────────────────────────┤
│ humanizer-unslop               │ Prosa general, artículos, redacción   │
│ (SSOT Delegado)                │ de landing pages, documentación,      │
│                                │ Prueba del Horóscopo, dejos de IA y   │
│                                │ Sistema Cuantificable de Slop Score.  │
└────────────────────────────────┴───────────────────────────────────────┘
```

> [!IMPORTANT]
> **Delegación Mandatoria:**
> Toda redacción editorial extensa, artículos de fondo, documentación técnica, eliminación de dejos sintéticos de IA en párrafos y cálculo del Slop Score cuantitativo (0-5 / 6-12 / 13+) debe gobernarse obligatoriamente por la skill [`humanizer-unslop`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/humanizer-unslop/SKILL.md).

---

## 2. Las Reglas Canónicas de Microcopy de Interfaz

En el diseño y maquetación de interfaces gráficas, el microcopy debe operar como una herramienta funcional de orientación y acción, libre de adornos o ambigüedades:

### Regla 1: Llamadas a la Acción (CTAs) Específicas de la Acción (R-15)
- **Prohibido:** Botones genéricos de baja señal como *"Empezar"*, *"Saber más"*, *"Descubre más"*, *"Continuar"* (salvo en asistentes de varios pasos).
- **Obligatorio:** Verbos y sustantivos que declaren exactamente qué ocurrirá a continuación:
  - ❌ *Slop:* `[ Empezar ]`
  - ✅ *Artesanía:* `[ Descargar v2.4 para macOS ]`
  - ❌ *Slop:* `[ Saber más ]`
  - ✅ *Artesanía:* `[ Ver diff del esquema ]`
  - ❌ *Slop:* `[ Probar ahora ]`
  - ✅ *Artesanía:* `[ Iniciar prueba de 14 días sin tarjeta ]`

### Regla 2: Erradicación del Guion Largo en Textos de UI (R-02)
- El guion largo (`—`) queda terminantemente prohibido en cualquier texto generado para botones, tooltips, etiquetas, títulos de tarjetas o modales.
- Utiliza comas, dos puntos, puntos seguidos o paréntesis limpios.
  - ❌ *Slop:* `Configuración — Solo administradores`
  - ✅ *Artesanía:* `Configuración: solo administradores`

### Regla 3: Convenciones Tipográficas y Sentence Case
- **Sentence Case Obligatorio:** En botones, menús y títulos de formularios, solo lleva mayúscula la primera palabra y los nombres propios (`Guardar cambios`, nunca `Guardar Cambios`).
- **Cero Puntos Finales:** Prohibido colocar punto final en etiquetas cortas, botones, badges, pills y tooltips de una sola línea.
- **Números Tabulares:** Todo indicador numérico en stat cards, dashboards o tablas debe utilizar la clase CSS `tabular-nums` para evitar saltos visuales al cambiar de valor.

### Regla 4: Marcadores Transparentes en Lugar de Cifras Ficticias (R-17, R-23, R-38)
- Al diseñar componentes sin datos reales de backend, está prohibido inventar métricas exactas (*"47.3% más rápido"* o *"10,000+ usuarios"*).
- Emplea marcadores honestos y transparentes:
  - `[REAL DATA]` para estadísticas pendientes de medición.
  - `[LOGO]` para marcas aliadas pendientes de confirmación.
  - `Próximamente` para módulos en desarrollo.

---

## 3. Higiene en Cromo, Navegación y Diálogos

1. **Erradicación de Emojis en Navegación (R-04):** Prohibido iniciar pestañas o menús con emojis decorativos (🚀, 💡, ⚙️, 🔥). Emplear iconos SVG de línea sobrios (16–18px, trazo 1.5px).
2. **Cero Saludos Conversacionales:** Eliminar saludos genéricos de bienvenida en cabeceras de dashboards (`"Welcome back 👋"`, `"¡Hola de nuevo!"`). Reemplazar por el estado actual o contexto del espacio de trabajo (`"Proyecto Alpha / Producción"`).
3. **Cero Testimonios Ficticios (R-18):** En componentes de prueba social o carruseles, prohibido incluir avatares generados por IA o citas atribuidas a personas u organizaciones inventadas. Si no hay testimonios reales, omitir el componente.
