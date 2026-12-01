# Anti-Slop: Plataformas Móviles Nativas y Cross-Platform

> Especificación autoritativa para aplicaciones móviles nativas e híbridas (iOS, iPadOS, Android, React Native, Expo, Flutter, Ionic/Capacitor, Angular Native y NativeScript).
> Parte del Sistema Definitivo Anti-Slop. Adapta y consolida las guías de plataforma de [`unslop-anything`](https://github.com/erkamyaman/unslop-anything) (MIT).

---

## 1. Principio Fundamental: "Website in a Phone"

La pregunta crítica para cada pantalla móvil:
> *"¿Confiaría en esta app alguien que lleva diez años usando iPhone o Android, o tropezaría con una página web disfrazada de aplicación nativa?"*

### Señales del Antipatrón "Website in a Phone"
- **Menú hamburguesa (`drawer-nav`):** Ocultar de 3 a 5 destinos principales detrás de un cajón lateral en lugar de usar la barra de pestañas nativa (`TabView` / `NavigationBar`).
- **Secciones de marketing dentro de la app:** Heroes centrados, grillas de características o footers de 4 columnas en pantallas operativas.
- **Controles dependientes de hover (`hover-only`):** Tooltips o acciones ocultas tras `:hover` en pantallas táctiles. En proyectos universales (`--platform universal`), proteger con `@media (hover: hover)`.
- **Botones de retroceso artesanales (`back-gesture`):** Barras superiores construidas a mano que anulan el gesto *edge-swipe back* en iOS o el *predictive back* en Android.
- **Modales centrados:** Usar diálogos web centrados para tareas que pertenecen a una hoja nativa (`sheet` con detents / `ModalBottomSheet`) o una pantalla apilada (*push*).
- **Enlaces diminutos de texto** como acción principal en lugar de botones o filas nativas.

---

## 2. Bloques Constructivos Nativos por Stack

Prioriza siempre los componentes nativos del sistema operativo sobre imitaciones personalizadas:

| Stack | Navegación | Listas y Refresco | Hojas (Sheets) | Acabado Nativo |
|---|---|---|---|---|
| **SwiftUI** | `NavigationStack`, `TabView` | `List`, `.swipeActions`, `.refreshable` | `.sheet` con `.presentationDetents` | SF Symbols, `.font(.body)`, `ContentUnavailableView`, `.sensoryFeedback` |
| **UIKit** | `UINavigationController`, `UITabBarController` | `UICollectionView` lists, `UIRefreshControl` | `UISheetPresentationController` | SF Symbols, `preferredFont(forTextStyle:)`, `UIContentUnavailableConfiguration` |
| **Jetpack Compose** | `Scaffold`, `TopAppBar`, `NavigationBar`, `NavigationSuiteScaffold` | `LazyColumn` con `key`, `PullToRefreshBox` | `ModalBottomSheet` | `MaterialTheme.typography`, `WindowInsets.safeDrawing`, `Modifier.imePadding()` |
| **React Native / Expo** | Native stack, native tabs | `FlatList` o `FlashList`, `RefreshControl` | `presentation: 'formSheet'` o librería nativa del proyecto | `Pressable`, `react-native-safe-area-context`, `KeyboardAvoidingView`, `expo-haptics` |
| **Flutter** | `NavigationBar`, `CupertinoTabBar`, rutas de plataforma | `ListView.builder`, `RefreshIndicator`, `CupertinoSliverRefreshControl` | `showModalBottomSheet` | `Theme.of(context).textTheme`, `SafeArea`, constructores `.adaptive`, `HapticFeedback` |
| **Angular Native** | Native stack y tabs propios | Lista nativa virtualizada | Presentación modal nativa | Renderiza sobre Fabric de React Native; aplicar fila de RN mediante componentes Angular |
| **NativeScript Angular** | `page-router-outlet`, `ActionBar`, `TabView` | `ListView` | `ModalDialogService` | `iosOverflowSafeArea`, estilos tipográficos de plataforma, sin hover web |
| **Ionic / Capacitor** | `ion-tabs`, `ion-nav` / router del framework, `ion-header` | `ion-list`, `ion-refresher`, virtual scroll | `ion-modal` con breakpoints | `mode` por plataforma, `env(safe-area-inset-*)`, `@capacitor/haptics`, sin hover-only |

---

## 3. Estándares por Plataforma

### iOS y iPadOS
- **Estructura:** Tab bar para 2–5 destinos principales (lugares, nunca acciones). `NavigationStack` con títulos grandes que colapsan al hacer scroll; títulos inline en niveles profundos.
- **Zonas seguras (`safe-area-off`):** Ningún elemento interactivo bajo Dynamic Island, indicador de inicio o esquinas redondeadas. Solo los fondos pueden extenderse borde a borde (`.ignoresSafeArea()`).
- **Controles e Iconos:** Usar `Toggle`, `Picker`, `Stepper`, `Menu`, context menus y swipe actions nativos. Iconos exclusivamente con **SF Symbols** al peso y escala del estilo de texto (no mezclar sets web).
- **Tipografía y Color (`fixed-text-size`):** Dynamic Type (`.largeTitle` a `.caption2`). Fuentes custom escaladas con `relativeTo:` o `UIFontMetrics`. Colores semánticos (`label`, `secondaryLabel`, `systemBackground`, `separator`) para que soporten modo oscuro y alto contraste.
- **Feedback:** Respetar *Reduce Motion* (reemplazar slides/parallax por crossfade) y usar `.sensoryFeedback` / `UIFeedbackGenerator` solo en confirmaciones y cambios de selección.

### Android
- **Estructura:** `NavigationBar` (3–5 destinos) en teléfonos; `NavigationRail` o cajón permanente en tablets/plegables. Nunca estirar un layout de teléfono en una tablet.
- **Back Predictivo (`back-gesture`):** El botón/gesto atrás del sistema debe funcionar siempre. Interceptar solo para evitar pérdida real de datos usando `OnBackPressedCallback` o `BackHandler` (nunca `onBackPressed`).
- **Edge-to-Edge e Insets:** Respetar status bar, barra de navegación, cutout y teclado virtual (`WindowInsets.safeDrawing`, `Modifier.imePadding()`).
- **Controles y Material 3:** Botones filled, tonal, outlined y text; chips, snackbars (con acción de deshacer cuando aplique) y bottom sheets. Iconos con **Material Symbols** en un solo estilo. Prohibido usar switches o chevrons estilo iOS en Android.
- **Tipografía y Color (`template-theme`):** Escala tipográfica Material en `sp` (nunca `dp` ni tamaños fijos para texto). Roles semánticos (`primary`, `surface`, `surfaceContainer`, `outline`, `error`), sin hex crudos en componentes. Si `Color.kt` aún conserva `Purple40` y `Purple80` de la plantilla inicial, el diseño no tiene decisiones de color reales.

### Tells Específicos Cross-Platform
- **React Native / Expo:** Abuso de `TouchableOpacity` con fade por defecto en vez de `Pressable` con estado presionado real; `Alert.alert` para todo; un único `SafeAreaView` en raíz que deja headers/tabs doblemente acolchados; restos de plantilla Expo (`ParallaxScrollView`, `HelloWave`).
- **Flutter:** Widgets Material en iOS donde existen `.adaptive` o Cupertino; `Colors.deepPurple` de `flutter create`; uso obsoleto de `WillPopScope` (rompe predictive back, usar `PopScope`); `TextScaler` fijo o recortado para ocultar desbordamientos.
- **Ionic / Capacitor:** Forzar `mode="md"` en iOS o `mode="ios"` en Android sin motivo de marca; falta de `viewport-fit=cover`.

---

## 4. Verificación en Emulador / Dispositivo

### iOS Simulator (`xcrun simctl`)
```bash
# Captura de pantalla (usar UDID si hay varios activos)
xcrun simctl io booted screenshot screen.png

# Activar modo oscuro
xcrun simctl ui booted appearance dark

# Activar texto al tamaño máximo de accesibilidad (restaurar con 'large' al terminar)
xcrun simctl ui booted content_size accessibility-extra-extra-extra-large
```
*Verificar siempre en un iPhone pequeño (tamaño SE) y en iPad Split View si aplica.*

### Android Emulator / Device (`adb`)
```bash
# Captura de pantalla
adb exec-out screencap -p > screen.png

# Activar tema oscuro
adb shell cmd uimode night yes

# Activar escala de fuente 2.0x (leer valor previo con 'get' y restaurar al terminar)
adb shell settings get system font_scale
adb shell settings put system font_scale 2.0
```
*Nota: Los emuladores/simuladores validan layout y contraste; los gestos, háptica, tasa de refresco y rendimiento requieren hardware físico (reportar explícitamente qué se usó).*
