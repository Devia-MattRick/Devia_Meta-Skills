# Reconstrucción Clean-Room y Protocolo de Replicación de Software

Metodología exhaustiva inspirada en la suite **`replica-skill`** para clonar y reconstruir cualquier aplicación o funcionalidad en modo *Clean-Room* (reconstrucción de comportamiento sin infracción de derechos de autor).

---

## 1. La Regla de Oro Clean-Room

> [!IMPORTANT]
> **Reconstruir lo que la aplicación HACE, NUNCA lo que la aplicación POSEE.**
> - **Permitido:** Reconstruir flujos de usuario, estructura de datos, lógica de negocio, arquitectura de base de datos, APIs y pantallas desde cero.
> - **Estrictamente Prohibido:** Copiar código fuente propietario byte a byte, reutilizar logotipos, marcas registradas, textos protegidos o activos visuales propietarios. Todo activo visual debe ser reemplazado por equivalentes abiertos o de diseño propio.

---

## 2. El Pipeline de 11 Fases de Reconstrucción

| Fase | Nombre | Objetivo Operativo | Entregables Clave |
| :--- | :--- | :--- | :--- |
| **01** | **Recon** | Ingeniería inversa de pantallas, componentes y flujos de usuario desde URLs, capturas o cuentas de prueba. | `recon.md`, `features.csv` (matriz de funcionalidades). |
| **02** | **Architect** | Diseño del stack técnico moderno (e.g. Next.js / Angular + Supabase PostgreSQL + Tailwind CSS), esquema relacional y endpoints. | `architecture.md`, `schema.sql`. |
| **03** | **Design** | Extracción de tokens de diseño: escala tipográfica, roles de color, espaciado (grid de 8px), especificación de componentes. | `tokens.json`, `design-system.md`. |
| **04** | **Build** | Construcción de la interfaz de usuario pantalla por pantalla, asegurando estados vacío, cargando, error y éxito. | Componentes de UI limpios y reactivos. |
| **05** | **Backend** | Implementación de autenticación (JWT/OAuth), endpoints de negocio, pasarelas de pago y webhooks. | Rutas de servidor, migraciones y servicios. |
| **06** | **Test** | Suite de pruebas de extremo a extremo (E2E) con Playwright y pruebas unitarias de casos de borde. | `test-plan.md`, specs ejecutables. |
| **07** | **Diff** | Cálculo de la puntuación de paridad (0 a 100%) entre el original y la réplica, identificando brechas. | `parity-diff.md` con checklist de paridad. |
| **08** | **Entrepreneur** | Análisis de quejas y reseñas de usuarios reales del software original para solucionar sus dolores en la réplica. | `positioning.md`, matriz de diferenciación. |
| **09** | **Brand** | Nombramiento, identidad verbal, tono de voz y logotipo original para el nuevo producto. | `brand-guidelines.md`. |
| **10** | **Launch** | Redacción de la página de aterrizaje (landing page), pricing, FAQs y listados en tiendas de aplicaciones. | `copywriting.md`, landing page lista. |
| **11** | **Deploy** | Configuración de CI/CD, Dockerfile, variables de entorno seguras y puesta en producción. | `Dockerfile`, manifests de despliegue. |

---

## 3. Matriz de Paridad Funcional

Al finalizar la reconstrucción, se genera la tabla de paridad:

```text
Funcionalidad         | Original | Réplica | Paridad | Notas de Implementación
--------------------- | -------- | ------- | ------- | -------------------------------------
Autenticación Google  | Sí       | Sí      | 100%    | Implementado vía Supabase Auth
Búsqueda Full-Text    | Sí       | Sí      | 100%    | PostgreSQL pg_trgm en lugar de Algolia
Exportación a PDF     | Sí       | Sí      | 100%    | Generación SVG/PDF local con Node-Canvas
Límite de Rate Limit  | Sí       | Sí      | 100%    | Redis Sliding Window 60 req/min
```
Puntuación Global de Paridad: **100% Core Features Rebuilt**.
