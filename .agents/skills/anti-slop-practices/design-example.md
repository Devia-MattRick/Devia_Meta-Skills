# Especificación de Diseño: Dashboard Financiero "Ember"

> **Guía Técnica de Replicación Visual Basada en Captura Real**  
> Documento exhaustivo para replicar con fidelidad milimétrica el panel de control de analítica financiera y facturación B2B (*Ember Dashboard*) visualizado en la imagen.  
> Este diseño constituye el estándar de referencia de **artesanía visual anti-slop**: cromo silencioso (*Quiet Chrome*), jerarquía tipográfica estricta, geometría de radios anidados y concentración deliberada del color en momentos clave del contenido (*Moments*).

---

## 1. Ficha Técnica y Anatomía Visual de la Imagen

La imagen presenta una aplicación de escritorio estructurada en dos paneles maestros dentro de un marco de esquinas redondeadas sobre fondo neutro:

```
┌─────────────────────────┬────────────────────────────────────────────────────────┐
│  SIDEBAR (260px)        │  CANVAS PRINCIPAL                                      │
│                         │                                                        │
│  [Logo] Ember      [|]  │  ⊞ Overview                                            │
│  [🔍 Search       ⌘ K]  │  October 2026                                          │
│                         │                                                        │
│  Navigation             │  ┌──────────────────────┬──────────────────────┐       │
│  ⊞ Overview (Activo)    │  │ Paid this month      │ Overdue              │       │
│  ✉ Inbox             12 │  │ $48,210    [💳 💳]   │ 07                   │       │
│  ▤ Projects           ˅ │  │ +12% vs last month   │ 3 fewer              │       │
│  👥 Customers         ˅ │  └──────────────────────┴──────────────────────┘       │
│  📄 Invoices          ˅ │                                                        │
│  📈 Reports             │  ┌─────────────────────────────────────────────┐       │
│                         │  │ Revenue                                     │       │
│  Plans                  │  │ $124,860                                    │       │
│  🟡 Enterprise       18 │  │ 4.2% ↑ vs September                         │       │
│  🟢 Business         64 │  │                                             │       │
│  🔵 Pro             210 │  │     /\/\ (5 Curvas Gaussianas de Color)     │       │
│  🟣 Starter         480 │  │ ───0─────────────────────────────────────── │       │
│  🟣 Free           1.2k │  │     \/\/ (Curvas Espejadas Gris Neutro)     │       │
│                         │  └─────────────────────────────────────────────┘       │
└─────────────────────────┴────────────────────────────────────────────────────────┘
```

---

## 2. Desglose Forense Elemento por Elemento

### 2.1. Panel Lateral (Sidebar Izquierdo)
- **Cabecera de Marca:**
  - **Logo:** Glifo blanco geométrico y minimalista de dos hojas/semilla en forma de llama estilizada (~16×16px).
  - **Nombre de Marca:** Texto `Ember` en tipografía sans-serif limpia, color `#ededed`, tamaño 15px, peso 500.
  - **Control de Colapso:** Icono de panel dividido `[|]` alineado a la derecha en color atenuado (`#73737a`), tamaño 14px.
- **Caja de Búsqueda (Search Box):**
  - Contenedor elevado con fondo `#1a1a1d`, borde capilar `1px solid rgba(255,255,255,0.06)`, altura fija de 36px y radio de 8px.
  - Icono de lupa de 14px en trazo delgado a la izquierda (`#73737a`).
  - Placeholder: `Search` en `#73737a`, tamaño 13px, alineación vertical exacta.
  - Atajo de teclado: Dos keycaps independientes con fondo `#222226`, borde sutil y texto monocromo: `<kbd>⌘</kbd>` `<kbd>K</kbd>` (11px, fuente monoespaciada).
