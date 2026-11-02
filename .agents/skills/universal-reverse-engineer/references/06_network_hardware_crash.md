# Redes, Hardware, Señales Lógicas y Crash Forensics

Cubre el análisis de tráfico de red (**PCAP/PCAPNG**), señales físicas de osciloscopio/analizador lógico (**sigrok**), volcados de memoria y fallos (**Linux Core Dumps**) e instrumentación dinámica con **Frida**.

---

## 1. Capturas de Tráfico de Red (PCAP / PCAPNG)

### Inspección con TShark y Capinfos
```bash
# Estadísticas generales del archivo de captura
capinfos capture.pcapng

# Listar conversaciones IP y volumen transferido
tshark -r capture.pcapng -q -z conv,ip

# Extraer peticiones HTTP completas (Método, Host, URI, User-Agent)
tshark -r capture.pcapng -Y "http.request" -T fields -e ip.src -e http.request.method -e http.host -e http.request.uri

# Extraer nombres de dominio consultados por DNS
tshark -r capture.pcapng -Y "dns.flags.response == 0" -T fields -e dns.qry.name | sort -u

# Extraer Server Name Indication (SNI) de TLS
tshark -r capture.pcapng -Y "tls.handshake.extensions_server_name" -T fields -e tls.handshake.extensions_server_name | sort -u
```

---

## 2. Decodificación de Señales Lógicas (sigrok-cli)

Para analizar grabaciones de pines digitales capturados con analizadores lógicos USB (Saleae, 24MHz 8ch clones):
```bash
# Decodificar bus I2C (canal 0 = SCL, canal 1 = SDA)
sigrok-cli -i capture.sr -P i2c:scl=0:sda=1 -B i2c=text

# Decodificar bus UART / Serial (canal 0 = RX a 115200 baudios)
sigrok-cli -i capture.sr -P uart:rx=0:baudrate=115200 -B uart=text

# Decodificar bus SPI (canal 0 = CLK, 1 = MOSI, 2 = MISO, 3 = CS)
sigrok-cli -i capture.sr -P spi:clk=0:mosi=1:miso=2:cs=3 -B spi=text
```

---

## 3. Análisis de Fallos y Core Dumps en Linux

Cuando un proceso nativo genera un fallo de segmentación (`SIGSEGV`) o aborto (`SIGABRT`), el núcleo puede emitir un archivo `core`:

### Estructura de un ELF Core Dump:
- `PT_NOTE`: Notas del kernel que contienen `NT_PRSTATUS` (registros de CPU de cada hilo al momento del crash: RIP/EIP, RSP, RBP, flags) y `NT_FILE` (mapa de memoria virtual y rutas de binarios/librerías cargadas).
- `PT_LOAD`: Segmentos de memoria del proceso al fallar (stack, heap, variables globales).

### Inspección con GDB / Pwndbg:
```bash
# Cargar ejecutable y core dump en GDB
gdb -q /ruta/al/binario /ruta/al/core

# En el prompt de GDB:
(gdb) bt full              # Backtrace completo con variables locales
(gdb) info registers       # Estado exacto de todos los registros
(gdb) x/16i $rip - 0x20    # Desensamblar las instrucciones previas y posteriores al crash
(gdb) info proc mappings   # Mapa de memoria virtual
```

---

## 4. Instrumentación Dinámica en Caliente con Frida

Frida inyecta un motor QuickJS o V8 dentro del proceso objetivo (Windows, Linux, macOS, Android, iOS) para hookear funciones en tiempo de ejecución:

### Script Básico de Intercepción (JavaScript):
```javascript
// Hookear una función nativa por nombre exportado o dirección
var targetFunc = Module.findExportByName("libtarget.so", "validate_license");
if (targetFunc) {
    Interceptor.attach(targetFunc, {
        onEnter: function (args) {
            console.log("[*] validate_license llamada con argumento:", args[0].readUtf8String());
        },
        onLeave: function (retval) {
            console.log("[*] Retorno original:", retval.toInt32());
            // Sobrescribir valor de retorno para forzar éxito (1)
            retval.replace(ptr(1));
            console.log("[*] Retorno modificado a 1");
        }
    });
}
```

### Ejecución de Frida:
```bash
# Inyectar en proceso en ejecución por nombre o PID
frida -n TargetApp.exe -l hook.js

# Lanzar y spawnear desde el inicio
frida -f /ruta/al/binario -l hook.js
```
