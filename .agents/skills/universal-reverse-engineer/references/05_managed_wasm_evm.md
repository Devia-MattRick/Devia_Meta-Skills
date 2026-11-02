# Código Administrado, WebAssembly, Smart Contracts EVM y Motores de Videojuegos

Cubre tecnologías basadas en máquinas virtuales y runtimes: ensamblados **.NET (CIL)**, módulos **WebAssembly (WASM)**, bytecode de **Ethereum (EVM)** y motores como **Unity (IL2CPP)** y **Godot (PCK)**.

---

## 1. Ensamblados .NET y Bytecode CIL

Los ejecutables y DLLs de .NET son archivos PE estándar con una cabecera de runtime CLR (ECMA-335).

### Características Clave:
- **Metadatos `#~` o `#-`:** Tablas de tipos (`TypeDef`), métodos (`MethodDef`), campos (`FieldDef`) e imports (`MemberRef`).
- **IL Bytecode:** Código intermedio en pila virtual (`ldarg.0`, `callvirt`, `stloc.0`).
- **Decompilación:** Al no compilar a código máquina nativo (a menos que se use .NET NativeAOT), los ensamblados .NET conservan el 100% de la jerarquía de clases, firmas de métodos y tipos de datos.

### Herramientas Recomendadas:
- **ILSpy / dnSpy:** Decompilación interactiva completa a C# original.
- **ILVerify / monodis:** Desensamblado de CIL en consola.

---

## 2. WebAssembly (WASM / WAT)

Los archivos `.wasm` son binarios modulares para navegadores y runtimes WASI.

### Estructura de Secciones WASM:
1. `Type (1)`: Firmas de funciones (parámetros y retornos).
2. `Import (2)`: Funciones importadas del entorno host (e.g. `env.console_log`, `wasi_snapshot_preview1`).
3. `Function (3)`: Asignación de índices de función a firmas de tipo.
4. `Table (4)`: Tablas de punteros a funciones indirectas.
5. `Memory (5)`: Declaración de memoria lineal inicial y máxima.
6. `Global (6)`: Variables globales mutables e inmutables.
7. `Export (7)`: Nombres de funciones accesibles desde el host.
8. `Code (10)`: El cuerpo ejecutable en bytecode de pila.
9. `Data (11)`: Segmentos de datos precargados en memoria lineal (strings, buffers estáticos).

### Decompilación con WABT (WebAssembly Binary Toolkit):
```bash
# Convertir binario WASM a formato de texto legible WAT
wasm2wat module.wasm -o module.wat

# Inspeccionar cabecera y secciones
wasm-objdump -h -x module.wasm
```

---

## 3. Smart Contracts y Bytecode EVM (Ethereum)

Los contratos compilados en Solidity o Vyper residen en la blockchain como secuencias de bytes hexadecimales.

### Desensamblado y Decompilación:
1. **Dispatcher (Manejador de Funciones):**
   Los primeros bytes de un contrato ejecutan típicamente:
   `PUSH4 0xXXXXXXXX` (los primeros 4 bytes del hash Keccak-256 de la firma del método, e.g. `transfer(address,uint256)` -> `0xa9059cbb`).
   `EQ`
   `PUSH2 0xYYYY`
   `JUMPI` (salta al cuerpo de la función si coincide).
2. **EVMole / Heimdall:** Decompiladores ligeros que extraen selectores de funciones, argumentos inferidos y si la función modifica estado o es `view`/`pure`.

---

## 4. Unity IL2CPP (Unity Game Engine)

En juegos compilados con IL2CPP, el código C# se convierte a C++ y luego a binario nativo, separando los metadatos de los opcodes:
- `global-metadata.dat`: Contiene nombres de clases, métodos, campos y literales de cadena (versiones 24 a 39).
- `GameAssembly.dll` o `libil2cpp.so`: El binario nativo con la implementación compilada en C++.

### Procedimiento de Análisis:
1. Con herramientas como `Il2CppDumper`, se cruza el archivo `global-metadata.dat` con el ejecutable nativo.
2. Genera un archivo `dump.cs` con todas las firmas de clases originales y las direcciones de memoria de cada método en el binario nativo.

---

## 5. Archivos Godot PCK

Los paquetes de Godot (`.pck`) empaquetan escenas `.tscn`, scripts `.gd` compilados a bytecode `.gdc` y recursos visuales.
- El script autónomo `rea_triage.py` detecta la firma mágica `GDPC`.
- Pueden desempaquetarse con herramientas como `gdsdecomp` para recuperar los scripts GDScript originales.