- **Sección 1: "Navigation":**
  - Etiqueta de sección: `Navigation` en *sentence case* estricto (cero mayúsculas forzadas), tamaño 11.5px, peso 400, color `#73737a`. Margen superior de 24px, inferior de 8px.
  - **Ítem Activo (`Overview`):**
    - Contenedor con fondo elevado `#232326`, borde perimetral `1px solid rgba(255,255,255,0.08)` y radio de 8px.
    - Resalte superior (*top highlight*): `box-shadow: inset 0 1px 0 rgba(255,255,255,0.12)`.
    - Icono: Cuadrícula de 4 cuadrados (`⊞`) en trazo fino 1.5px, color blanco `#ededed`.
    - Texto: `Overview` en `#ededed`, peso 500, tamaño 14px.
  - **Ítems Inactivos (`Inbox`, `Projects`, `Customers`, `Invoices`, `Reports`):**
    - Color de texto e icono: `#a1a1a6` en reposo; transición a `#ededed` al interactuar.
    - Altura de fila: 34px, padding horizontal de 10px, gap de 2px entre filas.
    - Iconos de línea coherentes (16px, trazo 1.5px).
    - `Inbox` cuenta con un indicador numérico tabular `12` en `#73737a` alineado a la derecha.
    - `Projects`, `Customers` e `Invoices` cuentan con un chevron discreto `˅` a la derecha indicando submenú.
- **Sección 2: "Plans":**
  - Etiqueta de sección: `Plans` en `#73737a`, con idéntico ritmo vertical (24px arriba, 8px abajo).
  - 5 filas de categorías donde cada cohorte posee un punto de color (*status dot*) de 7px de diámetro:
    1. **Enterprise:** Punto dorado cálido (`#f5c451`) — Contador: `18`
    2. **Business:** Punto verde menta/esmeralda (`#34d399`) — Contador: `64`
    3. **Pro:** Punto azul cielo/cobalto (`#38bdf8`) — Contador: `210`
    4. **Starter:** Punto rosa coral (`#f472b6`) — Contador: `480`
    5. **Free:** Punto lavanda/violeta suave (`#a78bfa`) — Contador: `1.2k`
  - **Alineación:** Todos los números están anclados rígidamente a la misma guía vertical derecha con tipografía tabular (`tabular-nums`).

---

### 2.2. Área de Contenido Principal (Canvas Derecho)
- **Migas de Pan / Contexto:**
  - Fila superior con icono pequeño `⊞` y texto `Overview` en color secundario `#a1a1a6` (13px), situando la pantalla en la arquitectura de la app.
- **Titular de Período Temporal:**
  - Encabezado tipográfico bimodal: `October 2026`.
  - `October`: Tamaño 32px, peso 500, color blanco `#ededed`.
  - `2026`: Tamaño 32px, peso 400, color atenuado `#73737a`.
  - Cero signos de exclamación, cero saludos de IA como "Welcome back Damir! 👋". El contexto cronológico es el título.
- **Fila Superior de Stat Cards:**
  - **Tarjeta 1: "Paid this month"**
    - Contenedor: Fondo `#18181b`, borde perimetral capilar `rgba(255,255,255,0.08)`, radio exterior de 16px, padding de 22px.
    - Bloque de texto:
      - Etiqueta: `Paid this month` en `#a1a1a6` (13px).
      - Cifra principal: `$48,210` en `#ededed`, tamaño 30px, peso 500, espaciado numérico tabular (`tabular-nums`).
      - Delta comparativo: `+12%` en verde semántico `#4cc38a` (peso 500), seguido de `vs last month` en `#73737a`.
    - **Momento Físico (Asset Real):**
      - Dos tarjetas de crédito corporativas en acabado negro mate superpuestas con perspectiva isométrica sutil.
      - Tarjeta frontal inclinada (~5°), con chip metálico dorado/plateado en relieve, logo sutil de red de pagos y número enmascarado grabado: `**** **** 4821`.
      - Tarjeta trasera asomando con sombra de contacto suave (`drop-shadow(0 14px 28px rgba(0,0,0,0.5))`).
  - **Tarjeta 2: "Overdue"**
    - Etiqueta: `Overdue` en `#a1a1a6`.
    - Cifra principal: `07` en `#ededed`, tamaño 30px, peso 500, cifras tabulares con cero inicial.
    - Delta comparativo: `3 fewer...` en verde semántico `#4cc38a`.
