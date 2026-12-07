# Auditoría Forense y Especificación de Rediseño Anti-Slop: Socials Contacts / Agenda (DeviaCRM)

**Fecha:** Noviembre 2026  
**Módulo:** Socials Contacts / Agenda Omnicanal (`src/app/components/socials/agenda`)  
**Objetivo:** Auditar el diseño actual del directorio de contactos de mensajería omnicanal de DeviaCRM frente a las prácticas canónicas de `anti-slop-practices`, y formular el rediseño canónico libre de saturación de botones y pastillas de colores.  
**Restricción de Integridad:** Se mantiene el repositorio `DeviaCRM` 100% inalterado; el rediseño se entrega como prototipo autónomo en `deviacrm-socials-contacts-redesign.html`.

---

## 1. Diagnóstico Forense del Estado Actual en DeviaCRM

La inspección exhaustiva de `src/app/components/socials/agenda/socials-agenda.component.html` y sus componentes satélites reveló patrones sintomáticos de **AI Slop**:

### A. Sobrecarga Cromática de Botones en Cabecera
- La cabecera coloca un botón violeta saturado (`text-violet-600 bg-violet-50 dark:bg-violet-500/10 border-violet-200`) para "Gestionar Etiquetas" inmediatamente al lado de un botón `btn-glass-beam btn-glass-beam-primary` con gradiente móvil de 1000ms.
- Falta de coherencia con el sistema cromático del resto de la aplicación; cada acción reclama atención visual mediante un tono saturado distinto.

### B. Explosión de Píldoras Pastel en la Tabla de Contactos
En cada fila de la tabla de contactos (`filteredContacts()`), coexisten hasta **5 píldoras de colores discordantes**:
1. **Columna Teléfono:** Botón píldora en esmeralda chillón (`bg-emerald-50 text-emerald-600 dark:bg-emerald-500/10 dark:text-emerald-400`) con logotipo de WhatsApp.
2. **Columna Estado:** Pastilla de Lead Status con clase dinámica.
3. **Columna Sync CRM:** Píldora esmeralda con punto pulsante (`animate-pulse`) o botón índigo chillón `Vincular`.
4. **Columna Acciones:** Botón violeta para "Cuaderno / Vault", botón gris para "Editar" y botón rojo para "Eliminar".
- Esta acumulación de badges y pastillas fragmenta la vista del usuario e impide la lectura fluida de nombres, teléfonos y empresas.

### C. Selectores con Contornos Gruesos y Sombras
- La barra de filtros recurre a `app-custom-select` variante `gecko` con múltiples capas de bordes, sombras difusas y un botón "Limpiar" en color rosa/fucsia (`border-rose-500/20 text-rose-500`).

---

## 2. Dirección de Rediseño Anti-Slop (Fórmula de 5 Líneas)

1. **Product:** DeviaCRM Socials Contacts — Directorio institucional de identidades B2B sincronizadas desde WhatsApp Cloud API e Instagram Messaging con vinculación bidireccional a Supabase CRM.
2. **Character:** *Clínico, ordenado, tipográfico, de alta densidad, silencioso*.
3. **World:** *Directorio corporativo moderno de telecomunicaciones, consola de gestión de prospectos verificados*.
4. **Moments:**
   - **Momento Físico:** **Ficha de Enlace Cifrado Meta-CRM**: Panel emergente/lateral que certifica la sincronización entre el número telefónico E.164, el WABA Phone ID y el registro en Supabase PostgreSQL 17 con RLS.
   - **Momento de Datos:** Tabla de alta densidad con cifras tabulares estrictas (`tnum`), números telefónicos formateados limpiamente (`+54 9 11 6907-3777`), dots semánticos de 6px en lugar de pastillas fluorescentes y acciones agrupadas en menú de contexto limpio.
5. **Signature:** Quiet Chrome con rampa de grafito `#0d0e13` / `#13141c` / `#181924`, bordes capilares al 8%, y transiciones cinemáticas de 140ms `cubic-bezier(0.22, 1, 0.36, 1)`.

---

## 3. Matriz Comparativa: Antes vs. Después

| Elemento | Estado Actual (DeviaCRM) | Rediseño Anti-Slop (`deviacrm-socials-contacts-redesign.html`) |
| :--- | :--- | :--- |
| **Cabecera** | Botón violeta chillón + botón de haz de luz animado. | **Acciones Quiet:** Botón principal en superficie elevada `#1f212e` con resalte capilar `inset 0 1px 0 rgba(255,255,255,0.12)` y botón secundario neutro. |
| **Barra de Filtros** | Selectores gecko pesados y botón rosa de limpieza. | **Filtros Integrados:** Campo de búsqueda limpio con `⌘F`, selector de estado minimalista y contador tabular de resultados. |
| **Columna Teléfono** | Píldora verde chillón con icono WhatsApp por fila. | **Formato Tipográfico:** Número internacional en `JetBrains Mono` con un micro-icono de trazo fino al hacer hover. |
| **Columna Estado** | Pastilla ancha con contorno de color saturado. | **Indicador de Dot:** Punto de estado de 6px sobrio + texto de estado atenuado (`#9a9ba6`). |
| **Columna Sync CRM** | Botón verde/índigo con animaciones de pulso continuas. | **Indicador de Enlace:** Icono de sincronización sobrio con tooltip nativo al ID del Trato en CRM. |
| **Columna Acciones** | 3 botones independientes (violeta, gris, rojo) por cada fila. | **Menú de Fila Unificado:** Botón de acción rápida (Abrir Chat) + Menú desplegable discreto `···` para Cuaderno, Editar y Desvincular. |

---

## 4. Archivos Entregables

1. **Prototipo Visual Autónomo:**
   - [`deviacrm-socials-contacts-redesign.html`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-socials-contacts-redesign.html)
2. **Dossier de Auditoría y Especificación:**
   - [`deviacrm-socials-contacts-audit.md`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-socials-contacts-audit.md)
