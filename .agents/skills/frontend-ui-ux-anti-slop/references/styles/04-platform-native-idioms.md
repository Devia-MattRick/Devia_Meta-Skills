# Estilo S-04 — Idiomas Nativos de Plataforma (iOS HIG vs. Android Material 3)

Cuando el objetivo es una aplicación nativa o adaptativa, respetar los modismos nativos de cada plataforma en lugar de imponer convenciones web o mezclar idiomas entre iOS y Android.

---

## 1. iOS (Human Interface Guidelines)

- **Navegación y Estructura:**
  - Respetar *safe areas* (Dynamic Island, barra de inicio).
  - *Tab bar* inferior con `2–5` secciones (nunca poner acciones en la tab bar).
  - Preservar el gesto nativo de retroceso desde el borde izquierdo (*edge-swipe back*).
  - Títulos grandes (*Large Titles*) que colapsan suavemente al hacer scroll.
- **Tipografía y Color:**
  - **Dynamic Type** obligatorio (San Francisco UI, cuerpo `17pt`, piso absoluto `11pt`).
  - Colores semánticos del sistema y **materiales nativos del sistema** (prohibido glassmorphism fabricado a mano).
- **Iconos y Tacto:**
  - **SF Symbols** coherentes con el peso tipográfico.
  - Áreas táctiles mínimas de **`44×44pt`**.
- **Verificación:** Inspeccionar en Simulator (`xcrun simctl`) y probar VoiceOver.

---

## 2. Android (Material Design 3)

- **Navegación y Estructura:**
  - Navegación adaptativa por ancho: barra inferior (`3–5` destinos) en compacto → *Navigation Rail* / *Drawer* en expandido.
  - Soportar **Predictive Back** y *edge-to-edge* respetando *window insets*.
  - Máximo `1` **FAB** (Floating Action Button) reservado para la única acción primaria de la pantalla.
  - Preferir **Snackbars** (con acción opcional) sobre *Toasts*.
- **Tipografía y Color:**
  - Escala tipográfica Material (Roboto) usando siempre unidades **`sp`** (nunca `px` para texto).
  - Roles de color Material + **Dynamic Color (Material You)** con paleta estática de respaldo.
  - **Elevación tonal** (tinte de superficie progresivo) como lenguaje principal de profundidad.
- **Tacto y Verificación:**
  - Áreas táctiles mínimas de **`48×48dp`** con separación `>= 8dp`.
  - Inspeccionar en Emulator (`adb`) y probar TalkBack.

---

## 3. Antipatrón "Website in a Phone" y Bloques Nativos por Stack

*(Migrado de `anti-slop-practices` / `unslop-anything` MIT)*

### 3.1 Señales del Antipatrón "Website in a Phone"
- **Menú hamburguesa (`drawer-nav`):** Ocultar 3–5 destinos principales en un cajón lateral en lugar de `TabView` / `NavigationBar`.
- **Secciones de marketing dentro de la app:** Heroes centrados, grillas de features o footers de 4 columnas en pantallas operativas.
- **Controles dependientes de hover (`hover-only`):** En proyectos universales, proteger siempre con `@media (hover: hover)`.
- **Botones de retroceso artesanales (`back-gesture`):** Barras custom que rompen *edge-swipe back* (iOS) o *predictive back* (Android).
- **Modales centrados:** Usar diálogos web centrados en lugar de `sheet` con detents / `ModalBottomSheet` o navegación *push*.
- **Enlaces diminutos de texto** como acción principal en lugar de botones o filas nativas.

### 3.2 Bloques Constructivos Nativos por Stack (8 Stacks)

| Stack | Navegación | Listas y Refresco | Hojas (Sheets) | Acabado Nativo |
|---|---|---|---|---|
| **SwiftUI** | `NavigationStack`, `TabView` | `List`, `.swipeActions`, `.refreshable` | `.sheet` + `.presentationDetents` | SF Symbols, `.font(.body)`, `ContentUnavailableView`, `.sensoryFeedback` |
| **UIKit** | `UINavigationController`, `UITabBarController` | `UICollectionView` lists, `UIRefreshControl` | `UISheetPresentationController` | SF Symbols, `preferredFont(forTextStyle:)`, `UIContentUnavailableConfiguration` |
| **Jetpack Compose** | `Scaffold`, `TopAppBar`, `NavigationBar`, `NavigationSuiteScaffold` | `LazyColumn` con `key`, `PullToRefreshBox` | `ModalBottomSheet` | `MaterialTheme.typography`, `WindowInsets.safeDrawing`, `Modifier.imePadding()` |
| **React Native / Expo** | Native stack, native tabs | `FlatList` / `FlashList`, `RefreshControl` | `presentation: 'formSheet'` | `Pressable`, `react-native-safe-area-context`, `KeyboardAvoidingView`, `expo-haptics` |
| **Flutter** | `NavigationBar`, `CupertinoTabBar` | `ListView.builder`, `RefreshIndicator`, `CupertinoSliverRefreshControl` | `showModalBottomSheet` | `Theme.of(context).textTheme`, `SafeArea`, `.adaptive`, `HapticFeedback` |
| **Angular Native** | Native stack y tabs propios | Lista nativa virtualizada | Presentación modal nativa | Renderiza sobre Fabric de RN; aplicar fila de RN vía componentes Angular |
| **NativeScript Angular** | `page-router-outlet`, `ActionBar`, `TabView` | `ListView` | `ModalDialogService` | `iosOverflowSafeArea`, estilos tipográficos de plataforma, sin hover web |
| **Ionic / Capacitor** | `ion-tabs`, `ion-nav`, `ion-header` | `ion-list`, `ion-refresher`, virtual scroll | `ion-modal` con breakpoints | `mode` por plataforma, `env(safe-area-inset-*)`, `@capacitor/haptics` |

### 3.3 Tells Específicos Cross-Platform y Comandos de Verificación
- **React Native / Expo:** Abuso de `TouchableOpacity` en vez de `Pressable`; `Alert.alert` para todo; único `SafeAreaView` en raíz causando doble padding; restos de plantilla (`ParallaxScrollView`, `HelloWave`).
- **Flutter:** Widgets Material en iOS existiendo `.adaptive`/Cupertino; `Colors.deepPurple` de `flutter create`; `WillPopScope` obsoleto (usar `PopScope`); `TextScaler` recortado.
- **Ionic / Capacitor:** Forzar `mode="md"` en iOS o `mode="ios"` en Android sin motivo; falta de `viewport-fit=cover`.
- **Android `Color.kt` (`template-theme`):** Conservar `Purple40`/`Purple80` de plantilla indica ausencia de decisiones de color reales.
- **Comandos de Verificación:**
  - **iOS Simulator:** `xcrun simctl io booted screenshot screen.png` · `xcrun simctl ui booted appearance dark` · `xcrun simctl ui booted content_size accessibility-extra-extra-extra-large` (restaurar con `large`). Probar en iPhone pequeño (SE) e iPad Split View.
  - **Android Emulator/Device:** `adb exec-out screencap -p > screen.png` · `adb shell cmd uimode night yes` · `adb shell settings put system font_scale 2.0` (leer/restaurar con `get`). *(Gestos, háptica y rendimiento requieren hardware físico.)*