- **Tarjeta Principal de Analítica: "Revenue" (El Momento Dominante)**
  - Ocupa el ancho total del área de trabajo, con fondo `#18181b` y radio de 16px.
  - Cabecera de la tarjeta:
    - Etiqueta: `Revenue` en `#a1a1a6` (13px).
    - Cifra principal: `$124,860` en `#ededed`, tamaño 30px, peso 500, cifras tabulares.
    - Delta: `4.2% ↑ vs September` (flecha e incremento en verde `#4cc38a`, referencia en `#73737a`).
  - **El Gráfico de Campanas Gaussianas:**
    - **Eje Cero:** Línea horizontal central continua con una sutil línea capilar blanca al 8%.
    - **5 Curvas Superiores de Color (Activas):**
      - Curvas bezier perfectamente suavizadas que nacen en el eje horizontal en agosto (`Aug`), alcanzan su cúspide simétrica en octubre (`Oct`) y descienden a cero en diciembre (`Dec`).
      - **Curva 1 (Cúspide máxima):** Dorado cálido `#f5c451` con un sutil resplandor perimetral (filtro gaussiano difuso de 3px). Representa el plan **Enterprise**.
      - **Curva 2:** Verde esmeralda `#34d399` (plan **Business**).
      - **Curva 3:** Azul cielo `#38bdf8` (plan **Pro**).
      - **Curva 4:** Rosa magenta `#f472b6` (plan **Starter**).
      - **Curva 5:** Violeta suave `#a78bfa` (plan **Free**).
    - **Curvas Inferiores Espejadas (Comparativa Histórica Neutral):**
      - Cuatro curvas invertidas por debajo del eje cero que proyectan una silueta en espejo hacia abajo.
      - Renderizadas **estrictamente en escala de grises neutros** (`#2e2e34`, `#3d3d46`, `#4d4d57`, `#5e5e6c`) con trazo de 1.5px. Cero color abajo: la neutralidad preserva la jerarquía visual de las series superiores.
    - **Eje Y (Vertical Izquierdo):**
      - Valores: `160k`, `120k`, `80k`, `40k`, `0`, y bajo el eje cero: `40k`, `80k`, `120k`.
      - Tipografía monoespaciada o con cifras tabulares, tamaño 11px, color `#73737a`.
    - **Eje X (Horizontal Inferior):**
      - Meses: `Aug`, `Sep`, `Oct`, `Nov`, `Dec`, `Jan` distribuidos equidistantemente en `#73737a`.

---

## 3. Tokens Exactos de Diseño (CSS Custom Properties)

Para replicar este diseño en cualquier proyecto (Tailwind, Vanilla CSS o CSS-in-JS), utiliza estos valores exactos:

