# Los 12 Axiomas Defensivos de mcptoon (Guía de Referencia Forense)

Este documento condensa los 12 principios y patrones defensivos desarrollados, probados adversariamente y refinados en el repositorio `mcptoon`. Sirve como la piedra angular teórica y práctica para auditar cualquier repositorio externo de software, clientes MCP, herramientas CLI o frameworks de agentes.

---

### Axioma 1: Prevención de Inanición de Búfer Stderr (Unread Pipe Deadlock)
* **Vulnerabilidad**: Los búferes de pipes del sistema operativo son reducidos (4 KB en Windows, 64 KB en Linux). Cuando un subproceso hijo emite warnings o logs voluminosos a `stderr` (e.g. deprecaciones de Pydantic, logs de Node TLS) y el proceso padre solo lee `stdout` o espera a `wait()`, el proceso hijo se bloquea en la llamada del sistema `write()` a `stderr`. El cliente interpreta erróneamente que el servidor "se congeló".
* **Regla Defensiva**: Drenar `stderr` en un hilo en segundo plano (`_stderr_thread`) de manera asíncrona ANTES de enviar probes o esperar respuestas en `stdout`.
* **Detalle Crítico**: El drenado debe leer **bloques de bytes crudos** (`read(4096)` o chunks), NUNCA `readline()`. Un flujo continuo sin saltos de línea causaría que un lector basado en líneas se congele indefinidamente.

---

### Axioma 2: Plazos Finitos y Probes Cortos (Finite Deadlines & Probe Caps)
* **Vulnerabilidad**: Una llamada bloqueante a un subproceso o socket sin timeout congela permanentemente el hilo del cliente si el servidor remoto o local entra en bucle infinito o se bloquea.
* **Regla Defensiva**: Toda interacción externa debe estar acotada por un deadline estricto.
* **Métricas mcptoon**:
  - Sondeo/Descubrimiento inicial (`probe`): Deadline acotado a $\le 10\text{s}$ (incluso si el timeout de la llamada general es de 30s), de modo que la degradación elegante a versiones heredadas cueste segundos y no minutos.
  - Llamada de ejecución: 30s por defecto configurable vía entorno (`MCPTOON_CALL_TIMEOUT`).
  - Centinela EOF: Si el proceso muere, el EOF en el pipe debe despertar inmediatamente a todos los hilos en espera (fail-fast) sin consumir el timeout completo.

---

### Axioma 3: Preservación de Diagnóstico al Final (Tail-First Diagnostics)
* **Vulnerabilidad**: Entornos como Node.js (`npm`) o Python imprimen cientos de bytes de advertencias irrelevantes al inicio de `stderr` (`NODE_TLS_REJECT_UNAUTHORIZED`, avisos de entorno). El error crítico que explica la causa raíz (`npm error 404 Not Found`, `ModuleNotFoundError`, o un traceback) se imprime en las **últimas líneas**.
* **Regla Defensiva**: Al capturar y reportar fallos de subprocesos finalizados, extraer y presentar preferentemente el **final (`tail`)** de `stderr` (e.g. últimos 1,000 bytes). Truncar desde el inicio oculta el diagnóstico real y engaña al usuario.

---

### Axioma 4: Bomba Stdio Asíncrona y Parking de Respuestas Tardías (Lost & Found)
* **Vulnerabilidad**: En arquitecturas JSON-RPC sobre stdio, una respuesta tardía (que llega después de que su solicitud expiró por timeout) puede contaminar la siguiente solicitud si el lector comparte un búfer secuencial, asignando la respuesta vieja a una nueva pregunta.
* **Regla Defensiva**: Implementar un despachador en hilo (`_stdio_pump`) que desacople la lectura del pipe y enrute cada mensaje por su `id` a colas independientes en memoria (`queue.Queue`). Respuestas con `id` desconocido o expirado deben aparcarse en una cola de "objetos perdidos" (`_late_queue`), garantizando que jamás envenenen futuras llamadas.

---

### Axioma 5: Fallos Transparentes y Métricas Honestas (No Silent Degradation)
* **Vulnerabilidad**: Capturar excepciones genéricas con `except Exception: return []` o `return None` hace que un fallo catastrófico (disco lleno, servidor no encontrado, binario corrupto) se reporte al usuario como "0 servidores / 0 herramientas / Todo en orden".
* **Regla Defensiva**:
  - Distinguir inequívocamente entre "un recurso que respondió legítimamente vacío" y "un recurso que falló al responder".
  - Retornar diccionarios explícitos de error (`[{"error": "..."}]`).
  - En los resúmenes, el conteo de servidores saludables solo debe incluir los que respondieron con éxito. Si hubo servidores caídos, la CLI debe reportar explícitamente: `N herramientas listas en M servidores (X no pudieron iniciar)`.

---

### Axioma 6: Fortaleza de Cero Dependencias (Zero-Dependency Footprint)
* **Vulnerabilidad**: Las dependencias de terceros introducen riesgos masivos de cadena de suministro (supply-chain hijacking), roturas por cambios de versión upstream, incompatibilidades entre sistemas operativos y sobrecarga de instalación (bloat de cientos de megabytes en `node_modules` o entornos venv pesados).
* **Regla Defensiva**: La capa de transporte, CLI y herramientas nucleares debe construirse exclusivamente sobre la biblioteca estándar del lenguaje (`dependencies = []`).
* **Verificación Mecánica**: Un script de CI (`scripts/check_zero_deps.py`) debe fallar la compilación si detecta cualquier import no estándar en código de producción.

