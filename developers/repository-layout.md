# Where the code lives

> The reNgine repository has the api, the worker, the frontend, shared Python packages, deployment files and tests. This page lists each directory, the image it is built into, the root files and the four Python projects.

Applies to reNgine 3.0.0. Sources: `.gitignore`, `.dockerignore`, `api/Dockerfile`, `worker/Dockerfile`, `docker-compose.yml`, `Makefile`, `pyproject.toml`, `tools/pyproject.toml`, `shared/pyproject.toml`, `shared/config.py`, `api/app/services/about.py`, `alembic/versions/`, `dev-README.md`. Revised 2026-12-06.

Three images are built from the repository. [How reNgine works](https://rengine.wiki/developers/architecture.md#images) describes what each image runs.

## Top-level directories

The api and worker images both set `WORKDIR /app` and `PYTHONPATH=/app`.

| Directory | Content | Image |
|---|---|---|
| `api/` | The FastAPI service. `app/` is the Python package `app` of the api image: `main.py`, `config.py`, `api/router.py` and the routers in `api/v1/`, `core/` for security, rate limits and database sessions, `services/` with one service class per area, `utils/`, and `reset_password.py`, the module that `rengine reset-password` runs. Also `Dockerfile`, `entrypoint.sh`, `pyproject.toml` and `uv.lock`. | api |
| `worker/` | The Celery worker. `app/` is the Python package `app` of the worker image: `celery.py` with the queues, routes and beat schedule, `orchestrator/` with the canvas, stage runner and finalize, `tasks/`, `ct_stream/`. Also `Dockerfile`, `chrome.sh`, `pyproject.toml` and `uv.lock`. | worker |
| `shared/` | Code that both images import: `config.py`, `models/`, `schemas/`, `definitions/`, `enums/`, `services/`, `utils/`, `plugins.py`, `sse.py`, `redis.py`, `http.py`, `logging.py`. Its `pyproject.toml` installs dependencies only. | api, worker |
| `frontend/` | The SvelteKit 2 application, on Svelte 5. `src/routes/` has the pages and `src/lib/` has the API client, components, configuration mirrors, stores, types and utilities. Also `Dockerfile`, `Dockerfile.dev`, `vite.config.ts`, `vitest.config.ts`, `svelte.config.js`, `eslint.config.js`, `package.json`. | frontend |
| `stages/` | Scan stages. One directory per stage with `stage.py` and `config.py`, plus `base.py`, `registry.py`, `config.py`, `presets.py` and `sink.py`. The registry discovers each directory. | api, worker |
| `reports/` | PDF report generation: `base.py`, `registry.py`, `pipeline.py`, `presets.py`, `config.py`, `fonts.py`, `theme.py`, `theme_store.py`, one directory per section under `sections/` with `section.py` and `section.html`, `render/`, `charts/`, `narrate/`, `analysis/`, `data/`, `assets/`, `templates/`, `themes/`. | api, worker |
| `interest/` | Exposure providers: `base.py`, `context.py`, `registry.py`, `presets.py`, and `providers/rules`, `providers/correlation`, `providers/ai`. | api, worker |
| `toolbox/` | Lookups run on demand from the interface: `tools/` with one module per tool, `base.py`, `registry.py`, `runner.py`, `store.py`, `guard.py`, `pivot.py`, `estate.py`, `org_lookup.py`. | api, worker |
| `mcp/` | The MCP server: `server.py`, `protocol.py`, `transport.py`, `stdio.py`, `registry.py`, `capabilities.py`, `tools/` with one module per tool, `models.py`, and the supporting modules `auth.py`, `clients.py`, `context.py`, `dimensions.py`, `errors.py`, `limits.py`, `links.py`, `phrasing.py`, `result.py`, `service.py`, `settings.py`, `telemetry.py`. Also `README.md` and `ADDING_A_TOOL.md`. | api |
| `channels/` | Remote control of reNgine from chat channels, run as `python -m channels`: `__main__.py`, `service.py`, `dispatch.py`, `commands.py`, `pairing.py`, `stepup.py`, `render.py`, `identity.py`, `status.py`, `settings.py`, `base.py`, `models.py`, and the driver in `telegram/`. | api |
| `connectors/` | Proxy connectors: `base.py`, `registry.py`, `auth.py`, `ingest.py`, `handoff.py`, `notice.py`, `burp/`, `README.md`. | api |
| `tools/` | One sub-package per external tool, with `client.py` and optionally `parser.py`. `runner/` runs a command-line tool and maps its records. `data/` has the bundled wordlists `content.txt`, `subdomains.txt` and `vhosts.txt`. Its `pyproject.toml` installs dependencies only. | api, worker |
| `clients/` | `clients/burp/`: Java source of the Burp Suite extension, `build.sh`, `test.sh`, `README.md`. Excluded from Docker builds. | none |
| `deploy/` | `rengine`, the operator command installed with a release, and `seccomp-chromium.json`, the seccomp profile of the workers that start Chromium. | none |
| `scripts/` | `backup.sh` for backup and restore, `connector_e2e.py` and `connector_journey.py` for connector checks over the HTTP API, `fetch_*.py` scripts that regenerate bundled data files, `probe_routes.py`, `stress_api.py` and `stress_filters.py` that send test requests to a running api, `seed_stress.py` that fills the development database with a large set of made-up data, and `e2e-filter-toolbar.mjs` that operates the filter toolbars of a running instance over the DevTools protocol. | none |
| `tests/` | The pytest suite: `api/`, `channels/`, `deploy/`, `grammar/`, `hygiene/`, `investigate/`, `pipeline/`, `posture/`, `toolbox/`, `conftest.py`. Mounted into the api container in development. See [Tests and CI](https://rengine.wiki/developers/tests-and-ci.md). | none |
| `alembic/` | Migrations: `env.py`, `script.py.mako` and `versions/`. The chain starts at one baseline, `initial_schema`, revision `3f8b2d6c1a94`. 21 later revisions follow it, and the newest, `user_features` (`d4e5f6a7b8c9`), is dated 2026-11-23. | api |
| `binaries/` | Built client files that the api serves: `rengine-connector-0.1.0.jar`. `clients/burp/build.sh` writes it. | api |
| `research/` | Design research notes in a working checkout. Ignored by git and excluded from Docker builds. | none |
| `scan_media/` | Screenshots, one directory per scan id. Ignored by git. Bind-mounted at `/app/scan_media` in the api and the workers. | mounted |
| `.github/` | `workflows/`, `ISSUE_TEMPLATE/`, `dependabot.yml`, `SECURITY.md`, [`CONTRIBUTING.md`](https://github.com/yogeshojha/rengine/blob/master/.github/CONTRIBUTING.md), `CODE_OF_CONDUCT.md`, `FUNDING.yml`. | none |

In development, reNgine mounts the source directories into the containers and does not copy them. See [Set up a development environment](https://rengine.wiki/developers/development-environment.md).

## Python projects

The Python code is split into four uv projects.

| Project | File | Installs |
|---|---|---|
| `rengine-api` | `api/pyproject.toml`, `api/uv.lock` | The api's dependencies, `shared` and `tools` |
| `rengine-worker` | `worker/pyproject.toml`, `worker/uv.lock` | The worker's dependencies, `shared` and `tools` |
| `rengine-shared` | `shared/pyproject.toml` | Dependencies only, `packages = []` |
| `rengine-tools` | `tools/pyproject.toml` | Dependencies only, `packages = []` |

Both images run `uv sync --locked`. The production stage of the api image runs it once more with `--no-dev`. [Set up a development environment](https://rengine.wiki/developers/development-environment.md#what-reloads-and-what-needs-a-restart) describes how to update the lock file after a dependency change. The root `pyproject.toml` contains only the ruff and pytest configuration.

## Root files

| File | Content |
|---|---|
| `Makefile` | Development commands. See [Make commands](https://rengine.wiki/developers/make-targets.md). |
| `docker-compose.yml` | The development stack: images built from the `development` stages, source mounted, ports on `127.0.0.1` |
| `docker-compose.prod.yml` | The production stack: published images, Caddy, the `migrate` and `volume-init` one-shot services. The published ports are in `ports.yml`, which the installer writes. |
| `install.sh` | The installer. See [Install reNgine](https://rengine.wiki/pentesters/install.md) and [Installer flags](https://rengine.wiki/reference/installer.md). |
| `VERSION` | The release number, `3.0.0`. `shared/config.py` reads it as `APP_VERSION`, and `api/app/services/about.py` returns that value to the **About reNgine** dialog. A release build of the api and worker images writes the tag into `/app/VERSION`. |
| `.env.example` | The environment template. See [Configuration variables](https://rengine.wiki/reference/configuration.md). |
| `pyproject.toml` | ruff and pytest configuration |
| `.pre-commit-config.yaml` | pre-commit hooks: ruff, prettier and the standard file checks |
| `alembic.ini` | Alembic configuration. Revision files are named `<year>_<month>_<day>_<revision>_<slug>.py`. |
| `dev-README.md` | Notes on the first run, migrations, releasing and checks |
| `README.md`, `CHANGELOG.md`, `LICENSE` | Project documents. The licence is GNU GPL v3. |
| `.dockerignore` | Excludes `.git`, `.github`, `research`, `scan_media`, `clients/`, `backups`, `.env`, `api.env`, `NOTES.md`, `CLAUDE.md`, `frontend/static/tech-icons`, `frontend/.svelte-kit`, `frontend/build` and build caches from Docker builds |
| `.gitattributes` | LF line endings for Dockerfiles, shell scripts and `deploy/rengine` |
| `CLAUDE.md`, `NOTES.md` | Working notes that the maintainers keep for coding agents. `.gitignore` lists them with the other agent tooling files, such as `AGENTS.md`, `.claude/`, `.agents/` and `skills-lock.json`. A clone does not contain them. |

## Where to go next

- [Set up a development environment](https://rengine.wiki/developers/development-environment.md): the stack with these directories mounted.
- [How data is stored](https://rengine.wiki/developers/data-model.md): the models under `shared/models/` and the migrations under `alembic/`.
- [Write a stage](https://rengine.wiki/developers/write-a-stage.md): add a directory under `stages/`.
