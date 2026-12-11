# Get started with the API

> The reNgine HTTP API returns JSON under /api/v1 at the address of the interface. This page lists the base URL of each install option and the rules every call follows.

Applies to reNgine 3.0.0. Sources: `api/app/main.py`, `api/app/config.py`, `api/app/api/router.py`, `api/app/api/pagination.py`, `api/app/api/scope.py`, `api/app/api/v1/celery_health.py`, `api/app/api/v1/projects.py`, `api/app/api/access.py`, `shared/services/project_access.py`, `api/app/api/v1/about.py`, `api/app/api/v1/ask.py`, `api/app/api/v1/events.py`, `install.sh`, `docker-compose.yml`, `docker-compose.prod.yml`, `frontend/vite.config.ts`, `shared/config.py`, `shared/models/asset_query.py`, `VERSION`, `api/app/api/v1/reference.py`, `api/app/services/api_reference.py`, `shared/definitions/api_reference.py`, `shared/models/reference.py`, `shared/definitions/access_keys.py`, `frontend/src/routes/(app)/profile/api-reference/+page.svelte`, `frontend/src/routes/(app)/profile/+page.svelte`, `frontend/src/lib/config/routes.ts`, `frontend/src/lib/config/api-reference.ts`. Revised 2026-12-07.

