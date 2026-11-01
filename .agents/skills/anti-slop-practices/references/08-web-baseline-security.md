# Anti-Slop: Estándares de Línea Base Web y Seguridad

> Especificación autoritativa para calidad de línea base web e higiene de seguridad. Parte del Sistema Definitivo Anti-Slop.
> Reemplaza notas fragmentadas de buenas prácticas web.

---

## 1. Arquitectura del Documento y Metadatos

Todo documento HTML completo entregado por un ingeniero o agente anti-slop debe cumplir:
- **`<!doctype html>`** en la línea 1 para evitar el modo quirks de renderizado.
- **`<meta charset="utf-8">`** como primer hijo de `<head>`.
- **`<meta name="viewport" content="width=device-width, initial-scale=1">`** permitiendo explícitamente el zoom (prohibido `user-scalable=no` y `maximum-scale=1`).
- **`<html lang="...">`** declarando el idioma principal del documento.
- **Un Solo `<h1>` y Puntos de Referencia Semánticos Válidos:** `<header>`, `<nav>`, `<main>`, `<footer>` sin saltos arbitrarios de niveles de encabezado (`h1` -> `h2` -> `h3`).
- **Atributos `id` Únicos:** Cero identificadores duplicados en el árbol DOM.

---

## 2. Higiene del Runtime del Navegador

- **Cero APIs Obsoletas:**
  - Prohibido: `document.write()`, llamadas síncronas a `XMLHttpRequest` y escuchadores de `window.onunload` (utiliza `pagehide`).
- **Escuchadores de Eventos Pasivos:**
  - Marca escuchadores de scroll, touch y wheel como `{ passive: true }` cuando no requieran `preventDefault()`, garantizando que el desplazamiento de la pantalla no se bloquee.

---

## 3. Higiene de Seguridad y Defensa en Profundidad

- **Cero Secretos en el Cliente (No Negociable):**
  - Claves privadas de API, credenciales de base de datos, tokens de administración y firmas de servicio jamás deben incluirse en bundles de cliente, variables de entorno públicas (p. ej. `NEXT_PUBLIC_`) ni marcado HTML.
- **HTTPS Estricto y Cero Contenido Mixto:**
  - Todos los scripts, imágenes, estilos y tipografías deben resolverse exclusivamente mediante HTTPS.
- **Navegación Externa Segura:**
  - Todo enlace externo que abra en una pestaña nueva (`target="_blank"`) debe incluir `rel="noopener noreferrer"`.
- **Prevención de Cross-Site Scripting (XSS):**
  - Utiliza `element.textContent` o enlaces de plantillas nativas en lugar de `innerHTML` o `eval()`.
  - Al renderizar markdown o HTML dinámico no confiable, pásalo por un sanitizador de DOM verificado (como DOMPurify) con listas estrictas de etiquetas permitidas.
- **Integridad de Subrecursos (SRI):**
  - Fija librerías externas de CDN con hashes criptográficos:
    ```html
    <script src="https://cdn.example.com/lib.js"
            integrity="sha384-oqVuAfXRKap7fdgcCY5uykM6+R9GqQ8K/uxy9rx7HNQlGYl1kPzQho1wx4JwY8wC"
            crossorigin="anonymous"></script>
    ```
- **Ergonomía de Permisos:**
  - Permisos de geolocalización, notificaciones, micrófono o cámara solo deben solicitarse tras una acción explícita del usuario (clic en botón), nunca al cargar la página.
