# Invariantes de Clean Architecture & Aislamiento de Capas

Todo desarrollo, feature o refactorización formulado en `devia-agentic-workflow` debe respetar la regla de dependencia canónica de Clean Architecture: **el código de capas internas jamás debe depender de capas externas**.

---

## 1. El Mapa Canónico de Capas

```
┌────────────────────────────────────────────────────────┐
│  CAPA 4: INFRAESTRUCTURA & FRAMEWORKS                 │
│  (Base de datos, HTTP Clients, UI, CLI, Filesystem)    │
│  ┌──────────────────────────────────────────────────┐  │
│  │  CAPA 3: ADAPTADORES DE INTERFAZ                 │  │
│  │  (Controladores, Presenters, Gateways, DTOs)     │  │
│  │  ┌────────────────────────────────────────────┐  │  │
│  │  │  CAPA 2: CASOS DE USO (APLICACIÓN)         │  │  │
│  │  │  (Orquestación, Reglas de Negocio App)     │  │  │
│  │  │  ┌──────────────────────────────────────┐  │  │  │
│  │  │  │  CAPA 1: DOMINIO & ENTIDADES         │  │  │  │
│  │  │  │  (Modelos Puros, Value Objects)      │  │  │  │
│  │  │  └──────────────────────────────────────┘  │  │  │
│  │  └────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

---

## 2. Invariantes Inquebrantables

### Invariante 1: Independencia de Frameworks
- La Capa de Dominio (Capa 1) y los Casos de Uso (Capa 2) no deben importar decoradores, tipos o utilidades de frameworks específicos (Express, Fastify, Angular, React, Django, Axum).
- Si el framework cambia mañana, la lógica central de negocio no debe modificarse.

### Invariante 2: Inversión de Dependencias en E/S
- El dominio define las interfaces o puertos (ej. `UserRepositoryInterface`, `LoggerInterface`).
- La Capa de Infraestructura implementa los adaptadores concretos (ej. `PostgresUserRepository`, `ConsoleLogger`).
- Las dependencias apuntan **hacia adentro**, nunca hacia afuera.

### Invariante 3: Inmutabilidad y Branded Types
- Preferir estructuras inmutables en el dominio.
- Utilizar tipos marcados (*Branded Types* o *Newtypes*) para identificadores de negocio (ej. `TenantId`, `UserId`) evitando el anti-patrón de pasar strings planos propensos a intercambios accidentales de parámetros.

### Invariante 4: Cero Fuga de Detalles de Base de Datos
- Las entidades de dominio no conocen conceptos SQL, nombres de columnas, claves foráneas crudas ni esquemas ORM.
- El mapeo entre registros de persistencia y entidades de dominio se realiza de forma estricta en la Capa 3 (Adaptadores).
