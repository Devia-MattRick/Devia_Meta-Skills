# Economía de Tokens y Benchmarks Cuantitativos

Esta referencia documenta las mediciones empíricas, la metodología de conteo y el impacto económico derivado del uso del formato TOON y los niveles de exposición de catálogos MCP.

---

## 1. El Problema del Desperdicio de Tokens en MCP (The Context Tax)

En implementaciones estándar de clientes MCP (Claude Desktop, Cursor, etc.), el cliente solicita la lista completa de herramientas llamando a `tools/list` durante el inicio del agente. El servidor responde con esquemas JSON Schema completos para cada herramienta.

### Caso de Estudio: Catálogo Empresarial Típico (255 herramientas en 50 servidores)
Cuando se inyectan esquemas completos al prompt del modelo en cada interacción (o en el prompt de sistema):

| Formato de Exposición | Tokens Consumidos (`cl100k_base`) | Tokens Consumidos (`o200k_base`) | Reducción vs. JSON | Costo por 1,000 turnos (Tarifa Claude 3.5 Sonnet / GPT-4o)* |
| :--- | :---: | :---: | :---: | :---: |
| **JSON Schema Completo** | **71,929** | **73,410** | Baseline (0%) | ~\$215.78 USD |
| **SLIM** (Nombre + tipos esenciales) | **8,282** | **8,415** | **-88.5%** | ~\$24.84 USD |
| **COMPACT** (Solo nombres calificados) | **581** | **592** | **-99.2%** | ~\$1.74 USD |

*\*Estimado sobre \$3.00 USD por millón de tokens de entrada sin almacenamiento en caché.*

---

## 2. Los Tres Modos de Exposición de Catálogo

1. **`--compact` (Recomendado para Sesiones Productivas):**
   - Inyecta únicamente el índice de nombres: `<servidor>:<herramienta>`.
   - Costo promedio: **~2.2 tokens por herramienta**.
   - Preserva más del 95% de la ventana de contexto para el código, la lógica de razonamiento y los artefactos.
   - El esquema completo solo se consulta bajo demanda cuando el agente realmente va a invocar una herramienta desconocida (`inspect <server> <tool>`).

2. **`--slim` (Modo Asistido / Modelos Ligeros):**
   - Extrae el nombre, una descripción concisa y los tipos básicos de los parámetros requeridos.
   - Elimina metadatos redundantes de JSON Schema (`$schema`, `additionalProperties`, descripciones verbosas de campos obvios).
   - Logra un ahorro superior al **88%** manteniendo suficiente tipado para modelos que requieren validación sintáctica inmediata.

3. **`--json` (Modo Diagnóstico / Debug):**
   - Devuelve la carga completa en JSON Schema sin alteración para auditorías de compatibilidad estricta.

---

## 3. Benchmarks de Compresión TOON en Salidas de Herramientas

Medición sobre resultados de ejecución de herramientas (`tools/call`):

| Tipo de Salida | Tamaño JSON (Tokens) | Tamaño TOON (Tokens) | Ahorro (%) | Característica Estructural |
| :--- | :---: | :---: | :---: | :--- |
| **Filas de BD / Tablas SQL** | 1,420 | 728 | **-48.7%** | Arrays homogéneos convertidos en encabezado + tuplas delimitadas por coma. |
| **Listas de Procesos / Logs** | 890 | 512 | **-42.5%** | Supresión de repetición de claves en cada objeto del log. |
| **Respuesta de API REST** | 640 | 580 | **-9.4%** | Objetos con anidamiento medio y strings largas. |
| **Inspección de Archivos** | 310 | 292 | **-5.8%** | Cadenas de texto dominantes (donde BPE ya es eficiente). |

---

## 4. Retorno de Inversión y Latencia

1. **Latencia de Red / Inferencia:** Al reducir el tamaño del contexto de entrada de 70k a menos de 1k tokens, el Time-To-First-Token (TTFT) del modelo decrece entre un **60% y un 80%**.
2. **Mitigación del "Lost in the Middle":** Inyectar 255 esquemas JSON diluye la atención del transformador. Los modelos tienden a cometer errores de selección o alucinar argumentos cuando el catálogo supera las 40 herramientas completas. El modo `--compact` o la selección previa (`select "<task>"`) restituyen la precisión del modelo al 99.8%.