There is one version of the API, and an OpenAPI 3.1 document describes it, with `info.version` 3.0.0. Every call needs an access key or a session, as [Sign in to the API](https://rengine.wiki/developers/api/authentication.md) describes. The exceptions are the [health requests](#check-that-the-api-is-up) `GET /api/v1/health/health` and `GET /` on the API port, and the sign-in calls `POST /api/v1/auth/login`, `/auth/2fa/login`, `/auth/refresh` and `/auth/logout`. Connectors and MCP clients use their own tokens, as [Other tokens](https://rengine.wiki/developers/api/authentication.md#other-tokens) describes. A script sends an access key as `Authorization: Bearer rngkey_…`. When the API refuses a call, the response follows the formats in [Errors, limits and counts](https://rengine.wiki/developers/api/errors.md).

## Base URL

The base URL is the address of the reNgine interface followed by `/api/v1`. Caddy is the web server in front of reNgine. It sends every path under `/api/` to the api service without changing it, and it serves the interface for every other path.

| How reNgine is reached | Base URL |
|---|---|
| Public domain, `--domain <name>` | `https://<name>/api/v1` |
| Server address, `--ip [address]` | `https://<address>/api/v1`, or `https://<address>:<UI port>/api/v1` |
| Own certificate, `--tls-cert` and `--tls-key` | `https://<host>/api/v1`, or `https://<host>:<UI port>/api/v1` |
| Local, `--local` | `http://localhost:<UI port>/api/v1`. From another machine, use a tunnel. See [Reach a local install](https://rengine.wiki/pentesters/install.md#reach-a-local-install). |
| API port, `--api-port <port>` | `http://127.0.0.1:<port>/api/v1` |
| Development stack | `http://127.0.0.1:8000/api/v1`, or `http://127.0.0.1:5173/api/v1` through the Vite proxy |

[Install reNgine](https://rengine.wiki/pentesters/install.md) explains these install options.

### API port

`--api-port <port>` makes the api service available over plain HTTP on `127.0.0.1:<port>`, without Caddy in front. The port is closed by default, and `--no-api-port` closes it again. When the port is open, the installer prints an `API` line with `http://127.0.0.1:<port>`.

When `DEBUG` is off, the session cookies have the `Secure` attribute. curl still sends them to `127.0.0.1` over plain HTTP. The Python standard cookie jar, which httpx uses, does not send them. A Python client on the API port has to send the access token as `Authorization: Bearer`, as [Sign in to the API](https://rengine.wiki/developers/api/authentication.md) shows. An access key is sent in the same header and needs no cookie.

### Health checks

These requests report whether the api is up:

| Request | Who can call it | Response |
|---|---|---|
| `GET /api/v1/health/health` | Anyone | `{"status": "healthy"}` |
| `GET /` on the API port | Anyone | `{"message": "reNgine API"}` |
| `GET /api/v1/about` | A signed-in user | `version`, `release_url`, `mode`, `architecture`, the `postgres` and `redis` versions, `check_library`, the `tools` installed in the instance, `documentation_url` and `issue_url` |
| `GET /api/v1/health/queues` | An administrator | `responded`, and for each queue its `name`, `label`, `service` and number of `workers` |

## Versioning

| Item | Value |
|---|---|
| Path prefix | `/api/v1` |
| Versions | One. The version is part of the path. |
| OpenAPI | 3.1.0 |
| `info.title` | `reNgine` |
| `info.version` | `3.0.0`. reNgine reads it from the `VERSION` file of the release. |
| Paths | 413 paths, 481 operations |
| Security scheme | `HTTPBearer`, `bearerFormat: JWT` |

The repository has no written compatibility or deprecation policy for `/api/v1`. The code shows one version, and `info.version` follows the release. The release notes of each release list what changed in the API under [API changes](https://rengine.wiki/reference/release-notes.md#api-changes).

The OpenAPI document does not include the MCP endpoint `POST /api/v1/mcp`. [Connect your agent](https://rengine.wiki/agents/mcp/connect.md) describes it.

## OpenAPI document

The api service serves the OpenAPI document and two viewers at its own root.

| Path | Content | `DEBUG=true` | `DEBUG=false` |
|---|---|---|---|
| `/openapi.json` | OpenAPI 3.1 document | Served | 404 |
| `/docs` | Swagger UI | Served | 404 |
| `/redoc` | ReDoc | Served | 404 |

The installer writes `DEBUG=false`, and `.env.example` sets the same value, so an instance does not serve them. With `DEBUG=true` in `.env`, the development stack serves the document at `http://127.0.0.1:8000/openapi.json`. These paths are not under `/api/`, so the interface address does not serve them. An installed instance serves the [API reference](#api-reference) instead. This site publishes the 3.0.0 copy at <https://rengine.wiki/developers/api/openapi.json>, and [All paths](https://rengine.wiki/reference/http-api.md) lists every path.

## API reference

The API reference is a page of the interface at `/profile/api-reference`. It lists the operations an access key can call, and it works when `DEBUG` is off. The button **API reference** on the **Access keys** tab of the **Profile** page opens it.

The page groups the operations under ten headings: **Projects**, **Targets**, **Scans**, **Web assets**, **Addresses**, **Services**, **Endpoints**, **Findings**, **Compare** and **Notes**. For each operation it shows these items:

- The method, the path and a one-line summary
- The access the operation needs, **Read** or **Read and write**
- The path, query and body parameters, with their type and whether they are required
- An example body, when the operation takes a JSON body
- A curl request that sends the key from the variable `$RENGINE_KEY`

An operation is listed when an access key can call it, its path belongs to one of the ten groups and its route has a written summary. So the reference is a subset of the operations a key can call.

`GET /api/v1/reference` returns the same list as JSON, and an access key can call it. The response is a list of groups. Each group has `name` and `operations`. Each operation has `group`, `method`, `path`, `summary`, `access`, `parameters`, `example` and `curl`. Each parameter has `name`, `location`, `required`, `type` and `description`.

```bash
curl "$RENGINE/api/v1/reference" -H "Authorization: Bearer $RENGINE_KEY"
```

## Requests and responses

| Item | Rule |
|---|---|
| Request body | JSON, with `Content-Type: application/json`. `POST /api/v1/targets/import/csv` needs `multipart/form-data`. |
| Response body | JSON, except for the files and streams below |
| Event streams | `GET /api/v1/events/stream`, `POST /api/v1/ask/threads/{thread_id}/messages`, `POST /api/v1/ask/estate/threads/{thread_id}/messages` and `POST /api/v1/investigate/run` return `text/event-stream` |
| Plain text | `GET /api/v1/scans/compare/diff` returns `text/plain` |
| Files | Export and report downloads, screenshots under `/api/v1/media`, the connector client jar |
| Timestamps | UTC `date-time` strings, for example `2026-10-01T09:12:44.512031Z` |
| Unknown body fields | Bodies that do not allow extra fields, such as `ScanBatchCreate` and `ExportCreate`, refuse them with 422 |
| Success codes | 200, 201 when something is created, 202 when a job is queued, 204 for delete and refresh |

## Identifiers

The API identifies resources by UUIDs in their standard text form. This applies in paths, query parameters and bodies, notifications included.

Most operations need the project as the `project_id` query parameter. The target operations need `project_slug` instead, in the query or the body. `GET /api/v1/projects` returns both for every active project the account opens. An administrator opens every project. A standard user opens the projects it is a member of:

```json
[{ "id": "9b2f6d4e-1c3a-4f5b-8e7d-0a1b2c3d4e5f", "slug": "acme", "name": "acme", "is_active": true, … }]
```

## Pagination

List operations use page numbers. The dimension searches use an offset, which is the number of rows to skip. A dimension is one kind of result, such as web assets or endpoints.

This table shows the parameters for each method:

| Method | Where | Parameters | Response |
|---|---|---|---|
| Page | List operations such as `GET /api/v1/targets`, `GET /api/v1/scans`, `GET /api/v1/notes`, `GET /api/v1/activity` | Query `page`, 1 to 100,000, default 1. Query `size`, 1 to 100, default 50. | `items`, `total`, `page`, `size`, `pages` |
| Offset | Dimension search bodies, `POST /api/v1/<dimension>/search` | Body `limit`, 1 to 200, default 50. Body `offset`, 0 to 100,000,000, default 0. | `items`, `total`, `total_capped`, `error` |

Two dimension searches use different paging parameters:

| Operation | Paging |
|---|---|
| `POST /api/v1/endpoints/search` | Body `page`, 1 to 500,000, default 1, and `size`, 1 to 200, default 50. The response adds `page` and `size`. |
| `POST /api/v1/secrets/search` | Body `limit` 1 to 500, default 50. `offset` 0 to 100,000,000, default 0. |

Search counts stop at 10,000. When more rows match, `total_capped` is `true`. See [Counts](https://rengine.wiki/developers/api/errors.md#counts).

## Result scope

The result operations need a scope in the query string. The scope is one run, or the latest results of a whole project. A project scope can be limited to some targets.

| Parameter | Results |
|---|---|
| `scan_id` | One run |
| `project_id` | The latest run of every target in the project that covered the dimension |
| `target_id` | Only these targets. It can be repeated. |
| `organization_id` | Only targets that belong to this organization |
| `tag_id` | Only targets with this tag |

A request that has neither `scan_id` nor `project_id` returns 422 with this `detail`:

```json
[{ "loc": ["query", "project_id"], "msg": "Pass scan_id for one run, or project_id for the whole project.", "type": "value_error" }]
```

The web asset operations under `/api/v1/subdomains` always need `project_id`.

## Tags

The OpenAPI document groups operations under tags. This page writes the tag names as the routers declare them. Every tag name is in lower case, with hyphens between its words. Each tag has a section in [All paths](https://rengine.wiki/reference/http-api.md), for example [scans](https://rengine.wiki/reference/http-api.md#tag-scans).

| Area | Tags |
|---|---|
| Session and accounts | `authentication`, `two-factor`, `users`, `access-keys`, `reference`, `onboarding` |
| Organisation | `projects`, `organizations`, `tags`, `targets`, `notes`, `activity`, `notifications`, `whats-new`, `dashboard` |
| Scanning | `scan-engines`, `scan-contexts`, `schedules`, `scans`, `scan-tags` |
| Results | `subdomains`, `http-assets`, `endpoints`, `ports`, `ips`, `vulnerabilities`, `software`, `secrets`, `surface`, `cves`, `domain-posture`, `lookalikes`, `cloud-storage`, `interest`, `tripwires`, `exports`, `reports`, `media` |
| Libraries and intelligence | `vulnerability-templates`, `wordlists`, `threat-intelligence`, `datasets`, `out-of-band-testing`, `toolbox`, `whois`, `viewdns` |
| Integrations | `mcp`, `remote-control`, `connectors`, `issue-trackers`, `bounty-programs`, `bounty-reports`, `notification-channels`, `ask`, `investigate`, `ai` |
| Instance | `instance-settings`, `api-keys`, `proxies`, `health`, `about`, `events` |

Each result dimension has its own path prefix and its own search page:

| Dimension | Prefix | Search page |
|---|---|---|
| Web assets | `/api/v1/subdomains` | [Search web assets](https://rengine.wiki/developers/api/search-web-assets.md) |
| Endpoints | `/api/v1/endpoints` | [Search endpoints](https://rengine.wiki/developers/api/search-endpoints.md) |
| Services | `/api/v1/ports` | [Search services](https://rengine.wiki/developers/api/search-services.md) |
| IP addresses | `/api/v1/ips` | [Search IP addresses](https://rengine.wiki/developers/api/search-ips.md) |
| Vulnerabilities | `/api/v1/vulnerabilities` | [Search vulnerabilities](https://rengine.wiki/developers/api/search-vulnerabilities.md) |
| Software | `/api/v1/software` | [Search software](https://rengine.wiki/developers/api/search-software.md) |
| Secrets | `/api/v1/secrets` | [Search secrets](https://rengine.wiki/developers/api/search-secrets.md) |

These other operations have their own page:

| Task | Operations | Page |
|---|---|---|
| Count several queries at once | `POST /api/v1/<dimension>/search/counts` | [Count several queries at once](https://rengine.wiki/developers/api/search-counts.md) |
| Read how a dimension changed over the runs | `POST /api/v1/subdomains/timeline`, `/api/v1/ports/timeline`, `/api/v1/vulnerabilities/timeline` | [Read a timeline](https://rengine.wiki/developers/api/timelines.md) |
| Add a target | `POST /api/v1/targets` | [Add a target](https://rengine.wiki/developers/api/create-target.md) |
| Start a scan | `POST /api/v1/scans/batch` | [Start a scan](https://rengine.wiki/developers/api/start-scan.md) |
| Follow a scan | `GET /api/v1/scans/{id}`, `GET /api/v1/events/stream` | [Follow a scan](https://rengine.wiki/developers/api/get-scan.md) |
| Tag runs | `GET /api/v1/scan-tags`, `POST /api/v1/scan-tags/assign` | [Tag runs](https://rengine.wiki/developers/api/scan-tags.md) |
| Compare two runs | `GET /api/v1/scans/compare` | [Compare two runs](https://rengine.wiki/developers/api/compare-runs.md) |
| Export results | `POST /api/v1/exports` | [Export results](https://rengine.wiki/developers/api/export.md) |
| Cloud storage buckets | `GET /api/v1/cloud-storage`, `PATCH /api/v1/cloud-storage/triage` | [Cloud storage buckets](https://rengine.wiki/developers/api/cloud-storage.md) |
| Investigate a finding | `GET /api/v1/investigate/brief`, `POST /api/v1/investigate/run` | [Investigate a finding](https://rengine.wiki/developers/api/investigate.md) |
| Ask about your scan results | `POST /api/v1/ask/estate/threads`, `POST /api/v1/ask/estate/threads/{thread_id}/messages` | [Ask about your scan results](https://rengine.wiki/developers/api/ask.md) |

## Names in the examples

The examples on these pages use these names:

| Name | Value |
|---|---|
| `RENGINE` | The interface origin, for example `https://asm.example.com` |
| `RENGINE_KEY` | An access key, `rngkey_` followed by 48 hexadecimal characters |
| `jar` | A curl cookie jar that contains the session from `POST /api/v1/auth/login` |
| `PROJECT` | A project UUID from `GET /api/v1/projects` |
| `client` | An `httpx.Client` with `base_url` set to `$RENGINE/api/v1`, signed in or sending an access key as shown in [Sign in to the API](https://rengine.wiki/developers/api/authentication.md) |

An example that uses `-b jar` works the same with `-H "Authorization: Bearer $RENGINE_KEY"` in place of `-b jar`, when the operation is one that an [access key can call](https://rengine.wiki/developers/api/authentication.md#access-key-rules).

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar "$RENGINE/api/v1/projects"

# the same call with an access key
curl "$RENGINE/api/v1/projects" -H "Authorization: Bearer $RENGINE_KEY"
```

## Where to go next

- [Sign in to the API](https://rengine.wiki/developers/api/authentication.md): access keys and sessions.
- [Add a target](https://rengine.wiki/developers/api/create-target.md): adds a target to a project.
- [Start a scan](https://rengine.wiki/developers/api/start-scan.md): starts scans for up to 500 targets in one call.
- [HTTP API paths](https://rengine.wiki/reference/http-api.md): every path and who can call it.
