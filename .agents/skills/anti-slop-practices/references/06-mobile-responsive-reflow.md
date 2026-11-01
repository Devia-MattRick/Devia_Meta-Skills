# Anti-Slop: Especificación de Maquetación Móvil y Reflujo Responsive

> Especificación autoritativa para ingeniería de maquetación adaptable. Parte del Sistema Definitivo Anti-Slop.
> Exige una arquitectura de diseño fluido en todo el espectro de pantallas (desde 320px hasta 4K).

---

## 1. Principio Fundamental: Reflujo, No Compresión

> **El diseño móvil es un diseño distinto e intencional, no la interfaz de escritorio apretada en una caja más estrecha.**
> Una maquetación que simplemente encoge tarjetas y texto hasta que colisionan no tiene ningún diseño móvil real.

---

## 2. Arquitectura de Breakpoints y el Continuo de 3 Estados

### Puntos de Ruptura (Breakpoints) Guiados por Contenido
- **Antipatrón:** Breakpoints basados en modelos de teléfonos (375px, 414px) que quedan desactualizados con cada nuevo dispositivo.
- **Regla:** Los puntos de ruptura se ubican donde el *contenido* comienza a forzarse: cuando las columnas de una tabla pierden legibilidad, las tarjetas se aprietan o la navegación se quiebra torpemente.

### El Continuo de Reflujo en 3 Estados
Nunca diseñes una interfaz binaria de solo dos estados (una columna móvil apilada frente a la cuadrícula de escritorio) que abandone el rango crítico de 600px a 1024px (tablets y laptops compactas) como un accidente visual:
1. **Pantalla Estrecha (< 640px):** Columna única con reflujo natural, espaciado compacto, menú inferior o lateral accesible, objetivos táctiles de 44px.
2. **Lienzo Intermedio (640px - 1024px):** Cuadrícula equilibrada de 2 columnas, tipografía fluida, navegación secundaria integrada.
3. **Lienzo Amplio (> 1024px):** Jerarquía arquitectónica multicolumna, barras laterales persistentes, tablas completas de datos.

---

## 3. Escala, Unidades de Viewport y Tipografía Fluida

### Tipografía Fluida con `clamp()`
Evita tamaños en píxeles fijos que provoquen cortes de palabras o desbordamientos en móvil:
```css
/* Escala de encabezado fluida y armónica entre 360px y 1280px */
h1 {
  font-size: clamp(2rem, 1.2rem + 3.5vw, 3.75rem);
  line-height: 1.15;
}

p.body-lead {
  font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem);
  line-height: 1.6;
}
```

### Unidades de Viewport Dinámico (`dvh`)
- **Antipatrón:** `height: 100vh` en héroes o secciones principales. En navegadores móviles (Safari en iOS, Chrome en Android), `100vh` no descuenta la barra de direcciones ni las herramientas del navegador, provocando que los elementos inferiores queden cortados.
- **Regla:** Usa `min-height: 100dvh` (Dynamic Viewport Height) o permite que los contenedores se dimensionen de forma natural mediante `auto`.

### Registro de Relleno (Padding) en Móvil
Reduce el espaciado vertical de escritorio (p. ej. 128px) entre un 50% y un 65% en móviles (p. ej. 32px a 48px) para evitar que el usuario tenga que desplazarse por desiertos de espacio vacío.

---

## 4. Cuadrículas, Flexbox y Cero Desbordamiento

### Colapso Fluido de Cuadrículas
```css
/* Cuadrícula de tarjetas adaptable con auto-ajuste y cero scroll horizontal */
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
  gap: clamp(1rem, 2vw, 2rem);
}

/* Evitar que elementos hijos provoquen desbordamiento por textos largos o código */
.card-grid > * {
  min-width: 0;
}
```

### Cero Filtraciones de Desplazamiento Horizontal
- Las tablas deben envolverse en un contenedor con scroll horizontal propio y sombras indicadoras, o transformarse en listas de tarjetas en móvil.
- Los elementos multimedia deben especificar `max-width: 100%; height: auto;`.
- **PROHIBIDO:** Aplicar `overflow-x: hidden` en la etiqueta `<body>` para ocultar fallos de diseño. Resuelve el desbordamiento en el elemento hijo que lo origina.

---

## 5. Ergonomía Táctil y Navegación Móvil

### Área Táctil Mínima de 44×44px (R-03)
Cada icono clickeable, botón, enlace y control de formulario en pantallas táctiles debe garantizar una superficie de contacto activa de al menos 44×44 píxeles CSS:
```css
.icon-button {
  min-width: 44px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
```

### Separación Entre Objetivos Táctiles
Los botones y controles contiguos deben conservar al menos 8px de separación física para evitar pulsaciones accidentales con el pulgar.

### Navegación Móvil y Zonas Seguras de Hardware (Safe Area Insets)
Las barras fijas inferiores y encabezados deben respetar las áreas seguras de notch y barra gestual de iOS/Android:
```css
.fixed-bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding-bottom: env(safe-area-inset-bottom, 16px);
  z-index: 100;
}

body {
  /* Evita que la barra inferior tape el pie de página o el último botón */
  padding-bottom: calc(64px + env(safe-area-inset-bottom, 16px));
}
```
