# Metodología de Ingeniería Inversa y Auditoría Forense de Repositorios de Código

Guía integral para tomar cualquier carpeta de repositorio de código fuente suministrada por un usuario y deconstruir su arquitectura, flujos de datos, modelos, lógica de negocio y contratos, garantizando una cobertura del 100% sin dejar cabos sueltos.

---

## 1. El Protocolo de 5 Fases

```mermaid
flowchart LR
    F1["Fase 1: Cartografía & Inventario"] --> F2["Fase 2: Puntos de Entrada & Fronteras"]
    F2 --> F3["Fase 3: Dominio & Algoritmos"]
    F3 --> F4["Fase 4: Verificación & Cobertura"]
    F4 --> F5["Fase 5: Síntesis & Blueprints"]
```

### Fase 1: Cartografía e Inventario de Código
Ejecutar el script de inventario embebido en la skill:
```bash
python scripts/inventory_repo.py /ruta/al/repositorio --output-dir /tmp/repo_audit
```
- Identifica el número exacto de archivos y líneas de código por lenguaje.
- Detecta ecosistemas (Node.js, Python, Rust, Go, Java/Android, .NET).
- Calcula el ratio de tests vs. código de producción.

### Fase 2: Puntos de Entrada y Fronteras Externas
Localiza todos los puntos por donde el mundo exterior se comunica con el sistema:
1. **Interfaces de Usuario (UI):** Rutas de frontend (React, Angular, Vue, Next.js, Svelte).
2. **APIs y Controladores:** Endpoints REST, GraphQL, gRPC, RPC, WebSockets.
3. **Comandos CLI:** Argumentos de línea de comandos, flags y variables de entorno.
4. **Trabajadores en Segundo Plano:** Tareas cron, colas Redis/RabbitMQ, Kafka consumers.
5. **Fronteras de Almacenamiento:** Conexiones a bases de datos (SQL, NoSQL, SQLite), llamadas a APIs de terceros.

### Fase 3: Dominio, Algoritmos y Máquinas de Estado
Rastrear las entidades centrales del negocio:
- **Esquemas de Datos:** Modelos de base de datos (Prisma, TypeORM, SQLAlchemy, migraciones SQL).
- **Invariantes y Reglas:** ¿Qué validaciones ocurren antes de mutar el estado?
- **Algoritmos Propietarios:** Fórmulas de cálculo de precios, lógica de emparejamiento, deduplicación, criptografía.

### Fase 4: Verificación y Ledger de Cobertura
Cruzar las afirmaciones de la documentación con el código real:
- ¿El README promete features que no están implementados?
- ¿Existen rutas de error o excepciones que se silencian de forma insegura?
- ¿Hay código muerto (`dead code`) o dependencias no utilizadas?

### Fase 5: Dossier Final y Blueprints
Elaborar el informe final siguiendo el estándar de evidencia ([`01_evidence_ledger_rules.md`](01_evidence_ledger_rules.md)), incluyendo diagramas Mermaid de arquitectura y flujos de secuencia.
