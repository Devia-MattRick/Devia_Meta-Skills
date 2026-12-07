# 08 — Rendimiento, Hardening de Producción y Foundations

---

## 1. Rendimiento Medido Primero (Core Web Vitals y GPU)

### 1.1 Presupuestos Objetivo (Web Vitals, Peso de Activos y GPU Integrada)
- **Core Web Vitals:** `LCP < 2.5s`, `INP < 200ms`, `CLS < 0.1`.
- **Presupuesto de fotograma:** `16ms` (`60fps`; simplificar efectos si cae por debajo de `50fps`).
- **Presupuestos concretos de activos (WARN / FAIL):**
  - Transferencia total gzipped: `> 1,500 KiB` (WARN) / `> 3,000 KiB` (FAIL).
  - Imágenes totales: `> 1,200 KiB` (WARN) / `> 2,400 KiB` (FAIL). Imagen individual: hero `<= 400 KiB`, resto `<= 250 KiB` (FAIL `> 700 KiB`).
  - JS parseado: `> 450 KiB` (WARN) / `> 900 KiB` (FAIL). CSS: `> 120 KiB` (WARN) / `> 250 KiB` (FAIL).
  - Peticiones HTTP: `> 60` (WARN) / `> 110` (FAIL).
  - Fuentes: `<= 2` familias, `<= 4` archivos, `<= 160 KiB` (FAIL `> 3` / `> 6` / `> 320 KiB`).
- **Higiene de imágenes:** WebP/AVIF al `80–85%` de calidad vía `srcset` (`naturalWidth <= 2.2×` ancho mostrado; nunca escalar hacia arriba `< 0.75×`); `width`/`height` o `aspect-ratio` en todo `<img>`; hero `eager` + `fetchpriority="high"`; resto `loading="lazy"` + `decoding="async"`. **Prohibido** servir fotos *below-the-fold* como `background-image` CSS (impide carga diferida).
- **Límite duro de WebGL / GPU integrada (2 GB compartidos):**
  - Máximo **`4` contextos WebGL vivos simultáneos** por página (`0` en sitios `other`).
  - Fondos/efectos estáticos se renderizan **1 solo frame**, se convierten a imagen y **liberan su contexto inmediatamente** (nunca dejar un bucle `requestAnimationFrame` corriendo en un fondo quieto).
  - Limitar `maxDpr <= 1.5` (`<= 1.5 MP` por canvas); ruido, partículas y *raymarching* a media resolución y `<= 30fps`.
  - Fallback estático/póster obligatorio cuando WebGL o el shader fallan; validar shaders GLSL ES contra palabras reservadas (`flat`, `smooth`, `sample`, `filter`, `input`, `output`).
- **Optimización de render y DOM:** *code splitting*; `content-visibility: auto` y `contain` en secciones fuera de pantalla; virtualización para listas `> 50` ítems; *batching* de lecturas y escrituras DOM; *debounce* en búsquedas (`300ms`) y *throttle* en scroll (`100ms`).
- **Speculation Rules API y División de Tareas Largas (> 50ms):**
  - Prerenderizar rutas altamente predecibles del mismo origen con `<script type="speculationrules">` (`eagerness: "moderate"`), condicionando analíticas y mutaciones a `!document.prerendering`.
  - Ceder el hilo principal en bucles pesados con `if (scheduler?.yield) await scheduler.yield(); else await new Promise(r => setTimeout(r, 0));`.
- **Regla de No-Alucinación de Rendimiento (`Performance: Not profiled.`):**
  - El rendimiento **jamás** se califica como "sano" desde lectura estática. Sin profiler real en build de producción, reportar literalmente `Performance: Not profiled.` junto con pistas estáticas etiquetadas como *suspected* (`unvirtualized-list`, parseo/filtrado pesado en `render`/`build`, imágenes full-size en miniaturas, SDKs bloqueantes al arranque, animaciones en hilo JS en React Native). Si se perfiló, indicar dispositivo/navegador, tipo de build, herramienta y valores reales `LCP / INP / CLS`.

### 1.2 Especificidad de Transiciones (Prohibido `transition: all`)
Nunca usar `transition: all` ni `transition-all` de Tailwind. Nombrar explícitamente las propiedades que cambian para evitar transiciones accidentales y permitir optimización del navegador:
```css
/* Correcto */
.button {
  transition-property: scale, background-color;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}
```
*(En Tailwind, `transition-transform` cubre `transform, translate, scale, rotate`; para combinaciones mixtas usar `transition-[scale,opacity,filter]`.)*

