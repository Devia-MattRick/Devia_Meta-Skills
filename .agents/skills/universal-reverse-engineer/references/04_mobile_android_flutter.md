# Ingeniería Inversa Móvil: Android, Flutter y HarmonyOS

Guía para deconstruir archivos APK/AAB, decompilar bytecode Dalvik (DEX), decodificar recursos con Apktool, analizar aplicaciones Flutter AOT y puentear dispositivos vía ADB.

---

## 1. Anatomía y Triage de un Paquete Android (APK/AAB)

Un APK es un contenedor ZIP con una estructura estricta:
- `AndroidManifest.xml`: Manifiesto binario (AXML). Define permisos, actividades, servicios, broadcast receivers y content providers.
- `classes.dex`, `classes2.dex`, ...: Bytecode ejecutable Dalvik/ART.
- `resources.arsc`: Tabla de recursos compilada (strings, layouts, estilos).
- `res/`: Recursos visuales y layouts en formato binario.
- `lib/<abi>/`: Bibliotecas nativas compiladas (`.so`) para `arm64-v8a`, `armeabi-v7a`, `x86_64`.
- `assets/`: Datos estáticos, modelos, bases de datos SQLite o bundles de frameworks híbridos (React Native `index.android.bundle`, Flutter `app.so`).

---

## 2. Decompilación y Análisis con JADX y Apktool

### Decompilación a Java Legible con JADX
```bash
# Decompilar APK a código Java y recursos decodificados
jadx -d /ruta/salida_java /ruta/al/app.apk --no-replace-resource-flags
```
- **Mapeo de Nombres (Deobfuscation):** Activar `-r` o `--deobf` para que JADX renombre variables de una letra (`a`, `b`, `c`) a identificadores estructurados consistentes.
- **Búsqueda de Secretos:** Grep por `API_KEY`, `secret`, `bearer`, `auth`, URLs de backend.

### Decodificación de Recursos con Apktool
```bash
apktool d /ruta/al/app.apk -o /ruta/salida_apktool
```
- Genera el `AndroidManifest.xml` en XML legible y desensambla el bytecode Dalvik a código **Smali** en `smali/`, `smali_classes2/`.
- Permite modificar Smali y recompilar con `apktool b`.

---

## 3. Aplicaciones Flutter (Dart AOT)

Las aplicaciones desarrolladas en Flutter no almacenan su lógica en bytecode Dalvik/Java, sino en bibliotecas nativas C/C++:
- `lib/arm64-v8a/libflutter.so`: El motor de renderizado de Flutter.
- `lib/arm64-v8a/libapp.so`: El código compilado de la aplicación en Dart AOT Snapshot.

### Técnicas de Análisis en Flutter:
1. **Extracción del Snapshot Hash:** Cada versión del SDK de Flutter tiene un hash de 32 bytes embebido en `libflutter.so` que debe coincidir con `libapp.so`.
2. **Darter / Blutter:** Herramientas de la comunidad para inspeccionar los objetos de Dart, nombres de clases y funciones en `libapp.so`.
3. **Strings Semánticas:**
   ```bash
   python scripts/string_harvester.py libapp.so --category url
   python scripts/string_harvester.py libapp.so --category api_endpoint
   ```
   Dart almacena todas las URLs, endpoints y nombres de rutas de navegación como strings ASCII contiguas.

---

## 4. Auditoría Dinámica con ADB (Android Debug Bridge)

Si hay un dispositivo físico o emulador conectado:
```bash
# Listar dispositivos conectados
adb devices -l

# Listar paquetes de terceros instalados
adb shell pm list packages -3

# Obtener ruta física del APK en el dispositivo
adb shell pm path com.example.app

# Descargar el APK desde el teléfono a la máquina
adb pull /data/app/.../base.apk ./target_app.apk

# Volcar actividades e intents en tiempo real
adb shell dumpsys activity top

# Inspeccionar logs filtrados por la aplicación
adb logcat --pid=$(adb shell pidof -s com.example.app)
```
