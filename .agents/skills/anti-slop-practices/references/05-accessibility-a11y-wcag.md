# Anti-Slop: Accesibilidad Humana y Estándares WCAG 2.2

> Especificación autoritativa para ingeniería de interfaces accesibles. Parte del Sistema Definitivo Anti-Slop.
> Reemplaza notas fragmentadas de accesibilidad. Exige cumplimiento estricto del estándar WCAG 2.2 Nivel AA y affordances de interacción accesibles.

---

## 1. Ratios de Contraste y la Fórmula Oficial WCAG

Bajo la regla R-25, las afirmaciones de contraste jamás deben estimarse a ojo ni alucinarse.

### La Fórmula de Contraste (WCAG 2.x)
1. Convierte cada canal RGB al rango $0.0 - 1.0$: $c = \text{hex} / 255$.
2. Linealiza el canal:
   $$\text{si } c \le 0.03928 \implies c_{\text{lin}} = c / 12.92$$
   $$\text{si no } c_{\text{lin}} = \left(\frac{c + 0.055}{1.055}\right)^{2.4}$$
3. Calcula la luminosidad relativa $L$:
   $$L = 0.2126 \cdot R_{\text{lin}} + 0.7152 \cdot G_{\text{lin}} + 0.0722 \cdot B_{\text{lin}}$$
4. Calcula el ratio de contraste entre la luminosidad más clara $L_1$ y la más oscura $L_2$:
   $$\text{Ratio} = \frac{L_1 + 0.05}{L_2 + 0.05}$$

### Umbrales WCAG
- **Texto Normal (< 18px / < 14pt negrita):** Mínimo **4.5:1** (Nivel AA), **7.0:1** (Nivel AAA).
- **Texto Grande ($\ge$ 18px / $\ge$ 14pt negrita):** Mínimo **3.0:1** (Nivel AA), **4.5:1** (Nivel AAA).
- **Elementos UI No Textuales (Bordes, Iconos, Controles):** Mínimo **3.0:1** (Nivel AA).

### Tabla Canónica de Combinaciones de Referencia
Ejecuta `scripts/contrast-check.py --selftest` para verificar contra esta tabla autoritativa:

| Combinación (texto sobre fondo) | Ratio | Texto normal (4.5) | Texto grande (3.0) |
|---|---|---|---|
| Black on white | 21.00 | Pass | Pass |
| White on black | 21.00 | Pass | Pass |
| White on #333333 | 12.63 | Pass | Pass |
| White on #666666 | 5.74 | Pass | Pass |
| #777777 on white | 4.48 | Fail | Pass |
| #777777 on #070707 | 4.50 | Fail | Pass |
| White on #888888 | 3.54 | Fail | Pass |
| White on #999999 | 2.85 | Fail | Fail |
| #555555 on black | 2.82 | Fail | Fail |