```css
:root {
  /* ==========================================================================
     Superficies y Cromo (Quiet Graphite Dark Ramp)
     ========================================================================== */
  --bg-app:        #0f0f10; /* Fondo general detrás del marco */
  --bg-sidebar:    #111113; /* Fondo de la barra lateral */
  --bg-canvas:     #141416; /* Fondo del área de contenido */
  --bg-card:       #18181b; /* Fondo de las tarjetas de métricas y gráfico */
  --bg-raised:     #202024; /* Fondo de la fila activa en navegación */
  --bg-input:      #19191c; /* Fondo de la barra de búsqueda */
  --bg-keycap:     #232327; /* Fondo de teclas de atajo */

  /* ==========================================================================
     Líneas Capilares, Resaltes y Sombras
     ========================================================================== */
  --border-hairline: rgba(255, 255, 255, 0.08); /* Borde sutil al 8% */
  --border-subtle:   rgba(255, 255, 255, 0.05); /* Separador de sidebar */
  --border-raised:   rgba(255, 255, 255, 0.10); /* Borde de ítem activo */
  --highlight-top:   inset 0 1px 0 rgba(255, 255, 255, 0.12); /* Brillo superior */
  --shadow-card:     0 20px 40px rgba(0, 0, 0, 0.45); /* Sombra de tarjeta 3D */

  /* ==========================================================================
     Tipografía y Roles de Texto
     ========================================================================== */
  --text-primary:   #ededed; /* Títulos, cifras principales, textos activos */
  --text-secondary: #a1a1a6; /* Etiquetas de tarjetas, ítems inactivos */
  --text-muted:     #73737a; /* Año de cabecera, etiquetas de sección, ejes */
  --text-green:     #4cc38a; /* Deltas positivos y métricas favorables */

  /* ==========================================================================
     Paleta de Cohortes / Planes (Moments Palette)
     ========================================================================== */
  --plan-enterprise: #f5c451; /* Dorado ámbar (curva superior + dot) */
  --plan-business:   #34d399; /* Verde esmeralda */
  --plan-pro:        #38bdf8; /* Azul cian */
  --plan-starter:    #f472b6; /* Rosa magenta */
  --plan-free:       #a78bfa; /* Lavanda violeta */

  /* Curvas Espejadas Neutras */
  --curve-mirror-1:  #303036;
  --curve-mirror-2:  #3d3d46;
  --curve-mirror-3:  #4a4a54;
  --curve-mirror-4:  #5a5a66;

  /* ==========================================================================
     Geometría de Radios Anidados (Nested Radii)
     ========================================================================== */
  --radius-card:    16px; /* Contenedores exteriores de tarjetas */
  --radius-active:   8px; /* Fila activa interior (16px - 8px = 8px) */
  --radius-input:    8px; /* Barra de búsqueda */
  --radius-keycap:   4px; /* Teclas ⌘ y K */
}
```

---

## 4. Implementación Completa en Código (HTML & CSS Puro)

Este bloque de código contiene la réplica estructural completa, lista para abrirse en un navegador o integrarse en un componente React / Vue / Angular.

