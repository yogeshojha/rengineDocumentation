---
title: How reNgine is configured
description: reNgine is configured by environment variables that each service reads when it starts, and by instance settings in one database row. This page lists the settings classes, the environment files and the startup checks.
summary: reNgine is configured by environment variables that each service reads when it starts, and by instance settings stored in one database row.
sources:
  - shared/config.py
  - api/app/config.py
  - worker/app/config.py
  - api/app/core/security.py
  - api/app/utils/helpers.py
  - api/app/main.py
  - api/app/core/database.py
  - shared/utils/crypto.py
  - api/entrypoint.sh
  - docker-compose.yml
  - docker-compose.prod.yml
  - shared/logging.py
  - .env.example
  - shared/models/instance_settings.py
  - api/app/services/instance_settings.py
  - api/app/api/v1/instance_settings.py
  - shared/enums/instance.py
  - shared/definitions/mode_features.py
  - api/app/api/capability.py
  - frontend/src/lib/config/capabilities.ts
  - install.sh
  - dev-README.md
revised: 2026-11-09
---

Administrators change the instance settings, such as the instance name and mode, from **Settings** or the API. [Configuration variables](../reference/configuration.md) lists every variable with its default.

## Settings classes

Each Python service reads its environment variables through a pydantic settings class.

| Class | Module | Loaded by | Adds |
|---|---|---|---|
| `BaseAppSettings` | `shared/config.py` | Every Python service, through the classes below. Alembic in `migrate`, the api's Celery client and the encryption helpers read it directly. | Application, database, pool, Redis, Celery and egress variables. Egress means outbound calls. The egress variables are `EGRESS_PROXY_URL`, `EGRESS_TIMEOUT` and `EGRESS_USER_AGENT`. `EGRESS_USER_AGENT` is the `User-Agent` of every outbound call that is not scan traffic. |
| `Settings` | `api/app/config.py` | `api`, `channels`, the MCP stdio transport | `JWT_SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`, `GLOBAL_RATE_LIMIT_PER_MINUTE`, `API_RELOAD`, `API_WORKERS`, `ADMIN_EMAIL`, `ADMIN_USERNAME`, `ADMIN_PASSWORD` |
| `Settings` | `worker/app/config.py` | `worker-scans`, `worker-control`, `worker-default`, `worker-beat`, `ct-stream` | No variables |

`BaseAppSettings` reads the environment of the process. It also reads a `.env` file in the working directory when one exists. Variable names are case-sensitive, and reNgine ignores variables it does not know.

The settings classes also build these values from the variables:

| Property | Value |
|---|---|
| `database_url_async` | `postgresql+asyncpg://…`, used by the api, `channels` and Alembic |
| `database_url_sync` | `postgresql://…`, used by the workers |
| `redis_url` | `redis://…/<REDIS_DB>`. The Celery broker. |
| `celery_result_backend` | `redis://…/<REDIS_DB + 1>` |
| `redis_cache_url` | `redis://<REDIS_CACHE_HOST>:<REDIS_CACHE_PORT>/0` |
| `ui_base_url` | The first entry of `CORS_ORIGINS`. Full links in notifications, issue tracker bodies, MCP results and chat replies start with it. |
| `worker_children` | `CELERY_SCAN_CONCURRENCY + CELERY_CONTROL_CONCURRENCY + CELERY_DEFAULT_CONCURRENCY` |

`APP_VERSION` comes from the `VERSION` file. When reNgine cannot read the file, the value is `unknown`.

## Environment files per service

| Service | Development compose | Production compose |
|---|---|---|
| `api` | `.env` | `.env` and `api.env`. `API_RELOAD` is set to `false`. `TRUSTED_PROXIES` defaults to the Caddy address. |
| `channels`, workers, `worker-beat`, `ct-stream` | `.env`, with `ADMIN_PASSWORD` and `JWT_SECRET_KEY` set to empty | Same |
| `migrate` | Not present | `.env`, with `ADMIN_PASSWORD` and `JWT_SECRET_KEY` set to empty |
| `flower` | `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB`, `REDIS_PASSWORD` only | Same |
| `frontend` | `NODE_ENV=development` | `ORIGIN` from `PUBLIC_ORIGIN` |

