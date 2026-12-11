# Errors, limits and counts

> This page lists the status codes, error bodies, query errors, rate limits and body size limits of the reNgine API. It also has the count cap of 10,000 and the responses where no count was computed.

Applies to reNgine 3.0.0. Sources: `api/app/main.py`, `api/app/core/validation_errors.py`, `api/app/core/db_errors.py`, `api/app/core/secret_errors.py`, `api/app/core/sanitize.py`, `api/app/core/throttle.py`, `api/app/core/body_limit.py`, `api/app/core/ratelimit.py`, `api/app/api/scope.py`, `api/app/api/v1/events.py`, `api/app/api/v1/toolbox.py`, `api/app/api/v1/viewdns.py`, `api/app/api/v1/mcp.py`, `api/app/api/v1/connectors.py`, `api/app/services/subdomain.py`, `api/app/services/endpoint.py`, `api/app/services/export.py`, `api/app/services/target_summary.py`, `api/app/services/target.py`, `shared/definitions/asset_query.py`, `shared/services/asset_query/parser.py`, `shared/services/asset_query/errors.py`, `shared/services/asset_query/leads.py`, `shared/models/asset_query.py`, `shared/models/target_summary.py`, `shared/services/scan_scope.py`, `shared/utils/crypto.py`, `shared/sse.py`, `api/app/services/scan_compare.py`, `api/app/services/timeline.py`, `api/app/api/v1/auth.py`, `shared/models/scan.py`, `api/app/api/access.py`, `api/app/api/v1/projects.py`, `shared/definitions/access_keys.py`, `api/app/services/access_keys.py`, `api/app/api/deps.py`, `shared/utils/text.py`. Revised 2026-12-06.