```html
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ember Dashboard — Anti-Slop Reference</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background-color: #0c0c0d;
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      color: #ededed;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      padding: 24px;
      -webkit-font-smoothing: antialiased;
    }

    .tabular {
      font-variant-numeric: tabular-nums;
      font-feature-settings: "tnum";
    }

    /* Marco Principal de la Aplicación */
    .app-frame {
      display: flex;
      width: 100%;
      max-width: 1060px;
      min-height: 840px;
      background-color: #141416;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 40px 90px rgba(0, 0, 0, 0.6);
    }

    /* ==========================================================================
       Sidebar Izquierdo (260px)
       ========================================================================== */
    .sidebar {
      width: 260px;
      background-color: #111113;
      border-right: 1px solid rgba(255, 255, 255, 0.06);
      padding: 20px 16px;
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
    }

    .brand-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 32px;
      margin-bottom: 18px;
    }

    .brand-title {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 15px;
      font-weight: 500;
      color: #ededed;
    }

    .brand-mark {
      width: 18px;
      height: 18px;
      fill: #ededed;
    }

    .sidebar-collapse-btn {
      background: transparent;
      border: none;
      color: #73737a;
      cursor: pointer;
      display: flex;
      align-items: center;
      padding: 4px;
    }
    .sidebar-collapse-btn:hover {
      color: #ededed;
    }

    /* Caja de Búsqueda */
    .search-box {
      display: flex;
      align-items: center;
      background-color: #19191c;
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 8px;
      height: 36px;
      padding: 0 10px;
      gap: 8px;
      margin-bottom: 22px;
    }

    .search-input {
      background: transparent;
      border: none;
      color: #ededed;
      font-size: 13px;
      flex: 1;
      outline: none;
    }
    .search-input::placeholder {
      color: #73737a;
    }

    .keycap-group {
      display: flex;
      gap: 3px;
    }
    .keycap {
      background: #232327;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 4px;
      font-family: ui-monospace, "Geist Mono", monospace;
      font-size: 10.5px;
      color: #73737a;
      padding: 2px 5px;
      line-height: 1;
    }

    /* Secciones de Navegación */
    .section-title {
      font-size: 11.5px;
      color: #73737a;
      padding: 0 8px;
      margin-bottom: 8px;
      letter-spacing: 0.01em;
    }

    .nav-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 2px;
      margin-bottom: 24px;
    }

    .nav-item {
      display: flex;
      align-items: center;
      gap: 10px;
      height: 34px;
      padding: 0 10px;
      border-radius: 8px;
      color: #a1a1a6;
      text-decoration: none;
      font-size: 13.5px;
      transition: background-color 120ms ease, color 120ms ease;
    }
    .nav-item:hover {
      background-color: rgba(255, 255, 255, 0.04);
      color: #ededed;
    }
    .nav-item.active {
      background-color: #202024;
      color: #ededed;
      font-weight: 500;
      border: 1px solid rgba(255, 255, 255, 0.08);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);
    }

    .nav-icon {
      width: 16px;
      height: 16px;
      color: inherit;
      flex-shrink: 0;
    }

    .nav-count {
      margin-left: auto;
      font-size: 12px;
      color: #73737a;
    }

    .chevron {
      margin-left: auto;
      font-size: 10px;
      color: #73737a;
    }

    /* Lista de Planes */
    .plan-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .plan-item {
      display: flex;
      align-items: center;
      height: 30px;
      padding: 0 10px;
      font-size: 13.5px;
      color: #a1a1a6;
    }

    .dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      margin-right: 10px;
      flex-shrink: 0;
    }

    .plan-count {
      margin-left: auto;
      font-size: 12px;
      color: #73737a;
    }

    /* ==========================================================================
       Canvas Principal (Derecho)
       ========================================================================== */
    .main-canvas {
      flex: 1;
      padding: 28px 32px;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
    }

    .breadcrumb {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #a1a1a6;
      font-size: 13px;
      margin-bottom: 8px;
    }

    .page-title {
      font-size: 32px;
      line-height: 1.1;
      margin-bottom: 22px;
      letter-spacing: -0.01em;
    }
    .page-title-main {
      font-weight: 500;
      color: #ededed;
    }
    .page-title-sub {
      font-weight: 400;
      color: #73737a;
      margin-left: 6px;
    }

    /* Grilla de Stat Cards */
    .stats-row {
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 16px;
      margin-bottom: 16px;
    }

    .card {
      background-color: #18181b;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 20px 22px;
      position: relative;
    }

    .card-label {
      font-size: 13px;
      color: #a1a1a6;
      margin-bottom: 8px;
    }

    .card-value {
      font-size: 30px;
      font-weight: 500;
      color: #ededed;
      line-height: 1.1;
      margin-bottom: 8px;
    }

    .card-delta {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
    }
    .delta-green {
      color: #4cc38a;
      font-weight: 500;
    }
    .delta-label {
      color: #73737a;
    }

    /* Momento Físico: Tarjetas de Pago 3D */
    .paid-card-wrapper {
      display: flex;
      justify-content: space-between;
      align-items: center;
      overflow: hidden;
    }

    .cards-visual {
      position: relative;
      width: 140px;
      height: 84px;
      flex-shrink: 0;
    }

    .cc-card {
      position: absolute;
      width: 116px;
      height: 72px;
      border-radius: 7px;
      background: linear-gradient(135deg, #262629 0%, #17171a 100%);
      border: 1px solid rgba(255, 255, 255, 0.12);
      box-shadow: 0 16px 32px rgba(0, 0, 0, 0.55);
    }
    .cc-rear {
      right: 2px;
      top: 0;
      transform: rotate(-10deg) scale(0.92);
      opacity: 0.55;
    }
    .cc-front {
      right: 14px;
      top: 12px;
      transform: rotate(5deg);
      padding: 8px 9px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .cc-chip {
      width: 13px;
      height: 10px;
      background: #7a756b;
      border-radius: 2px;
    }
    .cc-brand {
      position: absolute;
      right: 9px;
      top: 8px;
      width: 14px;
      height: 10px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.25);
    }
    .cc-pan {
      font-family: ui-monospace, monospace;
      font-size: 7.5px;
      color: rgba(255, 255, 255, 0.65);
      letter-spacing: 0.08em;
    }

    /* Card del Gráfico de Ingresos */
    .revenue-card {
      background-color: #18181b;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 22px 24px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }

    .chart-viewport {
      position: relative;
      width: 100%;
      height: 290px;
      margin-top: 12px;
    }

    .chart-svg {
      width: 100%;
      height: 100%;
    }

    /* Ejes de Datos */
    .axis-y {
      position: absolute;
      left: 0;
      top: 8px;
      bottom: 24px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      font-family: ui-monospace, "Geist Mono", monospace;
      font-size: 11px;
      color: #73737a;
    }

    .axis-x {
      position: absolute;
      left: 54px;
      right: 20px;
      bottom: 0;
      display: flex;
      justify-content: space-between;
      font-family: ui-monospace, "Geist Mono", monospace;
      font-size: 11px;
      color: #73737a;
    }
  </style>
</head>
<body>

  <div class="app-frame">
    <!-- Barra Lateral -->
    <aside class="sidebar">
      <div class="brand-row">
        <div class="brand-title">
          <svg class="brand-mark" viewBox="0 0 24 24">
            <path d="M12 2C6.48 2 2 6.48 2 12c0 3.66 1.99 6.86 4.96 8.57C6.35 18.9 6 17.02 6 15c0-4.42 3.58-8 8-8 1.48 0 2.87.41 4.07 1.11C17.47 4.78 14.94 2 12 2z"></path>
          </svg>
          <span>Ember</span>
        </div>
        <button class="sidebar-collapse-btn" aria-label="Toggle sidebar">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75">
            <rect x="3" y="3" width="18" height="18" rx="3"></rect>
            <line x1="9" y1="3" x2="9" y2="21"></line>
          </svg>
        </button>
      </div>

      <!-- Buscador -->
      <div class="search-box">
        <svg class="nav-icon" style="width: 14px; height: 14px; color: #73737a;" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
        </svg>
        <input type="text" placeholder="Search" class="search-input" />
        <div class="keycap-group" aria-hidden="true">
          <kbd class="keycap">⌘</kbd>
          <kbd class="keycap">K</kbd>
        </div>
      </div>

      <!-- Menú de Navegación -->
      <div class="section-title">Navigation</div>
      <ul class="nav-list">
        <li>
          <a href="#overview" class="nav-item active">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <rect x="3" y="3" width="7" height="7" rx="1.5"></rect>
              <rect x="14" y="3" width="7" height="7" rx="1.5"></rect>
              <rect x="14" y="14" width="7" height="7" rx="1.5"></rect>
              <rect x="3" y="14" width="7" height="7" rx="1.5"></rect>
            </svg>
            <span>Overview</span>
          </a>
        </li>
        <li>
          <a href="#inbox" class="nav-item">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <rect x="2" y="4" width="20" height="16" rx="2"></rect>
              <path d="M22 7l-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"></path>
            </svg>
            <span>Inbox</span>
            <span class="nav-count tabular">12</span>
          </a>
        </li>
        <li>
          <a href="#projects" class="nav-item">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <polygon points="12 2 2 7 12 12 22 7 12 2"></polygon>
              <polyline points="2 17 12 22 22 17"></polyline>
              <polyline points="2 12 12 17 22 12"></polyline>
            </svg>
            <span>Projects</span>
            <span class="chevron">˅</span>
          </a>
        </li>
        <li>
          <a href="#customers" class="nav-item">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
              <circle cx="9" cy="7" r="4"></circle>
              <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
              <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
            </svg>
            <span>Customers</span>
            <span class="chevron">˅</span>
          </a>
        </li>
        <li>
          <a href="#invoices" class="nav-item">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
              <polyline points="14 2 14 8 20 8"></polyline>
              <line x1="16" y1="13" x2="8" y2="13"></line>
              <line x1="16" y1="17" x2="8" y2="17"></line>
            </svg>
            <span>Invoices</span>
            <span class="chevron">˅</span>
          </a>
        </li>
        <li>
          <a href="#reports" class="nav-item">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <line x1="18" y1="20" x2="18" y2="10"></line>
              <line x1="12" y1="20" x2="12" y2="4"></line>
              <line x1="6" y1="20" x2="6" y2="14"></line>
            </svg>
            <span>Reports</span>
          </a>
        </li>
      </ul>

      <!-- Menú de Planes -->
      <div class="section-title">Plans</div>
      <ul class="plan-list">
        <li class="plan-item">
          <span class="dot" style="background-color: #f5c451;"></span>
          <span>Enterprise</span>
          <span class="plan-count tabular">18</span>
        </li>
        <li class="plan-item">
          <span class="dot" style="background-color: #34d399;"></span>
          <span>Business</span>
          <span class="plan-count tabular">64</span>
        </li>
        <li class="plan-item">
          <span class="dot" style="background-color: #38bdf8;"></span>
          <span>Pro</span>
          <span class="plan-count tabular">210</span>
        </li>
        <li class="plan-item">
          <span class="dot" style="background-color: #f472b6;"></span>
          <span>Starter</span>
          <span class="plan-count tabular">480</span>
        </li>
        <li class="plan-item">
          <span class="dot" style="background-color: #a78bfa;"></span>
          <span>Free</span>
          <span class="plan-count tabular">1.2k</span>
        </li>
      </ul>
    </aside>

    <!-- Área de Contenido Principal -->
    <main class="main-canvas">
      <div class="breadcrumb">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <rect x="3" y="3" width="7" height="7" rx="1.5"></rect>
          <rect x="14" y="3" width="7" height="7" rx="1.5"></rect>
          <rect x="14" y="14" width="7" height="7" rx="1.5"></rect>
          <rect x="3" y="14" width="7" height="7" rx="1.5"></rect>
        </svg>
        <span>Overview</span>
      </div>

      <h1 class="page-title">
        <span class="page-title-main">October</span><span class="page-title-sub">2026</span>
      </h1>

      <!-- Fila de Tarjetas Superiores -->
      <div class="stats-row">
        <!-- Card 1: Paid this month con Asset de Tarjetas 3D -->
        <div class="card paid-card-wrapper">
          <div>
            <div class="card-label">Paid this month</div>
            <div class="card-value tabular">$48,210</div>
            <div class="card-delta">
              <span class="delta-green tabular">+12%</span>
              <span class="delta-label">vs last month</span>
            </div>
          </div>
          <div class="cards-visual" aria-hidden="true">
            <div class="cc-card cc-rear"></div>
            <div class="cc-card cc-front">
              <div class="cc-chip"></div>
              <div class="cc-brand"></div>
              <div class="cc-pan">•••• •••• 4821</div>
            </div>
          </div>
        </div>

        <!-- Card 2: Overdue -->
        <div class="card">
          <div class="card-label">Overdue</div>
          <div class="card-value tabular">07</div>
          <div class="card-delta">
            <span class="delta-green">3 fewer</span>
          </div>
        </div>
      </div>

      <!-- Card Principal: Gráfico de Ingresos -->
      <div class="revenue-card">
        <div class="card-label">Revenue</div>
        <div class="card-value tabular">$124,860</div>
        <div class="card-delta">
          <span class="delta-green">4.2% ↑</span>
          <span class="delta-label">vs September</span>
        </div>

        <div class="chart-viewport">
          <svg class="chart-svg" viewBox="0 0 760 270" preserveAspectRatio="none">
            <defs>
              <filter id="aura-gold" x="-20%" y="-20%" width="140%" height="140%">
                <feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="#f5c451" flood-opacity="0.32" />
              </filter>
            </defs>

            <!-- Líneas de Guía de Eje -->
            <line x1="50" y1="30" x2="740" y2="30" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            <line x1="50" y1="65" x2="740" y2="65" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            <line x1="50" y1="100" x2="740" y2="100" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            <line x1="50" y1="135" x2="740" y2="135" stroke="rgba(255,255,255,0.08)" stroke-width="1" /> <!-- Eje 0 -->
            <line x1="50" y1="170" x2="740" y2="170" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            <line x1="50" y1="205" x2="740" y2="205" stroke="rgba(255,255,255,0.03)" stroke-width="1" />
            <line x1="50" y1="240" x2="740" y2="240" stroke="rgba(255,255,255,0.03)" stroke-width="1" />

            <!-- Curvas Superiores de Color (Moments Activos de Cohortes) -->
            <!-- 1. Enterprise (Dorado) -->
            <path d="M 100 135 C 240 135, 320 32, 420 32 C 520 32, 600 135, 680 135"
                  fill="none" stroke="#f5c451" stroke-width="2.5" filter="url(#aura-gold)" />

            <!-- 2. Business (Verde Esmeralda) -->
            <path d="M 100 135 C 240 135, 330 58, 420 58 C 510 58, 600 135, 680 135"
                  fill="none" stroke="#34d399" stroke-width="2" />

            <!-- 3. Pro (Azul Cielo) -->
            <path d="M 100 135 C 240 135, 340 82, 420 82 C 500 82, 600 135, 680 135"
                  fill="none" stroke="#38bdf8" stroke-width="2" />

            <!-- 4. Starter (Rosa Magenta) -->
            <path d="M 100 135 C 240 135, 350 104, 420 104 C 490 104, 600 135, 680 135"
                  fill="none" stroke="#f472b6" stroke-width="1.75" />

            <!-- 5. Free (Violeta Suave) -->
            <path d="M 100 135 C 240 135, 360 120, 420 120 C 480 120, 600 135, 680 135"
                  fill="none" stroke="#a78bfa" stroke-width="1.5" />

            <!-- Curvas Inferiores Espejadas (Comparativa Histórica Neutral en Grises) -->
            <path d="M 100 135 C 240 135, 360 150, 420 150 C 480 150, 600 135, 680 135"
                  fill="none" stroke="#303036" stroke-width="1.5" />
            <path d="M 100 135 C 240 135, 350 168, 420 168 C 490 168, 600 135, 680 135"
                  fill="none" stroke="#3d3d46" stroke-width="1.5" />
            <path d="M 100 135 C 240 135, 340 190, 420 190 C 500 190, 600 135, 680 135"
                  fill="none" stroke="#4a4a54" stroke-width="1.5" />
            <path d="M 100 135 C 240 135, 320 220, 420 220 C 520 220, 600 135, 680 135"
                  fill="none" stroke="#5a5a66" stroke-width="1.75" />
          </svg>

          <!-- Etiquetas del Eje Y -->
          <div class="axis-y">
            <span>160k</span>
            <span>120k</span>
            <span>80k</span>
            <span>40k</span>
            <span>0</span>
            <span>40k</span>
            <span>80k</span>
            <span>120k</span>
          </div>

          <!-- Etiquetas del Eje X -->
          <div class="axis-x">
            <span>Aug</span>
            <span>Sep</span>
            <span>Oct</span>
            <span>Nov</span>
            <span>Dec</span>
            <span>Jan</span>
          </div>
        </div>
      </div>
    </main>
  </div>

</body>
</html>
```

