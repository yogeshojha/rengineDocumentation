# Set up a development environment

> A development environment runs reNgine from a source checkout with Docker Compose. The api and the interface reload when a file changes. This page lists the first run, the addresses and which services need a restart.

Applies to reNgine 3.0.0. Sources: `dev-README.md`, `docker-compose.yml`, `.env.example`, `Makefile`, `api/entrypoint.sh`, `api/app/utils/helpers.py`, `frontend/Dockerfile.dev`, `frontend/vite.config.ts`, `frontend/package.json`, `README.md`, `api/app/api/v1/auth.py`. Revised 2026-12-06.

The file `docker-compose.yml` in the checkout starts the environment. It builds the images from their development stages, mounts the source code into the containers and publishes every port on 127.0.0.1 only. [Where the code lives](https://rengine.wiki/developers/repository-layout.md) lists the directories that the containers mount.

## Requirements

| Item | Use |
|---|---|
| Docker Engine with the Compose v2 plugin | Runs the stack |
| `openssl` | Generates the secrets on the first run |
| `uv` | `make lint` runs the pinned ruff through `uvx` |
| Node.js 22 and npm | `make lint` and `make test` run the frontend checks on the host, in `frontend/` |

CI and the frontend images use Node.js 22. Run `npm ci` in `frontend/` once before you run the host checks.

## First run

1. **Create the environment file.** Every service reads `.env`, and compose does not start without it. In `.env.example` every secret is blank and has the comment `Generate one: openssl rand -hex 32`. The first line of the file has the command that fills them in.

    ```bash
    cp .env.example .env
    for k in SECRET_KEY JWT_SECRET_KEY POSTGRES_PASSWORD ADMIN_PASSWORD FLOWER_PASSWORD; do sed -i "s/^$k=.*/$k=$(openssl rand -hex 32)/" .env; done
    ```

2. **Start the stack.**

    ```bash
    make up
    ```

3. **Apply the migrations, then restart the api.**

    ```bash
    make migrate
    docker compose restart api
    ```

4. **Sign in.** Open `http://127.0.0.1:5173` and sign in with `ADMIN_USERNAME` and `ADMIN_PASSWORD` from `.env`. The setup wizard opens after your first sign-in. See [Sign in and set up](https://rengine.wiki/pentesters/first-sign-in.md).

`.env.example` has `DEBUG=false`, so reNgine runs the same startup checks on a checkout as on a normal install. `JWT_SECRET_KEY` must be set and must be different from `SECRET_KEY`. The first administrator password needs at least 10 characters. The command in step 1 meets both rules. `DEBUG=true` in `.env` serves the API document at `/docs` and accepts a short password. See [DEBUG](https://rengine.wiki/developers/configuration.md#debug).

## The first administrator

When the `users` table is empty, the api creates one administrator when it starts. It uses these variables. The second column shows the value in `.env.example`.

| Variable | `.env.example` |
|---|---|
| `ADMIN_USERNAME` | `rengine` |
| `ADMIN_PASSWORD` | Blank. The command in the first step fills it with 64 hexadecimal characters. |
| `ADMIN_EMAIL` | `admin@rengine.local` |

If you change these variables later, an account that already exists does not change. To change its username or password, use **Settings**. [Users and two-factor authentication](https://rengine.wiki/pentesters/users.md#change-the-username-or-password) shows how.

## Addresses

**Bound by** is the variable that sets the address the service listens on.

| Service | Address | Bound by |
|---|---|---|
| Interface | `http://127.0.0.1:5173` | `APP_BIND_ADDR` |
| API | `http://127.0.0.1:8000` | `APP_BIND_ADDR` |
| API documentation | `http://127.0.0.1:8000/docs`, `/redoc`, `/openapi.json` | Served only with `DEBUG=true` in `.env` |
| PostgreSQL | `127.0.0.1:5432` | `BIND_ADDR` |
| Redis | `127.0.0.1:6379` | `BIND_ADDR` |
| Flower | `http://127.0.0.1:5555` | `BIND_ADDR`, `debug` profile |

The `cache` service is not published. To reach the interface and the API from another machine, set `APP_BIND_ADDR=0.0.0.0`. With `DEBUG=false`, the session cookies have the `Secure` flag. Over plain HTTP, a browser keeps them only on `localhost` or `127.0.0.1`. To sign in from another machine, also set `DEBUG=true` in `.env`. To check that the api is up, call the health route. It needs no authentication. [Get started with the API](https://rengine.wiki/developers/api.md#check-that-the-api-is-up) lists the other health routes.

```bash
curl http://127.0.0.1:8000/api/v1/health/health
# {"status":"healthy"}
```

The interface calls the API at `/api/v1` on its own address. The Vite dev server forwards `/api` to `http://api:8000`. For `text/event-stream` responses, it sends the headers right away.

## Reloads and restarts

| Service | Mounted source | After a change |
|---|---|---|
| `api` | `api/app`, `shared`, `tools`, `stages`, `reports`, `interest`, `mcp`, `channels`, `connectors`, `toolbox`. Also `binaries` (read-only), `alembic`, `alembic.ini`, `tests`, the root `pyproject.toml`, `scan_media`, and `frontend/src/lib/config` at `/app/frontend-config` (read-only) for the mirror tests. | Reloads when a file changes in the first ten directories. One uvicorn process runs with `--reload` and file polling. |
| `frontend` | `frontend/src`, `frontend/vite.config.ts` | Reloads through the Vite dev server |
| `worker-scans`, `worker-control`, `worker-default` | `worker/app`, `shared`, `tools`, `stages`, `reports`, `interest`, `toolbox` | No reload. Run `docker compose restart worker-scans worker-control worker-default`. |
| `worker-beat`, `ct-stream` | Same as the workers | No reload. Restart the service. |
| `channels` | Same as the api | No reload. Restart the service. |

Some changes need more than a reload or a restart.

| Change | Action |
|---|---|
| A Python dependency in the `pyproject.toml` of `api`, `worker`, `shared` or `tools` | Run `uv lock` inside the image with no compose mounts, copy the result to `api/uv.lock` and `worker/uv.lock`, then `make build`. Both images run `uv sync --locked`. |
| A frontend dependency or a file in `frontend/static` | `docker compose build frontend`, then `docker compose up -d frontend`. `node_modules` and `static` are part of the image. |
| `frontend/eslint.config.js` | `docker compose cp frontend/eslint.config.js frontend:/app/eslint.config.js`. The ESLint configuration is part of the image. |
| A new volume in `docker-compose.yml` | `docker compose up -d`. A restart keeps the old mounts. |
| A migration | `make migrate`, then restart the api |

## The frontend service

The frontend service runs the interface. `frontend/Dockerfile.dev` starts from the `node:22-slim` image. It runs `npm ci` and downloads the technology logos with `scripts/fetch-tech-icons.mjs`. Then it starts `npm run dev`, which is `vite dev --host` on port 5173.

These commands run in `frontend/` on the host.

| Command, in `frontend/` | Runs |
|---|---|
| `npm run check` | `svelte-kit sync` and `svelte-check` |
| `npm run lint` | `prettier --check .` and `eslint .` |
| `npm run format` | `prettier --write .` |
| `npm run test` | `vitest run` |
| `npm run test:watch` | `vitest` in watch mode |

## Work in the containers

| Task | Command |
|---|---|
| Python with the api's dependencies | `docker compose exec -T api /app/.venv/bin/python` |
| Import check of the api | `docker compose exec -T api /app/.venv/bin/python -c "import app.main"` |
| Open a shell in the api or a worker | `make shell-api`, `make shell-worker` |
| PostgreSQL shell | `make db-shell` |
| Logs | `make logs`, `make logs-api`, `make logs-worker` |
| Flower | `docker compose --profile debug up -d flower`. Sign in with `FLOWER_USER` and `FLOWER_PASSWORD`. |

The `python` on the container's `PATH` has none of the dependencies. Use the Python in the virtual environment at `/app/.venv`.

## Migrations

Migrations are written by hand under `alembic/versions/`. The chain starts at the baseline `initial_schema`. [How data is stored](https://rengine.wiki/developers/data-model.md#conventions) lists the rules a table follows. Apply migrations before you restart the api.

```bash
make migrate-create m="add a column"   # an empty revision to hand-write
make migrate-draft  m="add a column"   # an autogenerated draft to edit down
make migrate                           # apply every pending revision
```

## Where to go next

- [Make commands](https://rengine.wiki/developers/make-targets.md): every `make` target used on this page.
- [Tests and CI](https://rengine.wiki/developers/tests-and-ci.md): the checks that a pull request has to pass.
- [Write a stage](https://rengine.wiki/developers/write-a-stage.md): add a step to the scan pipeline.
