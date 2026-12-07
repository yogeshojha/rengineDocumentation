---
title: Configuration variables
description: "This page lists the settings that reNgine reads from its environment files. It has the 59 variables of `.env.example` and the ones an installed instance adds. For each variable it shows what it does and the value the installer writes."
sources:
  - .env.example
  - shared/config.py
  - api/app/config.py
  - install.sh
  - docker-compose.prod.yml
revised: 2026-12-07
generated: scripts/gen_ops.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_ops.py` and it reads `data/repo.json` and `data/env-notes.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

An installed instance reads its settings from `.env` and `api.env` in the install directory. The installer writes both files. `.env.example` in the repository is the template for the development stack. The services read a changed value after `rengine restart`.

!!! danger "SECRET_KEY"
    `SECRET_KEY` encrypts the credentials, tokens and two-factor secrets that reNgine stores. Backup archives contain it. After it is replaced, reNgine can no longer read the stored secrets or the two-factor secrets.

Each section below matches a section of `.env.example`. **Example value** is the value in `.env.example`. **Installer** is the value the installer writes. **Effect** is what the variable changes.

## Application

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `DEBUG` | `false` | false | Turns on debug mode. reNgine then relaxes the startup checks, serves `/docs`, `/redoc` and `/openapi.json`, and skips the password strength rules. Session cookies are `Secure` only when it is off. |
| `LOG_LEVEL` | `INFO` | INFO | Sets the log level of the api, the workers, channels and ct-stream. |
| `SQL_ECHO` | `false` | false | Logs every SQL statement and its parameters. |

## Database

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `POSTGRES_HOST` | `db` | db | Database host. |
| `POSTGRES_PORT` | `5432` | 5432 | Database port. |
| `POSTGRES_USER` | `rengine` | rengine | Database role. |
| `POSTGRES_PASSWORD` | Empty | Generated, 32 hexadecimal characters | Database password. |
| `POSTGRES_DB` | `rengine` | rengine | Database name. `rengine restore` asks for it to confirm a restore. |
| `POSTGRES_SHARED_BUFFERS` | `2GB` | Based on the memory of the server | Sets `shared_buffers` in the db service. |
| `POSTGRES_EFFECTIVE_CACHE_SIZE` | `6GB` | Based on the memory of the server | Sets `effective_cache_size` in the db service. |
| `POSTGRES_WORK_MEM` | `32MB` | Based on the memory of the server | Sets `work_mem` in the db service. |
| `POSTGRES_MAINTENANCE_WORK_MEM` | `512MB` | Based on the memory of the server | Sets `maintenance_work_mem` in the db service. |
| `POSTGRES_AUTOVACUUM_WORK_MEM` | `128MB` | Based on the memory of the server | Sets `autovacuum_work_mem` in the db service. |
| `POSTGRES_AUTOVACUUM_WORKERS` | `4` | Based on the memory of the server | Sets `autovacuum_max_workers` in the db service. |
| `POSTGRES_AUTOVACUUM_COST_LIMIT` | `2000` | Based on the memory of the server | Sets `autovacuum_vacuum_cost_limit` in the db service. |
| `POSTGRES_STATISTICS_TARGET` | `100` | 100 | Sets `default_statistics_target` in the db service. |
| `POSTGRES_MAX_CONNECTIONS` | `250` | 250 | Sets `max_connections` in the db service. The api logs a warning at startup when the pools can open more connections than this value allows. |
| `POSTGRES_LOG_MIN_DURATION` | `2000` | 2000 | Sets `log_min_duration_statement`, in milliseconds. |
| `POSTGRES_MAX_WAL_SIZE` | `2GB` | Based on the memory of the server | How much disk space the write-ahead log can use between checkpoints. |
| `POSTGRES_SHM_SIZE` | `1gb` | Based on the memory of the server | Size of `/dev/shm` in the db container. |

