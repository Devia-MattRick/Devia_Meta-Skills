# Guía de Triage y Análisis de Binarios Nativos

Cubre la inspección, desensamblado, decompilación y concordancia de funciones para ejecutables nativos: **PE (Windows)**, **ELF (Linux/Unix/Android)**, **Mach-O (macOS/iOS)** y arquitecturas heredadas (**DOS MZ/COM**).

---

## 1. Triage Inicial Rápido (Cero Dependencias)

Ejecuta el script autónomo de triage embebido en la skill:
```bash
python scripts/rea_triage.py /ruta/al/binario --json
python scripts/entropy_analyzer.py /ruta/al/binario
python scripts/string_harvester.py /ruta/al/binario --category url
```

### Indicadores Clave de Entropía:
- **< 5.0:** Código simple, texto ASCII plano o grandes bloques de ceros/padding.
- **5.0 – 6.8:** Código máquina x86/ARM estándar compilado por GCC/Clang/MSVC.
- **> 7.2:** Datos comprimidos (zlib, lzma) o cifrados (AES, ChaCha20). Sospecha inmediata de *Packer* (UPX, Themida, VMProtect) o *Crypter*.

---

## 2. Ecosistema de Motores de Decompilación

Si se requiere decompilar código C/C++ a nivel de función:

### Opción A: Motor REA Global (Desacoplado vía npx)
Si el comando `rea` está disponible en el entorno o vía `npx`:
```bash
# Abrir sesión nativa y obtener visión general
npx -y rea-agents@latest binary-overview /ruta/al/binario --json

# Decompilar procedimiento específico
npx -y rea-agents@latest procedure-pseudo-code 0x140001000 --json

# Rastrear grafo de llamadas (Call Graph)
npx -y rea-agents@latest get-call-graph 0x140001000 --depth 2 --json
```

### Opción B: Ghidra Headless Local
Si Ghidra está instalado en la máquina (`ghidra_home`):
```bash
analyzeHeadless /tmp/ghidra_project TempProj -import /ruta/al/binario -postScript DecompileAll.java
```

### Opción C: Herramientas Estándar del Sistema Operativo
- **GNU objdump / llvm-objdump:**
  ```bash
  objdump -d -M intel /ruta/al/binario > disassembly.asm
  objdump -p /ruta/al/binario  # Encabezados, imports y exports
  ```
- **Readelf (Linux ELF):**
  ```bash
  readelf -h /ruta/al/binario  # ELF Header
  readelf -S /ruta/al/binario  # Section Headers
  readelf -s /ruta/al/binario  # Symbol Table
  ```
- **Rizin / Cutter CLI:**
  ```bash
  rizin -q -c "aaa; afl" /ruta/al/binario  # Análisis completo y listar funciones
  ```

---

## 3. Dossier de Funciones y Algoritmo de Matching

Al comparar funciones entre versiones o reconstruir algoritmos:
1. **Firma de la Función:** Convención de llamada (`__cdecl`, `__fastcall`, `__stdcall`, `sysv_abi`), tipos de argumentos y tipo de retorno.
2. **Grafo de Flujo de Control (CFG):**
   - Conteo de bloques básicos.
   - Conteo de aristas condicionales e incondicionales.
   - Complejidad Ciclomática: $M = E - N + 2P$.
3. **Referencias Cruzadas (Xrefs):**
   - Callers (quién la llama).
   - Callees (a quién llama).
   - Literales de cadena leídos dentro de la función.
   - Constantes numéricas y máscaras criptográficas (e.g. constantes de SHA-256 o matrices S-Box de AES).
