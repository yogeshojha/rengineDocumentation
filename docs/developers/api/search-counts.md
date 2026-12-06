---
title: Count several queries at once
description: POST /api/v1/<dimension>/search/counts returns the number of rows for up to 32 queries in one request, over the same scope as the search. Every result dimension has a counts route. A count stops at 10,000.
layout: pane
endpoint: POST /api/v1/subdomains/search/counts
sources:
  - api/app/api/v1/subdomains.py
  - api/app/api/v1/endpoints.py
  - api/app/api/v1/ports.py
  - api/app/api/v1/ip_addresses.py
  - api/app/api/v1/vulnerabilities.py
  - api/app/api/v1/software.py
  - api/app/api/v1/secrets.py
  - api/app/api/scope.py
  - api/app/services/subdomain.py
  - shared/models/asset_query.py
  - shared/definitions/asset_query.py
  - shared/services/asset_query/leads.py
revised: 2026-11-09
---

The call counts all the queries in one database statement. A dimension is one kind of result, such as web assets or endpoints. It uses the same facets as the search, so each count equals the number of rows a search for that query returns. A facet is a filter on one field of the search body, such as the status. Queries use the [query language](../../reference/query/index.md).

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Count several queries at once

One request counts, for example, `is:live`, `is:new` and `is:vulnerable` over the same scope.

1. Send the same query parameters as the search of the dimension. [Result scope](index.md#choose-which-results-you-get) lists them. `scan_id` selects one run. `project_id` selects the latest covering run of every target, and `target_id`, `organization_id` or `tag_id` limit the targets. Web assets always need `project_id`. <span class="rn-ref" data-tab="curl" data-mark="scope">Shown in the pane</span>
2. Put each query in `queries`. If the view that shows the counts has its own facets, also send `filter`, which is the search body of the dimension. The counts then stay exact with those facets. <span class="rn-ref" data-tab="curl" data-mark="body">Shown in the pane</span>
3. Read `counts`. Its keys are the query texts of the request. `capped` reports, for each query, whether more than 10,000 rows matched. In that case the count is 10,000. A query that cannot be parsed has no key, so a missing key does not mean zero. <span class="rn-ref" data-tab="curl" data-mark="response">Shown in the pane</span>

Every dimension has a counts route. This table lists the route, the body and the `filter` type for each one:

| Dimension | Route | Body | `filter` |
|---|---|---|---|
| Web assets | `POST /api/v1/subdomains/search/counts` | `SubdomainCountRequest` | `SubdomainFilter` |
| Endpoints | `POST /api/v1/endpoints/search/counts` | `EndpointCountRequest` | `EndpointFilter` |
| Services | `POST /api/v1/ports/search/counts` | `ServiceCountRequest` | `ServiceFilter` |
| IP addresses | `POST /api/v1/ips/search/counts` | `IpCountRequest` | `IpGroupFilter` |
| Vulnerabilities | `POST /api/v1/vulnerabilities/search/counts` | `VulnerabilityCountRequest` | `VulnerabilityFilter` |
| Software | `POST /api/v1/software/search/counts` | `QueryCountRequest` | None. The body has no `filter` field. |
| Secrets | `POST /api/v1/secrets/search/counts` | `QueryCountRequest` | None. The body has no `filter` field. |

The parameters are the same on every route:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Web assets: yes. Others: when `scan_id` is not set | | The project. Without `scan_id`, the scope is the latest covering run of every target. |
| `scan_id` | query | UUID | No | | One run |
| `target_id` | query | UUID, can be repeated | No | | Only these targets |
| `organization_id` | query | UUID | No | | Only the targets that belong to this organization |
| `tag_id` | query | UUID | No | | Only the targets that have this tag |
| `queries` | body | array of strings, at most 32, each at most 2,000 characters | No | `[]` | The queries to count, in the query language of the dimension |
| `filter` | body | object or null | No | `null` | The search body of the dimension. Its own `q` and facets apply to every count. |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Counts</b><span>web assets · example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="scope body">request</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/subdomains/search/counts?project_id=$PROJECT&scan_id=$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"queries": ["is:live", "is:new", "is:vulnerable",
                   "tech:jenkins", "status:5xx"],
       "filter": {"q": "not is:cdn"}}'