## Connection pools

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `DB_POOL_SIZE` | `10` | 5 | Number of connections in the pool of each api process. |
| `DB_MAX_OVERFLOW` | `20` | 10 | Number of extra connections each api process can open above the pool size. |
| `DB_POOL_TIMEOUT` | `10` | 10 | How many seconds to wait for a connection from the pool. |
| `DB_POOL_RECYCLE` | `1800` | 1800 | After this many seconds, reNgine replaces a pooled connection. This applies to the api and the workers. |
| `DB_IDLE_TX_TIMEOUT` | `120` | 120 | How many seconds a connection can stay idle inside a transaction before Postgres ends it. `0` turns this off. |
| `WORKER_DB_POOL_SIZE` | `2` | 2 | Number of connections in the pool of each worker child process. |
| `WORKER_DB_MAX_OVERFLOW` | `3` | 3 | Number of extra connections each worker child process can open above the pool size. |
| `WORKER_DB_POOL_TIMEOUT` | `30` | 30 | How many seconds a worker waits for a connection from the pool. |

## Redis

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `REDIS_HOST` | `redis` | redis | Host of the Redis instance that reNgine uses for the task broker and live state. |
| `REDIS_PORT` | `6379` | 6379 | Port of the broker Redis. |
| `REDIS_DB` | `0` | 0 | Database number of the broker. The task result backend uses the next database number. |
| `REDIS_PASSWORD` | Empty | Generated, 32 hexadecimal characters | Password of both Redis instances. It must not contain whitespace, quotes or backslashes. |
| `REDIS_MAXMEMORY` | `1gb` | Based on the memory of the server | Sets `maxmemory` of the broker Redis. This Redis does not evict keys. |
| `REDIS_CACHE_HOST` | `cache` | cache | Host of the Redis instance that reNgine uses for cached aggregates. This Redis evicts the least recently used keys. |
| `REDIS_CACHE_PORT` | `6379` | 6379 | Port of the cache Redis. |
| `REDIS_CACHE_MAXMEMORY` | `256mb` | Based on the memory of the server | Sets `maxmemory` of the cache Redis. |

## Celery

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `CELERY_SCAN_CONCURRENCY` | `16` | Based on the memory of the server | Number of stage slots in each worker-scans container. Each slot runs one tool. |
| `CELERY_CONTROL_CONCURRENCY` | `8` | Based on the memory of the server | Number of slots of worker-control. It handles launch, step hand-over, resume and finalize. |
| `CELERY_DEFAULT_CONCURRENCY` | `4` | Based on the memory of the server | Number of slots of worker-default. It runs background jobs and toolbox runs. |
| `TASK_SOFT_TIME_LIMIT` | `21600` | 21600 | After this many seconds, reNgine asks a task to stop. 21600 seconds is 6 hours. |
| `TASK_HARD_TIME_LIMIT` | `28800` | 28800 | After this many seconds, reNgine ends a task. 28800 seconds is 8 hours. The broker visibility timeout and the result expiry are this value plus one hour. |

## API

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `SECRET_KEY` | Empty | Generated, 64 hexadecimal characters, in `.env` | The key of the instance. It encrypts stored credentials, tokens and two-factor secrets. It is required. Outside `DEBUG` it must be at least 32 characters. |
| `JWT_SECRET_KEY` | Empty | Generated, 64 hexadecimal characters, in `api.env` | Signs sessions. Only the api service reads it. It must differ from `SECRET_KEY`. Outside `DEBUG` it is required and must have at least 32 characters. With `DEBUG=true` and no value, reNgine derives a key from `SECRET_KEY`. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Not written, the default applies | How long an access token and its cookie last, in minutes. |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Not written, the default applies | How long a refresh token and its cookie last, in days. |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | `["<origin>"]` | JSON list of allowed origins. reNgine refuses `*`. reNgine also uses the first entry as the base URL of links to the interface. |
| `API_RELOAD` | `true` | false | `true` runs one api process with reload. `false` runs `API_WORKERS` processes. |
| `API_WORKERS` | `4` | Based on the memory of the server | Number of api processes when `API_RELOAD` is `false`. |
| `GLOBAL_RATE_LIMIT_PER_MINUTE` | `600` | 600 | Requests a minute for each signed-in user, or for each client address when there is no valid session. `0` or less turns the limit off. `/api/v1/events` and `/api/v1/media` are not limited. Over the limit, the api answers 429 with `Retry-After`. |
| `TRUSTED_PROXIES` | Empty | The value of `CADDY_ADDR`, the Caddy address | Comma-separated CIDRs. reNgine reads the `X-Forwarded-For` header of requests that come from these addresses. |