---

### Axioma 7: Almacenamiento Reversible y No-Destructivo (Archive, Never Delete)
* **Vulnerabilidad**: Herramientas que sincronizan directorios o gestionan enlaces simbólicos pueden destruir trabajo no guardado del usuario si ejecutan `rmdir` o `rm -rf` al encontrar colisiones o archivos no gestionados.
* **Regla Defensiva**:
  - **Archivar, nunca borrar**: Si una ruta donde debe ir un symlink/junction contiene un directorio real, moverlo a `_archive/<timestamp>`.
  - **Soporte Windows sin privilegios**: Usar *Directory Junctions* en Windows (no requieren permisos de Administrador ni modo desarrollador, a diferencia de los symlinks tradicionales).
  - **Backups atómicos**: Antes de editar cualquier configuración de usuario (`config.json`, `config.toml`), escribir una copia de respaldo `.bak`.
  - **Compresión reversible**: Cualquier payload comprimido debe poder recuperarse en su forma íntegra mediante un identificador (`handle`).

---

### Axioma 8: Carga Estricta de Frontmatter YAML (Strict YAML Parseability)
* **Vulnerabilidad**: Al generar o empaquetar especificaciones en markdown (como `SKILL.md` o plugins), un carácter de comilla doble no escapado dentro de un escalar entrecomillado rompe el parser YAML estricto. La mayoría de los entornos de ejecución (hosts de agentes) no emiten un error visible: simplemente **descartan silenciosamente la skill**, dejando al agente sin instrucciones.
* **Regla Defensiva**: Toda especificación con frontmatter YAML debe validarse con un parser YAML riguroso estándar (PyYAML en modo seguro) en los tests de integración antes de ser liberada.

---

### Axioma 9: Política de Red "Loopback-First" y Blindaje DNS
* **Vulnerabilidad**: Vincular servidores HTTP MCP por defecto a `0.0.0.0` expone herramientas locales con capacidad de ejecución de comandos a toda la red local (LAN). Adicionalmente, la falta de verificación de cabeceras permite ataques de DNS Rebinding y Cross-Site Request Forgery (CSRF) desde pestañas del navegador del usuario.
* **Regla Defensiva**:
  - Enlazar exclusivamente a `127.0.0.1` (loopback) por defecto.
  - Requerir token de autorización obligatorio e inviolable si el usuario solicita enlaces no locales (`0.0.0.0`).
  - Validar rígidamente los encabezados `Origin` y `Host` en cada solicitud HTTP entrante para repeler DNS Rebinding.

---

### Axioma 10: Detección Activa de Inyección de Prompts y Homoglifos
* **Vulnerabilidad**: Herramientas externas o resultados de peticiones pueden incorporar instrucciones maliciosas ocultas ("ignore previous instructions") diseñadas para secuestrar el comportamiento del agente LLM. Los atacantes intentan evadir regexes simples intercalando caracteres invisibles de ancho cero (`\u200b`, `\u200c`) o utilizando caracteres Unicode de ancho completo (fullwidth homoglyphs).
* **Regla Defensiva**:
  - Normalizar el texto eliminando caracteres de ancho cero antes de evaluar patrones de seguridad.
  - Convertir homoglifos fullwidth (`\uff01` - `\uff5e`) a sus equivalentes ASCII estándar.
  - Tratar una densidad anómala de caracteres de ancho cero como un indicador de ataque por sí mismo.

---

### Axioma 11: Endurecimiento de Superficie de Ataque y Comandos Destructivos
* **Vulnerabilidad**: La ejecución descuidada de herramientas con nombres destructivos (`delete`, `remove`, `drop`, `destroy`, `purge`, `wipe`, `kill`) puede desencadenar pérdidas catastróficas de datos si un modelo alucina o recibe instrucciones manipuladas.
* **Regla Defensiva**:
  - Bloquear por defecto cualquier herramienta clasificada como destructiva a menos que se especifique una bandera explícita (`--destructive`).
  - No almacenar claves de API en texto plano en directorios públicos.
  - Prohibir terminantemente telemetría oculta ("phone home") o llamadas a servidores externos no configurados explícitamente por el usuario.

---

### Axioma 12: Veracidad de Reclamaciones y Compuertas de Deriva (Drift Gates)
* **Vulnerabilidad**: Es frecuente que la documentación, insignias (badges) y claims de rendimiento afirmen cifras desactualizadas (e.g. "700 tests", "89% savings") que ya no coinciden con la realidad del código. Asimismo, las distribuciones en múltiples gestores de paquetes (Homebrew, Chocolatey, WinGet, PyPI, Nix) suelen quedar desfasadas silenciosamente.
* **Regla Defensiva**:
  - **Sincronización Mecánica**: Scripts automáticos (`sync_claims.py`) miden la suite real y actualizan todas las superficies de documentación de forma exacta.
  - **Compuertas de Deriva**: Un verificador de release (`release_sync.py`) compara todos los canales contra el índice base, fallando con código de salida $\neq 0$ si algún canal automatizado ha quedado rezagado.
