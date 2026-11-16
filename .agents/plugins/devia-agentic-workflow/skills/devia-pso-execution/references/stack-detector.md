# Motor de Descubrimiento Agnóstico de Stack (Stack Detector)

El **Stack Detector** es el componente que dota a `devia-pso-execution` de interoperabilidad universal sobre cualquier repositorio de software, sin atarse a ningún lenguaje, gestor de paquetes o framework específico.

---

## 1. Algoritmo de Detección en Cascada

Al inicializarse la ejecución, el agente inspecciona el directorio raíz del repositorio siguiendo este orden de precedencia:

```
[ Directorio Raíz del Repo ]
            │
            ├─► 1. ¿Existe '.devia-workflow.json'? ──► SÍ ──► Usar comandos declarados (Precedencia 1)
            │
            └─► NO (Detección Dinámica de Runtime)
                  │
                  ├─► pnpm-lock.yaml? ─────────► Node.js (pnpm)
                  ├─► package-lock.json? ──────► Node.js (npm)
                  ├─► yarn.lock? ──────────────► Node.js (yarn)
                  ├─► bun.lockb / bun.lock? ───► Node.js (bun)
                  ├─► Cargo.toml? ─────────────► Rust (cargo)
                  ├─► go.mod? ─────────────────► Go (go toolchain)
                  ├─► pyproject.toml / uv? ────► Python (uv / pytest)
                  ├─► poetry.lock? ────────────► Python (poetry)
                  ├─► requirements.txt? ───────► Python (venv / pytest)
                  ├─► Makefile? ───────────────► Make-based targets
                  └─► CMakeLists.txt? ─────────► C/C++ CMake
```

---

## 2. Tabla Canónica de Comandos por Ecosistema

| Indicador en Raíz | Runtime / Stack | Build Command | Test Command | Test Focalizado (`{file}`) | Lint Command | Typecheck Command |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `pnpm-lock.yaml` | Node.js (pnpm) | `pnpm run build` | `pnpm test` | `pnpm test -- {file}` | `pnpm run lint` | `pnpm run typecheck` |
| `package-lock.json` | Node.js (npm) | `npm run build` | `npm test` | `npm test -- {file}` | `npm run lint` | `npx tsc --noEmit` |
| `yarn.lock` | Node.js (yarn) | `yarn build` | `yarn test` | `yarn test {file}` | `yarn lint` | `yarn tsc --noEmit` |
| `bun.lockb` | Bun | `bun run build` | `bun test` | `bun test {file}` | `bun run lint` | `bun x tsc --noEmit` |
| `Cargo.toml` | Rust | `cargo build` | `cargo test` | `cargo test --test {file}` | `cargo clippy` | `cargo check` |
| `go.mod` | Go | `go build ./...` | `go test ./...` | `go test -v ./{file}` | `golangci-lint run` | `go vet ./...` |
| `uv.lock` | Python (uv) | `uv build` | `uv run pytest` | `uv run pytest {file}` | `uv run ruff check` | `uv run mypy .` |
| `poetry.lock` | Python (poetry) | `poetry build` | `poetry run pytest` | `poetry run pytest {file}` | `poetry run ruff check` | `poetry run mypy .` |
| `Makefile` | Make | `make build` | `make test` | `make test-file FILE={file}`| `make lint` | `make check` |

---

## 3. Manejo de Proyectos Monorepo
Si el repositorio es un monorepo (ej. `pnpm-workspace.yaml`, Cargo Workspace, Go Workspaces):
- El agente detecta el workspace respectivo.
- Aplica el comando con el flag de paquete específico (ej. `pnpm --filter <pkg> test` o `cargo test -p <pkg>`).