The reNgine API reports a problem in two ways. When it refuses a call, it returns an HTTP status and a JSON body with a `detail` key. When a search query cannot be parsed, it returns 200 with an `error` object and no rows. A search result is valid only when `error` is not set, and a count is exact only when `total_capped` is `false`. Queries use the [Query language](https://rengine.wiki/reference/query.md).

## Status codes

| Code | When |
|---|---|
| 200 | Success. A search also returns 200 when the query could not be parsed or the database refused it. See [Query errors](#query-errors). |
| 201 | The resource was created |
| 202 | A job was queued: exports, reports, issue creation, interest judging, bounty report sync |
| 204 | Success with no body: deletions and `POST /api/v1/auth/refresh` |
| 400 | The API refused a value: a target it does not recognise, an invalid stage override, a value longer than its column, a NUL byte in the query string |
| 401 | There is no session, or the token is expired, revoked or of the wrong type. An access key that is unknown, expired or revoked, or whose owner is inactive, gets `Access key is invalid, expired or revoked.` See [Sign in to the API](https://rengine.wiki/developers/api/authentication.md). |
| 403 | The account is inactive, the operation is for administrators only, the account does not hold the [feature](https://rengine.wiki/pentesters/users.md#features) the operation needs, the scan engine or scan context has [credentials](https://rengine.wiki/pentesters/users.md#credential-launch-rule), or the feature belongs to the other [instance mode](https://rengine.wiki/pentesters/instance-modes.md). A missing feature answers `{Feature} is not granted to this account.`, for example `Scanning is not granted to this account.` An access key is judged by the features of its owner. An account without **Secret values** that groups secrets by value, or downloads an export that was written unmasked, gets `Secret values are masked for this account.` A wrong `current_password` gets `Current password is incorrect.` `POST /api/v1/projects` from an account that cannot create projects returns `This account cannot create projects.` An access key gets `Access keys cannot call this endpoint.` for an operation no key can call, and `Access key is read-only.` when a Read key calls an operation that needs Read and write. See [Answers to a key](https://rengine.wiki/developers/api/authentication.md#key-answers). |
| 404 | The resource does not exist in the project. A project, target, scan or other row of a project the account is not a member of returns the same 404 and body as an unknown id, for example `Project not found.` |
| 409 | The state does not allow the call: a target that already exists, a scan that is not running or not paused, too many exports running |
| 413 | The request body is over the size limit |
| 422 | The request failed validation, a run comparison was refused, or a result operation has no scope |
| 424 | A ViewDNS lookup when no key is configured |
| 429 | The rate limit, a sign-in counter at its limit, or more than 20 event streams open for one user |
| 502 | An upstream service failed: WHOIS refresh, ViewDNS lookup, issue tracker |
| 503 | Something the API depends on is unavailable: the rate limiter, the worker on resume, the event stream capacity, a stored secret that cannot be decrypted, a database call that did not answer within 30 seconds, a query that Postgres stopped at its statement timeout |

## Error bodies

Every error body is a JSON object with one key, `detail`.

For an application error, `detail` is a string:

```json
{ "detail": "Scan not found." }
```

For a 422, `detail` is a list. This is true when the request could not be parsed and also when the operation refused a value after parsing. [Validation errors](#validation-errors) explains the list.

A value the database cannot store returns 400 with one of these messages:

| `detail` | Cause |
|---|---|
| `A value in the request is longer than the field allows.` | A string is longer than its column |
| `A number in the request is outside the range the field allows.` | A number is outside the range of its column |
| `A value in the request contains a NUL byte.` | A stored string contains a NUL character |
| `A value in the request is not valid for its field.` | Any other data exception |

These errors are about the request as a whole:

| Status | `detail` |
|---|---|
| 400 | `Query parameters must not contain NUL bytes.` |
| 413 | `The request body is larger than the 128 MB limit.` |
| 413 | `The request body is larger than the 64 KB limit.` |
| 503 | `{label} was sealed with a different SECRET_KEY and cannot be read. Restore the SECRET_KEY this instance was set up with, or enter the credential again.` |
| 503 | `The database did not respond. Check that the db service is running.` |
| 503 | `The query timed out. Narrow the filter and try again.` |

## Validation errors

In every 422, `detail` is a list. Each item has `loc`, `msg` and `type`, and no `input` field. Some messages name the refused value, such as `{cve} is not a CVE identifier.`

```json
{
  "detail": [
    {
      "loc": ["query", "project_id"],
      "msg": "Pass scan_id for one run, or project_id for the whole project.",
      "type": "value_error"
    }
  ]
}
```

A 422 has two possible causes. Both use the same format:

| Cause | `type` | `msg` |
|---|---|---|
| The request model refuses the request before the operation runs. A field is missing, a value is outside its limit, or the request breaks a rule written in the model. | pydantic's type, such as `missing`, or `value_error` for a rule in the model | pydantic's text. For a rule in the model, the text is `Value error, ` followed by the sentence, for example `Value error, Select at least one target.` with `loc` `["body"]`. |
| The operation refuses a value after parsing. It does this through `validation_detail(loc, msg)` in `api/app/core/validation_errors.py`. | `value_error` | The sentence only, with no prefix |

In both cases `loc[0]` is `query`, `body` or `path`. The parts after it give the parameter or field. When a rule applies to several fields, `loc` is `["body"]` only.

This table lists the refusals that the pages in this section mention, with the `loc` of each one:

| Refusal | `loc` | `msg` |
|---|---|---|
| A result operation with neither `scan_id` nor `project_id` | `["query", "project_id"]` | `Pass scan_id for one run, or project_id for the whole project.` |
| A run comparison of two runs that cannot be compared | `["query", "baseline"]` | The refusal, such as `Select two different runs.` See [Which runs you can compare](https://rengine.wiki/developers/api/compare-runs.md#which-runs-you-can-compare). |
| An export with `filters` that the dimension does not accept, a `q` that does not compile, or a filter that holds a NUL byte | `["body", "filters"]` | `Export filter {field} is not valid.`, for example `Export filter q is not valid.` See [Export results](https://rengine.wiki/developers/api/export.md#errors). |
| A new password that the password rule refuses | `["body", "new_password"]` | The rule, such as `Value error, Password must be at least 10 characters.` See [Sign in to the API](https://rengine.wiki/developers/api/authentication.md#errors). |
| A timeline read where `scan_id` is a focused run | `["query", "scan_id"]` | `Timeline reads census runs. This run is focused.` |
| A DNS, infostealer or BGP refresh on a target type that the lookup does not work with | `["path", "target_id"]` | `DNS lookup applies to domain and URL targets only.`, `Infostealer lookup applies to domain and URL targets only.` or `BGP enrichment applies to IP, IP range and ASN targets only.` |

## Query errors

A dimension is one kind of scan result, such as web assets or endpoints. Each dimension has a search operation, `POST /api/v1/<dimension>/search`. When a query has a query language error, the search returns 200 with an `error` object, an empty `items` list and `total` 0. When `error` is set, `total` is not a match count.

```json
{
  "items": [],
  "total": 0,
  "total_capped": false,
  "error": {
    "message": "Unclosed group.",
    "hint": "Close it with ).",
    "start": 15,
    "end": 26
  }
}
```

This is the response to `{"q": "status:200 and (tech:nginx"}`. The `error` object has these fields:

| Field | Type | Description |
|---|---|---|
| `message` | string | What is wrong |
| `hint` | string or null | How to correct it |
| `start` | integer | Position in `q` of the first character of the part that is wrong |
| `end` | integer | Position after the last character of the part that is wrong. `start` and `end` are 0 when the database refused the query. |

A query can also be parsed correctly and then fail while the database runs it. The `error` object then has one of these:

| `message` | `hint` |
|---|---|
| `Invalid regular expression.` | `PostgreSQL regular expression syntax applies.` |
| `The search timed out.` | `Add a field filter.` |
| `A number is out of range.` | |
| `A value has the wrong type.` | |
| `A search term is too long to index.` | |

### Query limits

This table lists the limits on a query. The last column is the response over the limit.

| Limit | Value | Over the limit |
|---|---|---|
| Length of `q` | 2,000 characters | 422 on the search body |
| Parts of one query | 40 | `The query has too many parts.` |
| Free-text words | 8 | `Too many free-text words.` with `Use at most 8, or narrow with a field.` |
| Length of a regular expression | 200 characters | `The regular expression is too long.` |
| Statement time | 20 seconds | `The search timed out.` |
| Queries in one `POST /api/v1/<dimension>/search/counts` | 32 | 422 with `loc` `["body", "queries"]` |

## Global rate limit

reNgine limits how many requests each user can send per minute. When there is no valid session, the limit applies to the client address.

| Item | Value |
|---|---|
| Limit | `GLOBAL_RATE_LIMIT_PER_MINUTE`, default 600 requests. See [Configuration variables](https://rengine.wiki/reference/configuration.md). |
| Window | One calendar minute |
| Who is counted | The user that a valid access token belongs to. reNgine reads the token from the bearer header or the `access_token` cookie. An access key counts toward its owner. reNgine keeps the owner of a key in Redis for 5 minutes after it records a use of the key, and a key request outside that time counts toward the client address. Without a valid token or key, reNgine counts the client address. |
| Not counted | `OPTIONS` requests, paths under `/api/v1/events` and `/api/v1/media` |
| Turned off | When the limit is 0 or less |
| Redis unreachable | reNgine does not apply the limit |

A request over the limit gets this response:

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 23
Content-Type: application/json

{"detail": "Rate limit exceeded. Try again in a minute."}
```

`Retry-After` is the number of seconds left in the current minute.

### Operation limits

Some operations have their own limits, in addition to the global one:

| Operation | Limit | Response |
|---|---|---|
| Sign-in and second factor | See [Sign-in limits](https://rengine.wiki/developers/api/authentication.md#sign-in-limits) | 429 `Too many attempts. Try again in {n} seconds.` |
| Requests with an access key that is invalid, expired or revoked | 50 failures per client address in 15 minutes | 429 `Too many attempts. Try again in {n} seconds.` |
| `POST /api/v1/mcp` with an unknown token | 20 failures per client address in 15 minutes | 429 `Too many attempts. Try again in {n} seconds.` |
| Connector operations with an unknown token | 20 failures per client address in 15 minutes | 429 `Too many attempts. Try again in {n} seconds.` |
| Toolbox runs | 30 per user per minute | 429 `Too many toolbox runs. Try again in a minute.` |
| ViewDNS lookups | 30 per user and lookup kind per minute | 429 `Too many attempts. Try again in {n} seconds.` |
| `POST /api/v1/scans/batch` | 500 targets | 422, `msg` `Value error, Select at most 500 targets.` with `loc` `["body"]` when the two lists together hold more than 500. More than 500 in one list gets `type` `too_long` with `loc` `["body", "target_ids"]` or `["body", "target_values"]`. |
| `POST /api/v1/exports` | 3 queued or running exports per project | 409 `{n} exports are running. Wait for one to finish.` |
| `GET /api/v1/events/stream` | 1,000 streams per api process | 503 `Too many event streams.` |
| `GET /api/v1/events/stream` | 20 streams per user | 429 `Too many event streams for this user.` |

The sign-in, access key, MCP, connector and ViewDNS counters return only `Too many attempts.` when the counter has no remaining time to report.

## Body size limits

The API refuses a request body that is too large. The limit depends on the path:

| Path | Limit | Response |
|---|---|---|
| Under `/api/v1/auth/` | 64 KB | 413 `The request body is larger than the 64 KB limit.` |
| Every other path | 128 MB | 413 `The request body is larger than the 128 MB limit.` |
| `POST /api/v1/targets/import/csv` file | 10 MB | 413 `The CSV file is larger than the 10 MB limit.` |

Caddy is the web server in front of reNgine. It applies the same 128 MB limit to `/api/*` on the interface origin.

## Counts

### The cap

Search counts stop at 10,000. This limit is called the cap. Two fields report whether the count is exact:

| Field | Value |
|---|---|
| `total` | The number of matching rows, or 10,000 when more match |
| `total_capped` | `true` when more than 10,000 rows match |

Lead, tab and count operations, such as [Count several queries at once](https://rengine.wiki/developers/api/search-counts.md), apply the same cap to each count. They return a `capped` flag next to it. reNgine computes these counts with the same scope, filter and query compiler as the search they open, so a count equals the number of rows that search returns, up to the cap.

### Counts that were not computed

An empty or missing count does not mean zero. In these cases no count was computed:

| Response | Meaning |
|---|---|
| `QueryCounts` or `QueryLeads` with `computed: false` | No count was computed. The query did not compile or the database refused it. The empty `counts` does not mean zero. |
| A query that is missing from `counts` in `POST /api/v1/<dimension>/search/counts` | That query did not compile |
| `error` set on a search response | `total` is not a match count |

### Not scanned and zero

When no run produced a dimension, the API reports it as not scanned and not as zero. The interface does the same in [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md#counts). A run covers a dimension when a stage that produces it succeeded or when the run wrote rows for it.

This table shows how each response reports the two cases:

| Response | Not scanned | Scanned, nothing found |
|---|---|---|
| `GET /api/v1/targets/{target_id}/summary`, `surface[]` | `covered: false`, `value: null` | `covered: true`, `value: 0` |
| `ScanRead.findings` on a run | `covered: false` | `covered: true` with zero counts |
| `GET /api/v1/scans/compare`, `dimensions[].verdict` | `comparability: "not_covered"` and a `note` | Counts of 0 |

In the target summary, `previous` and `delta` are null when only one run covered the dimension.

### New rows

`is:new` and the `new` body filter match new rows. A row is new when an earlier run of its target recorded rows of the dimension and none of the earlier runs recorded that row. In the first run of a target, no row is new. [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md#new-rows-and-the-baseline) shows the same rule in the tables.

## Where to go next

- [Sign in to the API](https://rengine.wiki/developers/api/authentication.md): the 401 and 429 responses of the session calls.
- [Count several queries at once](https://rengine.wiki/developers/api/search-counts.md): the counts operation and its `computed` and `capped` fields.
- [Search web assets](https://rengine.wiki/developers/api/search-web-assets.md): the search response that contains the `error` object.