---

## 5. Matriz de Principios Anti-Slop Ejemplificados por este Diseño

1. **Quiet Chrome (Cromo Silencioso):**
   - El 95% de la superficie visual está compuesta por neutros grafito (`#111113`, `#141416`, `#18181b`). La interfaz actúa como un bastidor sobrio, permitiendo que el ojo humano se enfoque instantáneamente en la data y en el objeto físico.
2. **Moments de Alto Impacto (En vez de dispersión de color):**
   - El color no decora botones ni fondos; vive únicamente en dos lugares intencionales: las tarjetas de pago negras mate y las campanas gaussianas multiserie.
3. **Firma Única (Signature Linkage):**
   - El usuario comprende intuitivamente qué significa cada color del gráfico porque está emparejado de forma unívoca con los puntos de estado de la barra lateral (*Enterprise* = dorado, *Business* = verde, *Pro* = azul, etc.).
4. **Respeto a la Ley del Radio Anidado:**
   - No hay elementos en píldora desproporcionados. Los radios decrecen orgánicamente desde el marco exterior (16px) hacia las filas interiores (8px) y los atajos de teclado (4px).
5. **Tipografía Instrumental y Cero Hype:**
   - Cero frases vacías de marketing. Datos presentados con precisión tabular, sin signos de exclamación y con títulos cronológicos estrictos (`October 2026`).
