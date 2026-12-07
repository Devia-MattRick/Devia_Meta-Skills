# Auditoría Forense y Especificación de Rediseño Anti-Slop: Socials Chats (DeviaCRM)

**Fecha:** Noviembre 2026  
**Módulo:** Socials Chats / WhatsApp & Instagram Live Messaging Console (`src/app/components/socials`)  
**Objetivo:** Auditar el diseño actual del módulo de mensajería omnicanal de DeviaCRM frente a las prácticas canónicas de `anti-slop-practices`, y formular el rediseño canónico libre de fatiga visual y saturación artificial.  
**Restricción de Integridad:** Se mantiene el repositorio `DeviaCRM` 100% inalterado; el rediseño se entrega como prototipo autónomo en `deviacrm-socials-chats-redesign.html`.

---

## 1. Diagnóstico Forense del Estado Actual en DeviaCRM

A partir de la inspección de la interfaz gráfica y de los componentes `socials.component.html`, `socials-header.component.html`, `chat-list.component.html`, `chat-window.component.html` y `socials-contact-detail.component.html`, se identificaron los siguientes patrones críticos de **AI Slop**:

### A. Barra Superior y Selector de Canales (Rainbow Header)
1. **Pestañas Arcoíris Descoordinadas (Violación R-01 y Quiet Chrome):**
   - Las 8 herramientas del módulo (`Chats`, `Agenda`, `Appointments`, `Templates`, `Flows`, `Catalog`, `Analytics`, `Campaigns`) poseen cada una un color de acento brillante e inconexo (`text-emerald-400`, `text-sky-400`, `text-indigo-400`, `text-violet-400`, `text-cyan-400`, `text-amber-400`, `text-rose-400`).
   - El botón activo de `Chats` presenta un contorno verde fluorescente con una animación pulsante de punto rojo (`animate-ping`), compitiendo por atención con el selector de canales.
2. **Orbes de Fondo con Blur de 120px:**
   - En `socials.component.html` (líneas 3-8), el fondo vuelve a inyectar **4 esferas de 384px con desenfoque de 120px** (`emerald-500/15` y `cyan-500/15`), enturbiando la lectura en un área de alta densidad de texto como el chat.

### B. Lista de Conversaciones (Columna 1)
1. **Sobrecarga de Badges y Metadatos en la Tarjeta de Chat:**
   - Cada tarjeta de conversación condensa demasiados elementos ruidosos en un espacio reducido:
     - Avatar con borde de color saturado dinámico (`item.neonColor + '44'`).
     - Emojis incrustados en nombres de contacto (`MattiRis 👽`).
     - Contador de no leídos en cian brillante (`9 nuevos: Ho...`) adyacente a un temporizador de SLA en rojo/fucsia (`⏱️ -7299:22`) y la fecha (`Oct 27`).
     - 4 pastillas de etiquetas acumuladas: `WhatsApp` (verde chillón), `API` (cian), `AI Off` (gris), `new` (cian).
   - Efectos de foco y borde de luz dinámico (`--wa-accent-color`) que generan parpadeo al desplazarse.

### C. Ventana de Chat Activo (Columna 2)
1. **Encabezado Saturado y Subrayado de Neón:**
   - El header del chat mezcla 9 elementos simultáneos: avatar, nombre, teléfono, píldora `Cloud`, punto de estado, píldora ámbar `24h window closed`, botón `+`, botón de estrella, botón de búsqueda, selector de agente IA con dot cian, engranaje de configuración con borde magenta brillante y botón de cierre `X`.
   - Debajo del header se dibuja una línea horizontal de gradiente neón animada.
2. **Duplicidad de Alertas de Ventana de 24h:**
   - Aparece un banner superior grueso en color ámbar de advertencia ("Messaging Window Expired") y, adicionalmente, una barra inferior de acción ("⚡ Reactivate Lead with Quick Template") con un botón naranja brillante, más un placeholder en el input ("Business Window Expired - Use a Template"). Tres alertas compitiendo para comunicar el mismo estado.
3. **Burbujas de Chat con Exceso de Decoración:**
   - Mensajes salientes con etiqueta `DEVIACRM WEB` enmarcada en verde, doble check cian fosforescente y avatar redundante por burbuja.
   - Mensajes entrantes con icono de WhatsApp verde dentro de la propia burbuja.

