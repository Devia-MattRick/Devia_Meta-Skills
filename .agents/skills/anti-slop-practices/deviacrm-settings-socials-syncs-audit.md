# Auditoría Forense y Especificación de Rediseño Anti-Slop: Settings Socials & Syncs (DeviaCRM)

**Fecha:** Noviembre 2026  
**Módulo:** Settings -> Socials -> Channels Sync & Meta Cloud Governance (`src/app/components/settings/socials`)  
**Objetivo:** Auditar el diseño actual del panel de configuración de canales Meta (WhatsApp Cloud API, Instagram, Webhooks, Rotación Criptográfica de Tokens y Métricas de Costo) de DeviaCRM frente a las prácticas canónicas de `anti-slop-practices`, y formular el rediseño canónico libre de degradados estridentes y orbes de desenfoque.  
**Restricción de Integridad:** Se mantiene el repositorio `DeviaCRM` 100% inalterado; el rediseño se entrega como prototipo autónomo en `deviacrm-settings-socials-syncs-redesign.html`.

---

## 1. Diagnóstico Forense del Estado Actual en DeviaCRM

La inspección de `settings-socials.component.html`, `settings-socials-cloud.component.html`, `cloud-platform-card.component.html` y `token-rotation-dashboard.component.html` reveló patrones sintomáticos de **AI Slop**:

### A. Orbes de Desenfoque y Animaciones de Haz en Tarjetas de Plataforma
- En `cloud-platform-card.component.html` (líneas 8-9), se integran orbes con desenfoque de 40px en las esquinas de cada tarjeta (`blur-[40px] opacity-25 bg-gradient-to-br from-[var(--glass-accent)] to-transparent`).
- Línea de haz de luz animada (`scale-x-[0.2] group-hover:scale-x-100 linear-gradient(...)`) debajo de cada título.
- Contenedores anidados con radios de `rounded-[2rem]` (violación de la Ley del Radio Anidado).

### B. Gradientes de Texto Chillones en Métricas de Rotación de Tokens
- En `token-rotation-dashboard.component.html` (líneas 62-64, 87-89), se aplican degradados fluorescentes sobre texto (`bg-clip-text bg-gradient-to-r from-cyan-500 to-blue-500` y `from-emerald-500 to-teal-500`).
- Cuatro tarjetas de métricas con resplandor posterior dinámico (`rotation-glow`).
- Botón de rotación forzada con emoji y animación de haz de luz.

### C. Conmutador de Método de Conexión Desbalanceado
- En `settings-socials.component.html` (líneas 26-60), el conmutador entre `Official Cloud API` y `QR Web` combina botones con sombras desproporcionadas y un punto rojo parpadeante permanente (`animate-pulse`).

---

## 2. Dirección de Rediseño Anti-Slop (Fórmula de 5 Líneas)

1. **Product:** DeviaCRM Settings Socials & Syncs — Consola de gobernanza y sincronización de infraestructura Meta Developer (WhatsApp Business Cloud API, Instagram Graph API v26, Messenger), gestión criptográfica de tokens y monitoreo de webhooks S2S.
2. **Character:** *Instrumental, de grado bancario, robusto, quirúrgico, confiable*.
3. **World:** *Consola de administración Cloud B2B de noche, bóveda criptográfica de credenciales y telemetría de red*.
4. **Moments:**
   - **Momento Físico (Vitality Selector):** **Bóveda Criptográfica de Tokens Meta (Cryptographic Token Vault)** con visualización isométrica mate del System User Access Token de 60 días, hash SHA-256 verificado (`sha256:7f3a...9c12`), cuenta regresiva tabular de rotación y sello de conformidad Meta Verified.
   - **Momento de Datos:** Tarjetas de plataforma Meta unificadas (WhatsApp Cloud API, Instagram Graph API, Messenger) con telemetría en vivo: Uptime de Webhooks al 99.98%, latencia de 38ms, cuota de mensajes Tier 10k y tabla histórica de rotaciones en cifras tabulares estrictas.
5. **Signature:** Quiet Chrome con rampa de grafito `#090a0e` / `#111218` / `#161720`, bordes capilares al 8%, eliminación de degradados en texto y aceleración de 140ms `cubic-bezier(0.22, 1, 0.36, 1)`.

---

## 3. Matriz Comparativa: Antes vs. Después

| Elemento | Estado Actual (DeviaCRM) | Rediseño Anti-Slop (`deviacrm-settings-socials-syncs-redesign.html`) |
| :--- | :--- | :--- |
| **Tarjetas de Plataforma** | Orbes con blur de 40px, líneas de haz animadas, `rounded-[2rem]`. | **Tarjetas de Infraestructura:** Rampa limpia `#14151e`, borde capilar al 8%, radio de 14px y estado de sincronización claro. |
| **Métricas de Token** | Texto con degradados fosforescentes (`bg-clip-text`), `rotation-glow`. | **Stat Cards Sobrias:** Tipografía nítida en blanco/gris, cifras tabulares en `JetBrains Mono` y dot de salud de 6px. |
| **Bóveda de Credenciales** | Campos aislados en modal genérico con sombras difusas. | **Terminal Criptográfico de Token:** Tarjeta mate con hash SHA-256 trunco, caducidad en días y botón de rotación instrumental. |
| **Monitoreo de Webhooks** | Indicador disperso sin contexto de latencia ni fallos. | **Telemetría de Red S2S:** Uptime de webhooks (99.98%), latencia de respuesta (38ms) y tasa de éxito (100%). |
| **Conmutador de Canales** | Botones con sombras de colores y punto rojo pulsante. | **Segmented Control Silencioso:** Superficie empotrada `#14151c` con botón activo elevado y borde sutil. |

---

## 4. Archivos Entregables

1. **Prototipo Visual Autónomo:**
   - [`deviacrm-settings-socials-syncs-redesign.html`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-settings-socials-syncs-redesign.html)
2. **Dossier de Auditoría y Especificación:**
   - [`deviacrm-settings-socials-syncs-audit.md`](file:///c:/Users/devia/Documents/Developer-Proyects/Devia_Meta-Skills/.agents/skills/anti-slop-practices/deviacrm-settings-socials-syncs-audit.md)
