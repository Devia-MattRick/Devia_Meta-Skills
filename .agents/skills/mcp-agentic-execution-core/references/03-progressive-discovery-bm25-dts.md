# Dimensión 03: Descubrimiento Progresivo (Progressive Disclosure) vía BM25 Offline y Tipado `.d.ts`

> **Autoridad:** Módulo de referencia técnica especializada para la skill `agentic-execution-core`.  
> **Propósito:** Documentar la mecánica de la cascada de descubrimiento en 3 niveles, sustituir la precarga global masiva por exploración bajo demanda, indexar catálogos mediante BM25 offline en microsegundos y sintetizar interfaces de TypeScript (`.d.ts`) JIT para eliminar el *Context Rot*.

---

## 1. La Cascada de Descubrimiento en 3 Niveles

Frente al dilema entre saturar la ventana de inferencia o dejar al modelo a ciegas, la arquitectura unificada establece una cascada estricta:

```
┌────────────────────────────────────────────────────────────────────────┐
│               CASCADA DE DESCUBRIMIENTO PROGRESIVO DE 3 NIVELES        │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 0: ÍNDICE GLOBAL COMPACT EN PROMPT (~580 tokens para 255 tools) │
│ • Expone solo calificador servidor:nombre_herramienta.                 │
│ • Huella estática de ~2.2 tokens por herramienta.                      │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 1: BÚSQUEDA LÉXICA BM25 OFFLINE (<4 ms / Cero Tokens de LLM)     │
│ • Invocación a primitive core:search(query="...").                     │
│ • doc_router.py puntúa con BM25 sin red, sin embeddings y sin coste.   │
├────────────────────────────────────────────────────────────────────────┤
│ NIVEL 2: ENTREGA DE INTERFAZ TIPADA TYPESCRIPT (.d.ts)                 │
│ • Retorna firmas asíncronas fuertemente tipadas:                       │
│   declare namespace database {                                         │
│     function query(params: { sql: string }): Promise<Row[]>;           │
│   }                                                                    │
│ • Ahorro del 35% al 55% de tokens respecto a JSON Schema OpenAPI.      │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Comparativa Volumétrica: OpenAPI JSON Schema vs. TypeScript `.d.ts`

Al proyectar una superficie empresarial de 2.500 endpoints de API (ej. infraestructura Cloudflare o catálogos ERP masivos), las divergencias volumétricas demuestran la inviabilidad de los esquemas declarativos en el prompt:

| Métrica | JSON Schema Indentado | JSON Schema Minificado | TypeScript `.d.ts` | Ventaja Neta de `.d.ts` |
| :--- | :---: | :---: | :---: | :---: |
| **Bytes promedio / endpoint** | ~1.525 B | ~1.093 B | **~460 – 695 B** | -36.4% a -57.9% en bytes |
| **Tokens BPE / endpoint** | ~450 – 480 tok | ~390 – 425 tok | **~190 – 290 tok** | **-31.7% a -55.2% en tokens** |
| **Catálogo de 2.500 endpoints**| ~1.170.000 tokens | ~1.010.000 tokens | **~475.000 tokens** | Ahorro masivo de >500.000 tokens |

Al combinar `.d.ts` con la primitiva `search()`, el modelo nunca carga los 475.000 tokens simultáneamente: **mantiene una huella estática fijada en ~1.000 tokens constantes**.

---

## 3. Dinámica en Producción: Single-Turn vs. Two-Turn

La experiencia empírica en sistemas de producción demuestra que no todas las solicitudes requieren una ronda de búsqueda previa:

### 3.1 Resolución en Un Solo Viaje (Single-Turn: 65% – 70% del Tráfico)
- El modelo sintetiza directamente la llamada a `core:execute` sin invocar `search()`.
- Ocurre cuando las herramientas involucradas pertenecen a espacios de nombres comunes (ej. `github.*`, `database.*`, `file.*`) y sus interfaces ya fueron observadas o cacheadas en turnos previos de la sesión.

### 3.2 Resolución en Dos Viajes (Two-Turn: 30% – 35% del Tráfico)
- Turno 1: El agente invoca `core:search({ query: "stripe webhook customer refund" })`.
- El motor BM25 devuelve las 2 signaturas `.d.ts` exactas con comentarios JSDoc de parámetros en 3 ms.
- Turno 2: El agente sintetiza el script orquestador en `core:execute` con pleno conocimiento de los tipos de argumentos, erradicando alucinaciones sintácticas.