*(Nota: #777777 sobre #070707 tiene un ratio exacto de 4.4983:1; al redondearse para mostrarse imprime 4.50, pero falla estrictamente el umbral de 4.5:1 para texto normal).*

---

## 2. Affordances y Patrones de Interacción

### 1. Capa Base de Cursor Tipo Puntero (R-39)
Los resets de CSS (como el preflight de Tailwind) retiran `cursor: pointer` de la etiqueta `<button>`. Aplica esta regla universal en tus estilos base:
```css
a[href], button, summary, select, label[for],
label:has(> input[type="checkbox"], > input[type="radio"]),
[role="button"], [role="link"], [role="tab"], [role="menuitem"], [role="option"], [role="switch"],
input[type="checkbox"], input[type="radio"], input[type="file"],
input[type="submit"], input[type="button"], input[type="reset"], input[type="range"], input[type="color"] {
  cursor: pointer;
}

:disabled, [aria-disabled="true"] {
  cursor: not-allowed;
}
```

### 2. Trampa de Foco en Modales (R-32)
> **Jerarquía Normativa (Nativo Primero):** Para todos los diálogos modales estándar, utiliza primero el elemento HTML nativo `<dialog>` con `dialog.showModal()` (el navegador gestiona nativamente el atrapamiento de foco, `::backdrop`, la tecla `Escape` y la capa superior *top-layer*; ver [12-lean-engineering-ponytail.md](12-lean-engineering-ponytail.md) §5.1). Reserva el helper manual `trapFocus()` a continuación únicamente como fallback para contenedores interactivos no-`<dialog>` (drawers laterales, menús móviles o popovers custom):
```js
function trapFocus(modal, onClose) {
  const focusable = modal.querySelectorAll(
    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
  );
  if (focusable.length === 0) return () => {};

  const first = focusable[0];
  const last = focusable[focusable.length - 1];

  function onKeydown(e) {
    if (e.key === 'Escape') return onClose();
    if (e.key !== 'Tab') return;
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  modal.addEventListener('keydown', onKeydown);
  first.focus();
  return () => modal.removeEventListener('keydown', onKeydown);
}
```

### 3. Enlace de Salto Accesible (Skip Link)
```html
<a href="#main-content" class="skip-link">Saltar al contenido principal</a>
<header>...</header>
<main id="main-content" tabindex="-1">...</main>
```
```css
.skip-link {
  position: absolute;
  top: -40px;
  left: 0;
  background: #000;
  color: #fff;
  padding: 8px 16px;
  z-index: 999;
  transition: top 0.1s ease;
}
.skip-link:focus {
  top: 0;
}
```

### 4. Etiquetas de Formulario y Anuncio de Errores
```html
<div class="field" aria-live="polite">
  <label for="work-email">Correo Electrónico de Trabajo</label>
  <input type="email" id="work-email" name="email"
         aria-invalid="true" aria-describedby="email-error" required>
  <p id="email-error" class="error-msg" role="alert">
    Por favor ingresa un correo de trabajo válido (nombre@empresa.com).
  </p>
</div>
```

### 5. Alternativa para Movimientos de Arrastre (WCAG 2.5.7)
Cada gesto de arrastrar debe ofrecer una alternativa de clic con un solo puntero o botones:
```html
<ul class="task-list">
  <li>
    <span>Desplegar Release Candidate</span>
    <button aria-label="Mover tarea arriba">↑</button>
    <button aria-label="Mover tarea abajo">↓</button>
  </li>
</ul>
```

### 6. Patrón de Pestañas ARIA (Tabs)
```html
<div role="tablist" aria-label="Vistas del Proyecto">
  <button role="tab" id="tab-overview" aria-selected="true" aria-controls="panel-overview">Resumen</button>
  <button role="tab" id="tab-analytics" aria-selected="false" aria-controls="panel-analytics" tabindex="-1">Analíticas</button>
</div>
<div role="tabpanel" id="panel-overview" aria-labelledby="tab-overview">...</div>
<div role="tabpanel" id="panel-analytics" aria-labelledby="tab-analytics" hidden>...</div>
```

---

## 3. Matriz de Criterios Clave WCAG 2.2

| Criterio | Nivel | Descripción y Exigencia Anti-Slop |
| :--- | :--- | :--- |
| **1.1.1 Contenido No Textual** | A | Toda imagen con significado exige un `alt` descriptivo; imágenes decorativas requieren `alt=""`. |
| **1.4.3 Contraste (Mínimo)** | AA | 4.5:1 texto normal, 3.0:1 texto grande. Verificado mediante `contrast-check.py`. |
| **1.4.4 Ajuste de Tamaño de Texto** | AA | El texto debe ampliarse al 200% sin scroll horizontal ni recortes de contenedor. |
| **1.4.11 Contraste No Textual** | AA | Los bordes visuales de inputs, botones e indicadores de estado deben lograr 3:1 frente al fondo. |
| **2.1.1 Teclado** | A | Toda funcionalidad del usuario debe ser operable por teclado sin necesidad de ratón. |
| **2.1.2 Sin Trampas para Teclado** | A | El foco nunca debe quedar atrapado en un elemento sin posibilidad de salir con Escape o Tab. |
| **2.4.7 Foco Visible** | AA | El indicador de foco debe ser claramente perceptible en todos los temas visuales. |
| **2.4.11 Foco No Oculto** | AA | Los controles enfocados no deben quedar tapados por barras fijas o teclados virtuales. |
| **2.5.7 Movimientos de Arrastre** | AA | Las acciones de drag-and-drop deben contar con botones o clics alternativos equivalentes. |
| **2.5.8 Tamaño de Objetivo Táctil** | AA | Objetivos de al menos 24×24px (Anti-Slop R-03 eleva el estándar a **44×44px**). |