### D. Panel Lateral de Detalles del Contacto (Columna 3)
1. **Fragmentación en Múltiples Cajas y Tarjetas:**
   - Avatar gigante desproporcionado.
   - Formularios `Lead Status` y `Contact Priority` divididos en cajas aisladas con fondos grises.
   - Tarjetas métricas con números gigantes descontextualizados (`Score: 85` y `Unread: 9`) compitiendo con los datos del contacto.
   - Barra vertical de neón en el borde derecho.

---

## 2. Dirección de Rediseño Anti-Slop (5 Líneas)

1. **Product:** DeviaCRM Socials Chats — Consola unificada de mensajería empresarial omnicanal para WhatsApp Business Cloud API e Instagram Direct con gobernanza de ventanas de 24h y despacho agéntico.
2. **Character:** *Quirúrgico, silencioso, de alta densidad, instrumental, sereno*. El espacio está optimizado para la velocidad del operador y la legibilidad del diálogo.
3. **World:** *Mesa de operaciones de soporte y ventas B2B, terminal de comunicaciones de misión crítica y despacho de mensajes en tiempo real*.
4. **Moments:**
   - **Momento Físico (Vitality Selector):** **Consola de Estado de Ventana Meta (24h Window & SLA Inspector)** en cristal satinado oscuro con indicador de latencia oficial (38ms), estado de consentimiento cifrado y botón de plantilla HSM oficial de alta fidelidad.
   - **Momento de Datos:** Flujo de mensajes con burbujas matemáticas limpias (inbound en `#181923` y outbound en `#1f2230`), marcas de tiempo tabulares en `JetBrains Mono`, indicador de entrega y lectura discreto en plata/esmeralda mate, y panel lateral unificado con Lead Score radial y timeline de eventos.
5. **Signature:** Quiet Chrome en el encabezado (pestañas neutras en `#13141b` con borde capilar al 8%), tipografía tabular para números de teléfono y timers, y transiciones de 140ms `cubic-bezier(0.22, 1, 0.36, 1)`.

---

## 3. Matriz Comparativa: Antes vs. Después

| Área | Estado Actual (DeviaCRM) | Rediseño Anti-Slop (`deviacrm-socials-chats-redesign.html`) |
| :--- | :--- | :--- |
| **Pestañas Superiores** | 8 colores arcoíris independientes, ping animado rojo en Chats. | **Quiet Header:** Pestañas neutras con tipografía de 12px. Tab activa con resalte superior `inset 0 1px 0 rgba(255,255,255,0.12)` y badge numérico sutil. |
| **Fondo General** | 4 orbes cian/esmeralda de 384px con desenfoque de 120px. | **Canvas Puro:** `#0e0f14` sin halos artificiales; lectura de texto nítida con contraste WCAG 2.2 AA. |
| **Tarjeta de Conversación** | 4 badges acumulados, temporizador rojo chillón, texto truncado. | **Card Compacta:** Jerarquía clara (Nombre + Teléfono, Último mensaje + Timestamp en `tnum`, badges de canal sobrios `W` y `IG`). |
| **Alerta de Ventana 24h** | 3 banners simultáneos (arriba, abajo e input) en naranja/ámbar. | **Barra de Sesión Unificada:** Una única barra instrumental de cristal satinado `#191814` con tiempo restante en `JetBrains Mono` y botón HSM integrado. |
| **Burbujas de Chat** | Iconos repetidos por mensaje, doble tilde cian fluorescente, etiquetas gruesas. | **Burbujas Mate:** Inbound `#181923` y Outbound `#202332`. Metadatos en pie de burbuja, doble tilde en plata/esmeralda mate, sin logos repetitivos. |
| **Panel de Contacto** | 7 cajas separadas con números gigantes dispersos (`Score 85`, `Unread 9`). | **Ficha de Cliente Integrada:** Avatar en proporción aurea (52px), Lead Score en badge radial sobrio (85/100), selectores de estado nativos y timeline de actividad. |
| **Compositor de Entrada** | Botones de colores fluorescentes, estados bloqueados confusos. | **Compositor Ergonómico:** Barra de entrada con atajos `⌘+Enter`, selector rápido de plantillas HSM, adjuntos de archivos y botón de envío instrumental. |

---

## 4. Archivos Entregables

1. **Prototipo Visual Autónomo:**
   - [`deviacrm-socials-chats-redesign.html`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-socials-chats-redesign.html)
2. **Dossier de Auditoría y Especificación:**
   - [`deviacrm-socials-chats-audit.md`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-socials-chats-audit.md)