The installer writes `api.env` with mode `600`. The file has `JWT_SECRET_KEY` and the first administrator. [Install reNgine](../pentesters/install.md#the-install-directory) lists the other files the installer writes. The development stack has no `api.env`. There, these variables come from `.env`, and only the api gets them.

The settings classes do not read every variable. Compose or a script reads these ones:

| Reader | Variables |
|---|---|
| Compose, when it fills in the compose file | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_SHARED_BUFFERS`, `POSTGRES_EFFECTIVE_CACHE_SIZE`, `POSTGRES_WORK_MEM`, `POSTGRES_MAINTENANCE_WORK_MEM`, `POSTGRES_AUTOVACUUM_WORK_MEM`, `POSTGRES_AUTOVACUUM_WORKERS`, `POSTGRES_AUTOVACUUM_COST_LIMIT`, `POSTGRES_STATISTICS_TARGET`, `POSTGRES_MAX_CONNECTIONS`, `POSTGRES_LOG_MIN_DURATION`, `POSTGRES_MAX_WAL_SIZE`, `POSTGRES_SHM_SIZE`, `REDIS_PASSWORD`, `REDIS_MAXMEMORY`, `REDIS_CACHE_MAXMEMORY`, the three `CELERY_*_CONCURRENCY` worker flags, `FLOWER_USER`, `FLOWER_PASSWORD`, `BIND_ADDR` and `APP_BIND_ADDR` in development, `RENGINE_IMAGE`, `RENGINE_TAG`, `RENGINE_SRC`, `WORKER_SCANS_REPLICAS`, `CADDY_ADDR`, `TRUSTED_PROXIES`, `DOCKER_SUBNET` and `PUBLIC_ORIGIN` in production |
| `api/entrypoint.sh` | `API_RELOAD`, `API_WORKERS`, `TRUSTED_PROXIES` |
| `scripts/backup.sh` | `RENGINE_BACKUP_PASSPHRASE` |
| `tests/conftest.py` | `POSTGRES_TEST_DB` |
| `mcp/stdio.py` | `RENGINE_MCP_TOKEN` |

## Installer sizing { #what-the-installer-sizes }

On a production install, the installer chooses the sizes in `.env` from the memory of the host. It rounds the memory to the nearest gigabyte and picks one of three tiers. The tiers are under 8 GB, 8 to 15 GB, and 16 GB and more. The tier sets the Postgres memory and autovacuum settings, the two Redis limits, the three Celery concurrency values and `API_WORKERS`. [How reNgine is sized for your host](../pentesters/install.md#sizing) has the values for each tier. The installer also writes `DB_POOL_SIZE=5` and `DB_MAX_OVERFLOW=10` for each api process. `.env.example` has 10 and 20 for these.

## DEBUG { #debug }

`DEBUG` is a variable for development. When it is on, reNgine turns off some checks that protect a real instance, and the api serves the API document. Both `.env.example` and the installer set `DEBUG=false`. In a [development checkout](development-environment.md) it is turned on by hand. The table compares the two values.

| Behaviour | `DEBUG=true` | `DEBUG=false` |
|---|---|---|
| `/docs`, `/redoc`, `/openapi.json` on the api | Served | Not served |
| `Secure` flag on the session cookies | Off | On |
| Password length and strength rules | Skipped | At least 10 characters and a zxcvbn score of 3 |
| `SECRET_KEY` length check | Skipped | At least 32 characters, and not the placeholder from the published example |
| `JWT_SECRET_KEY` | Made from `SECRET_KEY` when empty | Required, at least 32 characters |
| First administrator password | Any value | At least 10 characters, not `rengine@123` |

`DEBUG` does not log SQL statements. To log them, use `SQL_ECHO`.

## Startup checks { #when-a-service-refuses-to-start }

Each service checks its secrets and settings when it starts. If a check fails, the service stops with one of these messages. [Troubleshooting](../pentesters/troubleshooting.md#startup-refusals) shows how to fix them on an installed instance.

| Message | When it happens | Which service stops |
|---|---|---|
| `SECRET_KEY is not set. Generate one with: openssl rand -hex 32` | `SECRET_KEY` is empty | The api settings, in `api` and `channels`. The workers show the same message the first time they encrypt or decrypt something. |
| `SECRET_KEY must be a generated value of at least 32 characters. Generate one with: openssl rand -hex 32` | `DEBUG` is off and `SECRET_KEY` is shorter than 32 characters or equals `change-me-in-production-use-openssl-rand-hex-32` | Every Python service |
| `JWT_SECRET_KEY is not set. Generate one with: openssl rand -hex 32, and give it to the api service alone.` | `DEBUG` is off and `JWT_SECRET_KEY` is empty | api startup |
| `JWT_SECRET_KEY must differ from SECRET_KEY.` | `JWT_SECRET_KEY` equals `SECRET_KEY` | api startup |
| `JWT_SECRET_KEY must be at least 32 characters. Generate one with: openssl rand -hex 32` | `DEBUG` is off and `JWT_SECRET_KEY` is shorter than 32 characters | The api settings |
| `ADMIN_PASSWORD must be set to at least 10 characters, not the default, before the first start.` | `DEBUG` is off, the `users` table is empty, and `ADMIN_PASSWORD` is `rengine@123` or shorter than 10 characters | api startup |
| `REDIS_PASSWORD must not contain whitespace, quotes or backslashes. Generate one with: openssl rand -hex 32` | `REDIS_PASSWORD` contains whitespace, a quote or a backslash | Every Python service |
| `CORS_ORIGINS must be an explicit allowlist (no '*') when credentials are enabled` | `CORS_ORIGINS` contains `*` | api import |

The api does these steps in order when it starts:

1. The signing key check.
2. The AI call ledger.
3. The first administrator seed.
4. The connection pool check.
5. The stage coverage map (`covering_stages`).
6. The Redis SSE bridge.

If any step fails, the api logs `Failed to initialize the application: <error>` and stops.

The pool check adds up the connections that all pools can open. It compares that number with `max_connections` minus the connections reserved for the superuser. Then it logs one of these lines:

| Level | Line |
|---|---|
| Warning | `database pools can outgrow the server`, with `demand`, `usable` and `hint=raise POSTGRES_MAX_CONNECTIONS or lower the pool sizes` |
| Info | `database pool headroom`, with `demand` and `usable` |

## Logs and metrics

reNgine has no metrics endpoint and serves no Prometheus, StatsD or OpenTelemetry data. A monitor can read the two health routes in [Check health from a monitor](../pentesters/troubleshooting.md#health-endpoints).

The api, the workers, channels and ct-stream write plain text logs to stdout at the level in `LOG_LEVEL`. Each record is one line in the form `<time> | <level> | <logger> | <message>`. The structured fields come after the message, and the level has ANSI colour codes around it. The production compose file uses the `json-file` driver and keeps five 20 MB files per container. A log collector can read those files or follow [`rengine logs`](../reference/cli.md#logs).

## Instance settings in the database

reNgine stores the settings for the whole instance in one row of the `instance_settings` table. The row has `singleton_key` set to `instance`, and a unique constraint on that column makes sure there is only one row. Administrators change the settings from [Settings](../pentesters/settings.md) or the API. The api creates the row the first time it reads it. Anyone who is signed in can call `GET /api/v1/instance-settings`. Only an administrator can call `PATCH /api/v1/instance-settings`.

| Field | Default | Accepted values |
|---|---|---|
| `instance_name` | `reNgine` | Not empty. Cut at 120 characters. |
| `timezone` | `UTC` | An IANA time zone name |
| `mode` | `bug_bounty` | `bug_bounty`, `corporate` |
| `scan_history_retention_days` | 90 | 30, 60, 90, 180, 365, 0 |
| `screenshot_retention_days` | 30 | 7, 14, 30, 60, 90, 0 |
| `cert_recheck_enabled` | `false` | Boolean |
| `infostealer_lookups` | `true` | Boolean. Infostealer lookups on domain targets. |
| `source_ip_lookups` | `true` | Boolean. Records the address that the traffic of each run comes from. |
| `investigate_replay_kev` | `false` | Boolean. Replays findings that are known to be exploited when a run finishes. |
| `concurrent_scans` | 0, automatic | 0 to 50 |

The response has two more fields. `capabilities` lists the features of the current mode. `concurrent_scans_auto` is the limit that reNgine uses when `concurrent_scans` is automatic.

The API answers a value that a field does not accept with one of these errors:

| Status | Detail |
|---|---|
| 400 | `Instance name is required.` |
| 400 | `Timezone <value> not recognised. Use an IANA name such as Europe/Berlin.` |
| 400 | `Invalid mode '<value>'. Must be one of bug_bounty, corporate.` |
| 400 | `Scan history retention must be 30, 60, 90, 180, 365 days, or 0 to keep forever.` |
| 400 | `Screenshot retention must be 7, 14, 30, 60, 90 days, or 0 to keep forever.` |
| 422 | `concurrent_scans` outside 0 to 50 |

The same row also has these fields:

- The MCP server switch and settings (`mcp_enabled`, `mcp_settings`).
- The AI switch, connection and feature flags (`ai_enabled`, `ai_connection_id`, `ai_features`).
- `threat_intel_auto_sync`, `report_defaults` and `new_checks_swept_at`.
- The onboarding state, the bounty sync intervals and the OAST settings.

Each feature changes its own fields through its own API. API keys, proxies, notification channels and chat channel settings have their own tables.

## Instance modes

The instance mode turns the bug bounty features on or off. reNgine stores the mode in one column, `instance_settings.mode`. The value is `bug_bounty` or `corporate`. The table shows the label of each mode and the capabilities it turns on.

| Mode | Label | Capabilities |
|---|---|---|
| `bug_bounty` | Bug bounty | `bounty_platforms`, `bounty_programs`, `program_watches` |
| `corporate` | Corporate | None |

`shared/enums/instance.py` and `shared/definitions/mode_features.py` define the modes. `frontend/src/lib/config/capabilities.ts` has a copy for the frontend. reNgine treats an unknown mode value as `bug_bounty`.

In corporate mode, reNgine refuses the bug bounty features.

| Where | Error |
|---|---|
| Bounty program routes | 403 `Bug bounty programs require bug bounty mode.` |
| Program watch routes | 403 `Program watches require bug bounty mode.` |
| API key for HackerOne or Intigriti | 403 `<provider> requires bug bounty mode.` In corporate mode, the provider list does not include them. |

The setup wizard sets the mode. It can be changed later in **Settings**, **General**, **Mode**. See [Bug bounty and corporate modes](../pentesters/instance-modes.md).

## Where to go next

- [Settings](../pentesters/settings.md): how an administrator changes the instance settings.
- [Troubleshooting](../pentesters/troubleshooting.md#startup-refusals): what to do when a service stops on one of the messages above.
- [Set up a development environment](development-environment.md): create the `.env` file for a checkout.