### 1.3 Uso Quirúrgico de `will-change`
- **Solo** para propiedades compositables en GPU: `transform`, `opacity`, `filter`.
- **Nunca** `will-change: all`, ni sobre `top`, `left`, `width`, `height`, `background`, `border`, `color`.
- **Regla de omisión:** No añadirlo preventivamente a todos los elementos (cada capa consume memoria VRAM); aplicarlo solo cuando se observe *micro-stutter* en el primer fotograma (especialmente en Safari).

---

## 2. Hardening de Producción (Casos Extremos y Resiliencia)

- **Entradas extremas:** Probar nombres de `100+` caracteres, emojis compuestos, strings vacíos, `0` ítems y `1,000+` ítems.
- **Errores de red y API:** Manejar explícitamente `400`, `401`, `403`, `404`, `429` (rate limit con espera) y `500`, además de modo offline/latencia alta.
- **Gestos táctiles interrumpidos:** Manejar `pointercancel`, `lostpointercapture`, `blur` de ventana y entrada de un segundo dedo a mitad de un arrastre.
- **Integridad operativa:** Prevenir doble envío en formularios/botones, limpiar `setInterval`/`EventListener`/observadores al desmontar (cero *memory leaks*), y respaldar toda actualización optimista con *rollback* automático.

### 2.1 Línea Base HTML, Runtime del Navegador y Seguridad Frontend
- **Documento HTML válido:** `<!doctype html>` en línea 1, `<meta charset="utf-8">` como primer hijo de `<head>`, `<meta name="viewport" content="width=device-width, initial-scale=1">` (prohibido `user-scalable=no` y `maximum-scale=1`), `<html lang="...">`, un solo `<h1>`, landmarks semánticos (`<header>`, `<nav>`, `<main>`, `<footer>`) e `id` únicos en todo el DOM.
- **Higiene de Runtime:** Prohibido `document.write()`, `XMLHttpRequest` síncrono y `window.onunload` (usar `pagehide`). Marcar listeners de `scroll`, `touch` y `wheel` como `{ passive: true }` cuando no requieran `preventDefault()`.
- **Seguridad Frontend:** Cero secretos en bundles cliente o variables públicas (`NEXT_PUBLIC_`); HTTPS estricto sin contenido mixto; `rel="noopener noreferrer"` en todo `target="_blank"`; prevenir XSS usando `textContent` / plantillas nativas o DOMPurify (nunca `innerHTML` crudo ni `eval()`); fijar librerías externas de CDN con SRI (`integrity="sha384-..." crossorigin="anonymous"`); solicitar permisos (geolocalización, notificaciones, micrófono, cámara) únicamente tras acción explícita del usuario.

---

## 3. Checklist de 23 Puntos de Preparación a Producción (`foundations`)

Verificar antes de lanzar a producción:
1. Cero secretos o credenciales en código/cliente.
2. Contraste WCAG 2.2 AA verificado sin redondeo.
3. Cero patrones genéricos de AI Slop sin justificación.
4. Página `404` útil con ruta de retorno.
5. Favicons e iconos de app completos.
6. Metadatos Open Graph con imagen `1200×630`.
7. Páginas legales aplicables (privacidad/términos).
8. `README.md` preciso y actualizado.
9. Pruebas automatizadas ejecutándose en CI.
10. Tokens de diseño centralizados (sin valores mágicos sueltos).
11. `prefers-reduced-motion` respetado sin kill `0.01ms`.
12. Paquetes npm reales y auditados (sin alucinaciones).
13. Actualizaciones automatizadas (Dependabot/Renovate).
14. Tracking de errores en producción configurado.
15. Migraciones de datos reversibles.
16. Ningún archivo escrito a mano `> 1,000` líneas.
17. Dependencias vigentes y sin vulnerabilidades críticas.
18. Infraestructura como código (IaC) cuando aplique.
19. HTTPS obligatorio y `HSTS` (`max-age >= 15552000`).
20. Renovación automática de certificados (`>= 14` días de margen).
21. Cabeceras de seguridad HTTP (`CSP`, `X-Content-Type-Options`, etc.).
22. Registros DNS de correo (`SPF`/`DMARC`) si envía emails.
23. Archivo `/.well-known/security.txt` en sitios públicos.

> **Gobernanza de reglas/plugins:** Fijar siempre las versiones de linters y reglas de auditoría mediante commit inmutable o hash criptográfico (nunca descargar reglas dinámicamente desde ramas móviles).