## First administrator

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `ADMIN_EMAIL` | `admin@rengine.local` | In `api.env` | Email of the first administrator. reNgine creates this account when no user exists. |
| `ADMIN_USERNAME` | `rengine` | In `api.env` | Username of the first administrator. |
| `ADMIN_PASSWORD` | Empty | In `api.env`, given or generated | Password of the first administrator. Outside `DEBUG`, when no user exists, the api refuses to start if this is empty, has fewer than 10 characters, or is `rengine@123`, the value reNgine uses when the variable is not set. |

## Published ports

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `BIND_ADDR` | `127.0.0.1` | Not used | Development compose only. The address on which the db, redis and flower ports are published. |
| `APP_BIND_ADDR` | `127.0.0.1` | Not used | Development compose only. The address on which the api and frontend ports are published. `0.0.0.0` publishes on every interface. |

## Flower

Under the debug profile: `docker compose --profile debug up -d flower`

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `FLOWER_USER` | `admin` | admin | Flower user. Flower runs under the `debug` compose profile. |
| `FLOWER_PASSWORD` | Empty | Generated, 24 hexadecimal characters | Flower password. |

## Outbound calls that are not scan traffic

Intel feeds, RDAP, RIPEstat.

| Variable | Example value | Installer | Effect |
|---|---|---|---|
| `EGRESS_PROXY_URL` | Empty | Empty | Proxy for the outbound calls that the instance makes for itself. Scan traffic does not use it. These calls go to the threat intelligence feeds and CVE data (NVD, EPSS, KEV, the vulnerability templates and the ProjectDiscovery vulnerability API), WHOIS, RDAP, RIPEstat and ASN lookups, crt.sh, Shodan, ViewDNS, Hudson Rock, subfinder and the keyed subdomain sources, the bug bounty platforms, Telegram, notification channels, issue trackers, AI providers and their price list, and the key tests in Settings. The callback server test and an OpenAI-compatible server that is reached by its own URL do not use the proxy. |
| `EGRESS_TIMEOUT` | `30` | 30 | Timeout of those calls, in seconds. |

## Variables outside .env.example

An installed instance also uses these variables. `.env.example` does not list them.

| Variable | Where | Effect |
|---|---|---|
| `COMPOSE_PROJECT_NAME` | Production `.env` | `rengine3`. |
| `COMPOSE_FILE` | Production `.env` | `docker-compose.prod.yml:ports.yml`. |
| `RENGINE_IMAGE` | Production `.env` | Image repository prefix, `yogeshojha/rengine` by default. |
| `RENGINE_TAG` | Production `.env` | Image tag of the installed release. `rengine version` prints it. |
| `RENGINE_SRC` | Production `.env` | Path of the checkout when reNgine is installed from source. Empty otherwise. |
| `PUBLIC_ORIGIN` | Production `.env` | The origin of the interface. `rengine status` checks the API at this origin. |
| `RENGINE_HOST` | Production `.env` | The domain when reNgine is installed in domain mode. Empty otherwise. |
| `ACME_EMAIL` | Production `.env` | Let's Encrypt account email. |
| `TLS_MODE` | Production `.env` | The exposure mode: `domain`, `ip`, `local` or `cert`. A redeploy reads it to write the `Caddyfile` again. An older `.env` without it gets the line when the installer runs again. |
| `DOCKER_SUBNET` | Production `.env` | `172.29.0.0/24`, or the first free /24 from 172.29 to 172.31 when that one is in use. |
| `CADDY_ADDR` | Production `.env` | Address .253 of `DOCKER_SUBNET`, `172.29.0.253` by default. |
| `WORKER_SCANS_REPLICAS` | Production `.env`, written by `rengine scale` | Number of worker-scans containers, 1 by default. |
| `EGRESS_USER_AGENT` | `shared/config.py` | User agent of the outbound calls that are not scan traffic. |
| `RENGINE_ADMIN_PASSWORD` | `install.sh` | Administrator password for the installer. |
| `RENGINE_BACKUP_PASSPHRASE` | `scripts/backup.sh` | Passphrase of a backup or a restore. When it is set, the script does not ask for it. |
| `POSTGRES_TEST_DB` | `tests/conftest.py` | Test database name, `rengine_test` by default. |