```

<div class="rn-pane-label" data-mark="response">response · 200</div>

```json
{
  "counts": {
    "is:live": 1204,
    "is:new": 37,
    "is:vulnerable": 212,
    "tech:jenkins": 2,
    "status:5xx": 9
  },
  "capped": {
    "is:live": false,
    "is:new": false,
    "is:vulnerable": false,
    "tech:jenkins": false,
    "status:5xx": false
  },
  "computed": true
}
```

<div class="rn-pane-label">request · status tabs</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/subdomains/search/tabs?project_id=$PROJECT&scan_id=$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"q": "is:live"}'
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "counts": { "all": 1204, "2xx": 1090, "3xx": 71, "4xx": 38, "5xx": 5, "none": 0 },
  "capped": { "all": false, "2xx": false, "3xx": false, "4xx": false, "5xx": false, "none": false },
  "computed": true
}
```
///

/// tab | Python
<div class="rn-pane-label">count the chips of a view</div>

```python
# client: httpx.Client signed in, see Authentication
params = {"project_id": PROJECT, "scan_id": SCAN}
queries = ["is:live", "is:new", "is:vulnerable", "status:5xx"]

r = client.post("/subdomains/search/counts", params=params, json={
    "queries": queries,
    "filter": {"q": "not is:cdn"},
})
r.raise_for_status()
answer = r.json()

if not answer["computed"]:
    raise RuntimeError("counts not computed, send the request again")

for q in queries:
    if q not in answer["counts"]:
        print(q, "did not parse")
        continue
    more = "+" if answer["capped"][q] else ""
    print(f"{answer['counts'][q]}{more}", q)
```
///

</div>
</div>

## Response

reNgine counts all queries in one database statement, with one branch for each query. Some queries read only their own row. reNgine counts all of these in a single pass over the rows in scope. A query that joins other tables gets its own branch and is counted up to the cap. The response is 200 with a `QueryCounts` object:

| Field | Type | Description |
|---|---|---|
| `counts` | object of integers | One entry for each query that was parsed. The key is the query text as sent. The value is at most 10,000. |
| `capped` | object of booleans | `true` for a query that matched more than 10,000 rows. Its count is 10,000. |
| `computed` | boolean | `true` when the statement ran. `false` when the database refused it or it timed out. `counts` and `capped` are then empty. reNgine does not keep this response. Send the request again. |

reNgine leaves a query that cannot be parsed out of `counts` and `capped`, and writes it to the log of the api service. [Errors, limits and counts](errors.md#counts) explains the cap and why it exists.

## Status tabs

A status tab is one of the [count tabs](../../pentesters/attack-surface.md#counts) above the table: `all`, `2xx`, `3xx`, `4xx`, `5xx` and `none`. `POST /api/v1/subdomains/search/tabs` needs a `SubdomainFilter` body. It returns the same `QueryCounts` object with one key for each status tab. reNgine clears the `statuses` facet of the body before it counts, so each tab counts the rows that match the other facets and `q`. If `q` cannot be parsed, the response is empty with `computed` `false`.

Endpoints, services, IP addresses and vulnerabilities each have their own `search/tabs` route, at `POST /api/v1/{endpoints,ports,ips,vulnerabilities}/search/tabs`. It needs the search body of that dimension and returns `QueryCounts` with one key for each of its tabs.

## Errors

This table lists the status and `detail` of each refusal. For a 422, `detail` is a list in the request validation format.

| Status | `detail` | What to do |
|---|---|---|
| 404 | `Scan not found.` | `scan_id` is not a run of `project_id`. Send a run that belongs to the project. |
| 422 | `[{"loc": ["query", "project_id"], "msg": "Pass scan_id for one run, or project_id for the whole project.", "type": "value_error"}]` | The request has neither `scan_id` nor `project_id`. On the web assets route, a missing `project_id` gives the type `missing` instead. |
| 422 | Validation list | More than 32 queries, a query longer than 2,000 characters, or a `filter` that is not the search body of the dimension. `loc` has the field. |

## Where to go next

- [Search web assets](search-web-assets.md): the rows behind a count, with the same scope and query.
- [Errors, limits and counts](errors.md#counts): the cap, `computed` and the difference between not scanned and zero.
- [Your attack surface](../../pentesters/attack-surface.md#counts): how the interface shows these counts.
