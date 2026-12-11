# How reNgine works

> reNgine runs as one Docker Compose stack with a FastAPI api, a SvelteKit frontend and Celery workers. This page lists the services and describes how a request reaches the api and how a scan runs.

Applies to reNgine 3.0.0. Sources: `docker-compose.yml`, `docker-compose.prod.yml`, `api/app/main.py`, `api/entrypoint.sh`, `api/Dockerfile`, `worker/Dockerfile`, `worker/app/celery.py`, `worker/app/tasks/scan.py`, `worker/app/orchestrator/stage.py`, `worker/app/orchestrator/finalize.py`, `shared/services/orchestrator/canvas.py`, `shared/services/celery_dispatch.py`, `shared/services/event_publisher.py`, `shared/definitions/workers.py`, `shared/sse.py`, `stages/registry.py`, `stages/base.py`, `stages/sink.py`, `api/app/api/v1/events.py`, `shared/services/notification_sync.py`, `api/app/core/redis_sse_bridge.py`, `api/app/api/v1/mcp.py`, `mcp/stdio.py`, `connectors/README.md`, `install.sh`, `frontend/Dockerfile`, `deploy/seccomp-chromium.json`, `stages/cloud_storage/stage.py`, `shared/models/scan.py`, `worker/app/tasks/source_ip.py`, `api/app/api/access.py`, `api/app/api/deps.py`, `shared/definitions/access_keys.py`, `api/app/services/access_keys.py`, `api/app/api/features.py`, `shared/definitions/features.py`, `worker/app/tasks/daily.py`. Revised 2026-12-07.

