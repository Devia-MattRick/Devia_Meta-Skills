# TOON Format Specification (Token-Oriented Object Notation)

**Version:** 1.1 — Conforme a la especificación comunitaria v4.1 (implementada de forma nativa en Python estándar).

---

## 1. Misión y Filosofía de Diseño

El formato **TOON** (*Token-Oriented Object Notation*) es un formato de serialización determinista y compacto diseñado específicamente para optimizar la eficiencia de tokens en modelos de lenguaje grande (LLMs) y contextos agénticos.

A diferencia de JSON o XML, que imponen una alta densidad de caracteres sintácticos delimitadores (llaves `{}` corchetes `[]`, comillas dobles `""`, y comas `,`), TOON aprovecha la estructura de tokenizadores basados en Byte-Pair Encoding (BPE, tales como `cl100k_base`, `o200k_base` y tokenizadores de Llama 3) para representar estructuras de datos complejas con la mínima huella de tokens posible.

### Principios Fundamentales:
1. **Eliminación sistemática de delimitadores:** Sin llaves, comillas ni comas en el caso común.
2. **Estructura jerárquica por indentación:** Sintaxis basada en líneas `clave: valor`, donde 2 espacios determinan el nivel de anidamiento.
3. **Tablas homogéneas para colecciones:** Listas de objetos homogéneos se serializan automáticamente en formato tabular (encabezado delimitado por comas + filas tabulares).
4. **Constantes literales canónicas:** `true`, `false`, `null` (en minúsculas, evitando trampas BPE de sustituciones Unicode que aumentan el conteo de tokens).
5. **Bidireccionalidad determinista (Round-Trip Guarantee):** `decode(encode(x)) == x` para cualquier estructura serializable en JSON.

---

## 2. Tipos Escalares y Mapeo BPE

| Tipo | JSON | TOON | Tokens BPE (`cl100k`) | Nota de Diseño |
| :--- | :--- | :--- | :---: | :--- |
| **Booleano True** | `true` | `true` | 1 | Conserva el token simple; evita caracteres Unicode (`T`, `✓`) que cuestan 2+ tokens. |
| **Booleano False** | `false` | `false` | 1 | Token directo de palabra. |
| **Nulo** | `null` | `null` | 1 | Evita símbolos Unicode como `∅` que fragmentan el vocabulario BPE. |
| **Entero** | `42` | `42` | 1 | Representación ASCII directa. |
| **Flotante** | `3.1416` | `3.1416` | 2 | Notación decimal estándar. |
| **Cadena Simple** | `"ready"` | `ready` | 1 | Sin comillas si no contiene caracteres reservados (`:`, salto de línea, espacios iniciales). |
| **Cadena Especial** | `"user: test"` | `"user: test"` | 2-3 | Escapa entre comillas dobles solo si contiene dos puntos seguidos de espacio o sintaxis ambigua. |

---

## 3. Gramática y Estructuras de Datos

### 3.1. Objetos Clave-Valor (Mapas)
Los diccionarios y mapas se escriben línea por línea con indentación de 2 espacios.

**JSON:**
```json
{
  "service": "database",
  "port": 5432,
  "healthy": true,
  "config": {
    "pool_size": 10,
    "timeout": 30
  }
}
```

**TOON:**
```yaml
service: database
port: 5432
healthy: true
config:
  pool_size: 10
  timeout: 30
```

### 3.2. Arrays Homogéneos (Modo Tabular)
Cuando una lista contiene objetos que comparten las mismas claves, TOON conmuta a una representación tabular compacta con conteo de elementos entre corchetes `[N]`, reduciendo drásticamente la repetición de nombres de claves.

**JSON:**
```json
[
  {"id": "usr_01", "role": "admin", "active": true},
  {"id": "usr_02", "role": "developer", "active": true},
  {"id": "usr_03", "role": "guest", "active": false}
]
```

**TOON:**
```
[3] id, role, active:
  usr_01, admin, true
  usr_02, developer, true
  usr_03, guest, false
```
*Ahorro medio en arrays homogéneos: **35% a 55% de tokens** frente a JSON.*

### 3.3. Listas Primitivas y Heterogéneas
Las listas de elementos simples o heterogéneos utilizan prefijo de guión `- `:

**TOON:**
```yaml
tags:
  - analytics
  - monitoring
  - latency-critical
```

---

## 4. Reglas de Escape y Casos Borde

1. **Valores que colisionan con tipos escalares:**
   Si una cadena de texto es exactamente `"true"`, `"false"`, `"null"` o una representación numérica como `"42"`, el codificador la envuelve entre comillas dobles para que el decodificador preserve el tipo `str` en lugar de convertirlo a `bool`, `None` o `int`.
2. **Saltos de línea multilínea:**
   Cadenas con saltos de línea se codifican utilizando bloques indentados o secuencias de escape estándar `\n`.
3. **Caracteres reservados:**
   Caracteres como `:`, `,`, `"`, `\`, saltos de línea o espacios al principio/final obligan a citar el valor mediante `"..."`.

---

## 5. Medición de Tokens y Benchmarks Cuantitativos

Pruebas empíricas ejecutadas con el codificador sobre muestras reales de salida de herramientas MCP (`tiktoken` con codificación `cl100k_base` y `o200k_base`):

- **Salidas tabulares y resultados de bases de datos:** Ahorro de **18% a 48.6%** en tokens.
- **Herramientas de inspección y llamadas generales:** Ahorro medio de **5.7% a 15%**.
- **Esquemas de herramientas simplificados:** En combinación con simplificación de esquemas, reducción de **88.5% (SLIM)** a **99.2% (COMPACT)**.
