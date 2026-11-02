# Ingeniería Inversa en JavaScript, Electron y Aplicaciones Web

Guía para analizar empaquetados Electron (`.asar`), bundles minificados (Webpack, Vite, Rollup), mapas de código fuente (Source Maps v3) y sesiones en vivo mediante Chrome DevTools Protocol (CDP).

---

## 1. Desempaquetado y Análisis de Electron ASAR

Los ejecutables de Electron empaquetan su lógica en `resources/app.asar`.

### Paso 1: Inspeccionar metadatos y árbol de archivos
```bash
python scripts/asar_extractor.py /ruta/a/resources/app.asar --info
```

### Paso 2: Extraer el contenido completo a disco
```bash
python scripts/asar_extractor.py /ruta/a/resources/app.asar --extract /ruta/salida/app_extracted
```

### Paso 3: Análisis de Fuses de Electron
Los *fuses* son variables booleanas embebidas en el binario ejecutable principal de Electron (`.exe` o binario ELF/Mach-O). Indican las restricciones de seguridad activadas:
- `runAsNode`: Permite o bloquea `ELECTRON_RUN_AS_NODE`.
- `enableCookieEncryption`: Cifrado de cookies con el almacén del SO.
- `nodeIntegrationInSubFrames`: Aislamiento en iframes.
- `enableEmbeddedAsarIntegrityValidation`: Firma criptográfica del ASAR.

---

## 2. Reconstrucción de Source Maps v3

Si el paquete incluye archivos `.map` o directivas `//# sourceMappingURL=...`:
1. **Estructura del Source Map v3:**
   - `version`: Debe ser 3.
   - `file`: Nombre del archivo compilado.
   - `sources`: Array de rutas relativas de los archivos fuente originales (.ts, .vue, .jsx).
   - `sourcesContent`: Código fuente original completo (¡el premio mayor!).
   - `mappings`: Secuencia de tuplas VLQ en base64 que mapean línea/columna del bundle a línea/columna del original.
2. **Extracción Automática:**
   Si `sourcesContent` está presente, un script simple de JSON puede volcar el 100% del código fuente TypeScript/JavaScript original a una carpeta reconstruida.

---

## 3. Arquitectura IPC de Electron

Al reconstruir una aplicación Electron, el núcleo de la lógica reside en el puente IPC entre el proceso Main (Node.js nativo) y el Renderer (Chromium UI):

1. **Canales en el Main Process (`main.js` / `background.js`):**
   - `ipcMain.handle('channel-name', async (event, ...args) => { ... })`
   - `ipcMain.on('channel-name', (event, data) => { ... })`
2. **Preload Script (`preload.js`):**
   - `contextBridge.exposeInMainWorld('myAPI', { doAction: (val) => ipcRenderer.invoke('channel-name', val) })`
3. **Renderer Process (`renderer.js` / bundle React/Vue):**
   - `window.myAPI.doAction(...)`

Documenta la matriz completa de canales IPC:
| Canal IPC | Dirección | Argumentos | Retorno Esperado | Función Interna Ejecutada |
| :--- | :--- | :--- | :--- | :--- |

---

## 4. Desofuscación de Código JavaScript Minificado

Para revertir bundles ofuscados o minificados:
1. **Wakaru Unbundler:**
   Si se dispone de Node.js: `npx wakaru unbundle /ruta/bundle.js -o /ruta/salida/`
2. **Patrones Comunes de Ofuscación:**
   - **Array de Cadenas Rotado:** Un arreglo `_0x1a2b` con desplazamiento aritmético. Se resuelve ejecutando de forma aislada la función decodificadora o evaluando las constantes.
   - **Flattening de Control Flow:** Un `switch` dentro de un bucle `while(true)` impulsado por una lista de estados `["1", "4", "2", "3"]`.
   - **Proxy Functions:** Funciones intermedias que solo ejecutan un operador (`function(a, b) { return a + b; }`).