The api, the frontend and the workers share one PostgreSQL 16 database and two Redis instances. In production, Caddy serves the interface and the API on one address. [Where the code lives](https://rengine.wiki/developers/repository-layout.md) shows which directory belongs to which service.

## Services

[Troubleshooting](https://rengine.wiki/pentesters/troubleshooting.md#services) lists the same services for someone who runs an instance.

| Service | Image | Process | What it does |
|---|---|---|---|
| `api` | api | `uvicorn app.main:app`, port 8000 | HTTP API at `/api/v1`, server-sent events, the MCP server over HTTP |
| `frontend` | frontend | Vite dev server on port 5173 in development, `node build` on port 3000 in production | The interface |
| `worker-scans` | worker | `celery -A app.celery worker --queues=scans` | Runs the scan stages. Each container can run `CELERY_SCAN_CONCURRENCY` stages at the same time. |
| `worker-control` | worker | `celery -A app.celery worker --queues=scan_control` | Starts scans, moves a scan from one step to the next, resumes scans and finalizes them |
| `worker-default` | worker | `celery -A app.celery worker --queues=critical,default` | Background jobs and toolbox runs |
| `worker-beat` | worker | `celery -A app.celery beat` | Periodic tasks |
| `channels` | api | `python -m channels` | Remote control. Long-polls every chat channel that is turned on. |
| `ct-stream` | worker | `python -m app.ct_stream` | Certificate transparency stream for watched programs |
| `db` | `postgres:16.15-alpine` | `postgres` with tuning flags, data checksums on | PostgreSQL 16. It gets two minutes to stop, so it can write its checkpoint first. |
| `redis` | `redis:8.10-alpine` | `redis-server --appendonly yes --maxmemory-policy noeviction` | Celery broker and results, session revocation, the SSE channel, counters |
| `cache` | `redis:8.10-alpine` | `redis-server --save "" --appendonly no --maxmemory-policy allkeys-lru` | Cached aggregates and crt.sh answers. No persistence. |
| `caddy` | `caddy:2.11-alpine` | Caddy | Production only. TLS. Routes `/api/*` to `api:8000` and every other path to `frontend:3000`. |
| `migrate` | api | `alembic upgrade head` | Production only. Runs once, before the api and the workers start. |
| `volume-init` | worker | `chown` of the data directories | Production only. Runs once. Makes the image user the owner of the data volumes. |
| `flower` | worker | `celery -A app.celery flower --port=5555` | Celery Flower under the `debug` compose profile, on `127.0.0.1:5555` |

Compose runs every Python process through `uv run`. The worker services publish no port. In production, `rengine scale` sets `WORKER_SCANS_REPLICAS` and runs more `worker-scans` containers. The production compose file pins the `postgres`, `redis` and `caddy` images by digest and by tag. A pull gets the same image until the compose file changes.

### Production container limits

Every production service except `db`, `redis`, `cache` and `flower` drops the Linux capabilities it does not need. The workers that start Chromium also load their own seccomp profile. The table shows the user, the capabilities and the other limits of each service.

| Services | User | Capabilities | Other |
|---|---|---|---|
| `api`, `migrate`, `channels`, `frontend` | `rengine`, uid 10001 | `cap_drop: [ALL]` | `no-new-privileges`. `channels` runs under `init: true`. |
| `worker-default`, `worker-scans`, `worker-control`, `worker-beat`, `ct-stream` | `rengine`, uid 10001 | `cap_drop: [ALL]`, `cap_add: [NET_RAW]`. The naabu binary has the file capability `cap_net_raw+eip`, so a SYN scan works without root. | `init: true`, `oom_score_adj: 300`. `worker-scans` has `oom_score_adj: 500` and `shm_size: 512m`. `worker-default` and `worker-scans` load `deploy/seccomp-chromium.json`. |
| `volume-init` | root, `user: "0:0"` | `cap_drop: [ALL]`, `cap_add: [CHOWN, DAC_READ_SEARCH]` | `network_mode: none`. Makes `rengine` the owner of the eight data directories, including `/app/beat-state` and `/app/ct-state`, then exits. |
| `caddy` | Image default | `cap_drop: [ALL]`, `cap_add: [NET_BIND_SERVICE]` | `no-new-privileges`. Address `.253` of the Docker subnet, `172.29.0.253` by default, which is the address in `TRUSTED_PROXIES`. |
| `db`, `redis`, `cache` | Image default | Image default | |
| `flower` | `rengine`, uid 10001 | Image default | Runs only under the `debug` profile. |

`deploy/seccomp-chromium.json` is Docker's default profile with one more rule. The rule allows `chroot`, `clone` and `unshare`, which Chromium's namespace sandbox needs. When the api and worker images are built, they remove the setuid and setgid bits from every file.

The diagram shows how the services connect.

```text
                          browser
                             |
             caddy (production: TLS, one origin)
              | /api/*                    | other paths
              v                           v
   api (FastAPI) ---------------------  frontend (SvelteKit)
    |  /api/v1           REST
    |  /api/v1/events    server-sent events  <---- redis pub/sub "rengine:sse_events"
    |  /api/v1/mcp       MCP over HTTP                         ^
    |                                                          |
    |  send_task -> redis (broker)                              |
    v                                                          |
   worker-control   (scan_control)  launch, step, resume, finalize
   worker-scans     (scans)         one stage per slot  -------+
   worker-default   (default, critical)  jobs, toolbox runs
   worker-beat      schedule ticks and maintenance
    |
    v
   db (PostgreSQL 16)        cache (aggregates, evicts)

   channels (Telegram, api image)    ct-stream (CT log, worker image)
```

## Images

The repository builds three images: api, worker and frontend. Both Python images set `WORKDIR /app` and `PYTHONPATH=/app`, so each top-level package is imported by its directory name.

| Package | api image | worker image |
|---|---|---|
| `app` | `api/app` | `worker/app` |
| `shared`, `tools` | Yes | Yes |
| `stages`, `reports`, `interest`, `toolbox` | Yes | Yes |
| `mcp`, `channels`, `connectors` | Yes | No |
| `alembic`, `alembic.ini`, `binaries` | Yes | No |
| Scanner binaries in `/usr/local/bin` | No | Yes |

In production, all three images run as the user `rengine`, uid 10001. Each Dockerfile creates this user from the build argument `RENGINE_UID`.

## Request path

A request from the browser goes through these steps. A request from a script goes through the same steps, starting at step 2.

1. The browser calls a relative URL under `/api/v1` with `credentials: 'include'`.
2. In production, Caddy forwards `/api/*` to `api:8000` with `flush_interval -1` and a 128 MB request body limit. In development, the Vite dev server forwards `/api` to `http://api:8000`.
3. The middleware runs in this order: CORS, NUL rejection, the global rate limit, the body size limit.
4. The route dependency finds the user from the `Authorization: Bearer` header or the `access_token` cookie. A bearer value that starts with `rngkey_` is an access key. For a key, `access_key_gate`, a dependency of every route, checks the key and looks up the rule of the route in `shared/definitions/access_keys.py`. [Sign in to the API](https://rengine.wiki/developers/api/authentication.md) shows where a script gets a key or a session. A route that needs an account feature also has a `FeatureGate` dependency from `api/app/api/features.py`. When the account does not hold the feature, it answers 403 with a detail such as `Scanning is not granted to this account.` For an access key, reNgine checks the features of the key's owner. `access_key_gate` refuses a key whose owner does not hold **API access** with 403 `API access is not granted to this account.` [Features](https://rengine.wiki/pentesters/users.md#features) lists the features.
5. The handler gets an `AsyncSession` and calls a service class in `api/app/services/`.

The api talks to PostgreSQL with async sessions on asyncpg. The workers use sync sessions on psycopg2.

When an api process starts, its lifespan runs these steps in order:

1. The signing key check.
2. The AI call ledger.
3. The first administrator seed.
4. The connection pool check.
5. The stage coverage map, `covering_stages`. It says which stages count as a scan of each dimension.
6. The Redis SSE bridge.

If any step fails, the process logs `Failed to initialize the application: <error>` and stops.

## Scan pipeline

A scan goes through these steps after **Start scan**. [Run a scan](https://rengine.wiki/pentesters/run-a-scan.md) describes **Start scan**.

1. **Launch.** `POST /api/v1/scans/batch` creates one `scans` row per target with status `pending`. `scans.execution_config` stores the resolved configuration. The header values, the proxy URL and the tool arguments in it are encrypted. When `instance_settings.source_ip_lookups` is on, `app.tasks.source_ip.check` fills in `scans.source_ip` at the start and the end of the run. It records the address that the traffic of the run comes from, and it goes through the run's proxy when the run has one. After the commit, the api sends `app.tasks.scan.run_scan` to the `scan_control` queue. The schedule tick runs every 60 seconds. It creates rows and sends `run_scan` in the same way.
2. **Admission.** Admission is the check that decides if a scan can start now. `run_scan` runs on `worker-control`. It locks the row and lets the scan start when the number of running scans stays under the instance limit, `instance_settings.concurrent_scans`. A scan that has to wait stays `pending`. It starts when another run ends.
3. **Steps.** `run_scan` sets the status to `running`, builds the canvas and starts its first step. reNgine works out the steps from `Stage.depends_on`. `stages/registry.py:execution_plan` puts each stage in a step by its longest chain of dependencies. Stages that no other stage waits for go in the last steps. A step with several stages is a Celery chord. Its callback, `app.tasks.scan.run_scan_step`, starts the next step.
4. **Stages.** Each stage is one `app.tasks.scan.run_scan_stage` task on the `scans` queue. `run_stage` creates a `scan_activities` row and sends the `stage_started` event. It records `skipped` when the target type is not in the stage's `applies_to`, or when the stage is not turned on for the run. Otherwise the stage runs and records `success`, `partial`, `failed`, `aborted` or `paused`.
5. **Results.** A stage writes rows through `ResultSink` while its tool runs. The sink commits every 500 rows or 2 seconds. After a flush, it updates the counters of the scan and sends the `results_found` event, at most once every 2 seconds.
6. **Finalize.** After the last step, `app.tasks.scan.finalize_scan` closes the scan. It turns the stage results into one status, `completed` or `failed`, and stores the counts. It lets waiting scans start. It finishes the scan surface plan and the deltas of the run, writes the activity log entry and sends the final event. A completed full scan then starts the exposure evaluation, which sends the digest notification. A failed scan sends its notification directly.

A canvas is the Celery plan of a run. The canvas of a new run has all 32 stages in 8 steps. A stage that does not run records `skipped`.

| Step | Stages |
|---|---|
| 1 | `asset_seed`, `seed_resolution`, `subdomain_discovery`, `target_enrichment` |
| 2 | `host_discovery`, `session_check`, `takeover`, `zone_transfer` |
| 3 | `cdn_check`, `netblock_sweep`, `passive_ports`, `reverse_dns` |
| 4 | `port_scan`, `vhost` |
| 5 | `http_probe` |
| 6 | `broken_links`, `content_discovery`, `origin_probe`, `service_fingerprint`, `url_discovery`, `waf_detect` |
| 7 | `ai_detection`, `cloud_storage`, `dns_posture`, `endpoint_probe`, `ip_enrichment`, `lookalike_domains`, `name_ownership`, `screenshot`, `vulnerability_scan` |
| 8 | `dast_scan`, `secret_mining` |

Step 7 has the most stages, nine. reNgine uses that number for the automatic limit of concurrent scans. It takes the stage slots of the running `worker-scans` containers and divides them by nine. [Stages](https://rengine.wiki/reference/stages.md) describes each stage. [How data is stored](https://rengine.wiki/developers/data-model.md#writing-rows) describes the rows a stage writes.

### Cancel, pause and resume

| Action | What happens |
|---|---|
| Cancel | Sets the status. Running stages check every 2 seconds if they must stop, and then stop. Queued stages record `aborted`. The api starts finalize. |
| Pause | Sets the scan and its running activities to `paused` in one transaction, then revokes the queued tasks. Running stages stop at the same check and run again when you resume. |
| Resume | Sets `running`, adds 1 to `scans.run_epoch` and starts `app.tasks.scan.resume_scan`. That task builds a new canvas from the first step that did not finish. A task with an earlier epoch returns without running. |

A scan is always in one of these statuses: `pending`, `running`, `paused`, `completed`, `failed`, `cancelled`. A stage is in one of these: `pending`, `running`, `paused`, `success`, `partial`, `failed`, `skipped`, `aborted`.

## Queues

Each worker takes tasks from its own queues. Scan stages run on `worker-scans` and do not use the slots that `worker-control` needs to start scans, move them to the next step and finalize them. The table shows each queue, the worker that reads it and its tasks.

| Queue | Label | Worker | Tasks |
|---|---|---|---|
| `scan_control` | Scan control | `worker-control` | `app.tasks.scan.*`: launch, step hand-over, resume, finalize, admission |
| `scans` | Scan stages | `worker-scans` | `app.tasks.scan.run_scan_stage` |
| `default` | Background jobs | `worker-default` | Every other task, and `app.tasks.scan.reap_stalled` |
| `critical` | Toolbox | `worker-default` | `app.tasks.toolbox.*` |

All workers use the same Celery settings: JSON serialisation, `task_acks_late`, `worker_prefetch_multiplier=1`, `task_reject_on_worker_lost`, prefork pool, `worker_max_tasks_per_child=100`. The soft and hard task limits are `TASK_SOFT_TIME_LIMIT` and `TASK_HARD_TIME_LIMIT`. The broker visibility timeout and the result expiry are both the hard limit plus 3,600 seconds. Workers start with `--without-mingle --without-gossip`.

Each worker updates the file `/tmp/worker-heartbeat` every 30 seconds while it takes tasks and the broker answers. The compose healthcheck reads the file with `find /tmp/worker-heartbeat -mmin -2`. Sometimes a worker stops taking tasks and its process does not exit. If it is still up 60 seconds later, it logs `worker stopped consuming and did not exit, exiting now` and exits. Docker then starts it again.

`worker-beat` has no heartbeat file. Its healthcheck runs every 60 seconds with three retries. It looks for a `celerybeat-schedule*` file under `/app/beat-state` that was written in the last 10 minutes. `ct-stream` has no healthcheck.

### Periodic tasks

`worker-beat` starts these tasks on a timer. Each entry expires after its own interval.

| Entry | Task | Interval |
|---|---|---|
| `scan-schedule-tick` | `app.tasks.schedule.tick` | 60 seconds |
| `scan-stall-reap` | `app.tasks.scan.reap_stalled` | 5 minutes |
| `retention-enforce` | `app.tasks.retention.enforce` | 24 hours |
| `daily-jobs` | `app.tasks.daily.run` | 24 hours. Runs `library`, `new_checks`, `ai_prices` and `leaked_logins`, in that order. `library` updates the check library. `new_checks` starts follow-up runs with the checks the library gained, for the targets with **Monitor against new checks** on. `ai_prices` downloads the AI price list and updates the price of each saved AI provider. `leaked_logins` reads the infostealer report again for each target a daily tripwire watches, then runs the daily tripwires. |
| `threat-intel-refresh` | `app.tasks.threat_intel.refresh` | 24 hours |
| `certificate-recheck` | `app.tasks.freshness.certificates` | 4 hours |
| `ip-range-refresh` | `app.tasks.ip_asn.refresh` | 7 days |
| `ip-range-backfill` | `app.tasks.ip_asn.backfill` | 5 minutes |
| `hygiene-backfill`, `screenshot-backfill`, `software-backfill`, `secret-backfill`, `estate-enrich`, `scan-deltas-backfill` | One task each | 5 minutes |
| `watch-recheck` | `app.tasks.watch.recheck` | 10 minutes |
| `report-reap`, `export-reap` | `app.tasks.reports.reap`, `app.tasks.export.reap` | 10 minutes |
| `report-cleanup`, `export-cleanup` | `app.tasks.reports.cleanup`, `app.tasks.export.cleanup` | 24 hours |
| `notification-cleanup` | `app.tasks.notifications.cleanup` | 6 hours |
| `bounty-program-sync`, `bounty-report-sync`, `bounty-feed-sync` | `app.tasks.bounty_programs.*` | 1 hour. Each task does nothing in corporate mode. In bug bounty mode, `bounty-program-sync` and `bounty-feed-sync` run when their own interval has passed. `bounty-report-sync` runs on every tick unless the program sync interval is `off`. |
| `issue-status-refresh` | `app.tasks.issue_trackers.refresh` | `STATUS_REFRESH_SECONDS` |
| `tripwire-prune` | `app.tasks.tripwires.prune` | 24 hours |

`worker-beat` stores its state in `/app/beat-state/celerybeat-schedule` on the `beat_state` volume.

## Live updates

reNgine sends live updates to the interface as server-sent events (SSE), in three steps:

1. A worker or the api publishes `{"channel", "event_type", "data"}` to the Redis channel `rengine:sse_events`.
2. Each api process runs `RedisSSEBridge`, started in the application lifespan. It subscribes to that channel and passes each message to the `SSEManager` in the same process.
3. The browser keeps one `EventSource` open on `GET /api/v1/events/stream?channels=<list>`.

[Follow a scan](https://rengine.wiki/developers/api/get-scan.md#event-stream) shows how a script reads the stream.

| Item | Value |
|---|---|
| Channels | `broadcast`, `project:<project id>`. The server drops a `project:` channel of a project the account does not open. |
| Event types | `notification` on `broadcast` for a notification of the whole instance and on `project:<id>` for a notification of a project. `activity` and `scan` on `project:<id>`. |
| Withheld notifications | The server does not send a `notification` of type `integration` or `watch` to an account without the **Bounty Hub** feature. |
| Scan event kinds | `scan_started`, `scan_completed`, `scan_failed`, `scan_cancelled`, `scan_paused`, `scan_resumed`, `stage_started`, `stage_progress`, `stage_completed`, `command_started`, `command_finished`, `results_found`, `interest_ready` |
| Frame | `event: message` with `data: {"channel", "type", "data", "ts"}` |
| Heartbeat | After 30 seconds without a message, the server checks the token. It sends `event: heartbeat` with `data: {}`, or it sends `event: unauthorized` and closes the stream. Before each message, the server also checks whether the tokens of the account were revoked after the stream's token was issued, and sends `event: unauthorized` and closes the stream when they were. |
| Event id and replay | No `id:` line and no `Last-Event-ID`. The server does not send missed events again after a reconnect. A client calls `GET /api/v1/scans` to get the current state. |
| Limits | 1,000 streams per api process, 20 streams per user, 100 queued messages per stream |
| Rate limit | The global rate limit does not apply to `/api/v1/events` |

When the stream refuses a request, it answers with one of these errors:

| Status | Detail |
|---|---|
| 400 | `At least one channel is required.` |
| 403 | `No valid channels in request.` Every requested channel was malformed or belongs to a project the account does not open. |
| 503 | `Too many event streams.` |
| 429 | `Too many event streams for this user.` |

## Shared package

`shared/` has the code that both Python images import.

| Path | Content |
|---|---|
| `shared/config.py` | `BaseAppSettings`, `APP_VERSION` read from `VERSION` |
| `shared/models/` | SQLModel tables and their `Create`, `Read` and `Update` schemas |
| `shared/definitions/` | Constants and vocabularies, one definition per concept |
| `shared/enums/` | Enumerations |
| `shared/services/` | Services used by the api and the workers: the asset query compiler, the orchestrator canvas, inventories, the notifier, retention, scan admission |
| `shared/utils/` | Helpers: encryption, network parsing, text scrubbing, time |
| `shared/plugins.py` | Finds the plug-in classes in a directory |
| `shared/sse.py`, `shared/redis.py`, `shared/http.py`, `shared/logging.py` | Sending SSE messages to all streams, Redis clients, outbound HTTP clients, the field logger |

`shared/` does not import `fastapi` at the top of a module, because the worker image has no FastAPI.

reNgine defines each enum and constant once. Lists of values that the interface shows are defined in `shared/definitions/` or `shared/enums/`. The frontend has a copy of them under `frontend/src/lib/config/` or `frontend/src/lib/types/`. Tests under `tests/grammar/` compare each copy with its definition. They read the frontend files from `/app/frontend-config`, which the development compose file mounts read-only.

## MCP server

The MCP server is the `mcp/` package in the api image. It has 26 tools for AI agents, reachable over three transports:

| Transport | How you reach it |
|---|---|
| HTTP | `POST /api/v1/mcp`, with an `rngmcp_` token in `Authorization: Bearer`. The route is not part of the OpenAPI document. |
| stdio | `docker compose exec -T -e RENGINE_MCP_TOKEN api /app/.venv/bin/python -m mcp.stdio` |
| Chat | The `channels` service calls the same tool layer for remote control commands |

reNgine writes every tool call to a Redis list with a maximum length. This includes the calls it refused. To connect an agent, see [Agents](https://rengine.wiki/agents.md). [MCP tools](https://rengine.wiki/reference/mcp-tools.md) lists every tool.

## Connectors

A connector links reNgine with a proxy tool. reNgine sends findings to the proxy, and pages browsed through the proxy come back to reNgine as endpoints. The proxy connectors are in `connectors/`, and the api serves them under `/api/v1/connectors`. Burp Suite is the only kind of connector.

| Part | Location |
|---|---|
| Extension source | `clients/burp/`, Java on the Montoya API |
| Built extension | `binaries/rengine-connector-0.1.0.jar`, mounted read-only into the api and served for download |
| Ingest | `POST /api/v1/connectors/ingest` with an `rngconn_` token |
| Hand-off | `GET /api/v1/connectors/actions` returns the queued Repeater, Intruder, Organizer and site map actions |

reNgine writes what it gets from the proxy as `endpoints` rows with source `proxy`. It puts them in the scan that covers the target. When a target has no full scan, reNgine creates a `Browsing · <connector>` run for them. To set up a connector, see [Burp Suite](https://rengine.wiki/pentesters/burp-suite.md).

## Data locations

[Back up and restore](https://rengine.wiki/pentesters/backup.md) explains what a backup archive contains.

| Data | Location |
|---|---|
| Entities, results, settings, token hashes | PostgreSQL |
| Resolved configuration of a run | `scans.execution_config`, with the secrets encrypted |
| Sessions | JWTs in httpOnly cookies. Revocation state in `redis`. |
| Access keys | SHA-256 hashes in `access_keys`. For each key, `redis` holds the calls not yet written to the table, and the owner for 5 minutes after a recorded use. |
| Celery messages and results | `redis`, database `REDIS_DB` and `REDIS_DB + 1` |
| Cached aggregates | `cache` |
| Toolbox runs, MCP call log | Redis lists with a maximum length |
| Screenshots | `scan_media/`, mounted at `/app/scan_media` |
| Check library, wordlists | Volumes `vuln_templates`, `wordlists` |
| Reports, exports, report fonts | Volumes `reports_out`, `exports_out`, `report_fonts` |
| Beat and CT stream state | Volumes `beat_state`, `ct_state` |

## Where to go next

- [How data is stored](https://rengine.wiki/developers/data-model.md): the tables that the stages write to, and how reNgine compares runs.
- [Write a stage](https://rengine.wiki/developers/write-a-stage.md): add a step to the pipeline described above.
- [Troubleshooting](https://rengine.wiki/pentesters/troubleshooting.md): check the same services on a running instance when a scan does not finish.
