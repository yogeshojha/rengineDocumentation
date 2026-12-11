---
title: Search endpoints
description: "`POST /api/v1/endpoints/search` searches endpoints with a query. It returns the matching rows and their count. The Endpoints table of the reNgine interface uses the same operation."
sources:
  - api/app/api/v1/endpoints.py
  - shared/definitions/asset_query.py
  - shared/services/surface_query/
revised: 2026-12-07
generated: scripts/gen_api.py
layout: pane
endpoint: POST /api/v1/endpoints/search
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_api.py` and it reads `data/openapi.json` and `data/query-schema.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Query parameters

These parameters go in the URL. They set the project, runs and targets that reNgine searches.

| Name | Type | Required | Description |
|---|---|---|---|
| `scan_id` | string (uuid) or null | No | Scan ID. |
| `project_id` | string (uuid) or null | No | Project ID. |
| `target_id` | array of string (uuid) or null | No | Only these targets. |
| `organization_id` | string (uuid) or null | No | Only targets of this organization. |
| `tag_id` | string (uuid) or null | No | Only targets with this tag. |

`project_id` limits the search to one project. `scan_id` limits it to one run. `target_id` limits it to one target and can be repeated for several targets. Any signed-in user can call this operation. A standard user searches only the projects it is a member of. A `project_id` or `scan_id` of another project answers 404.

## Request body

The body is JSON of type `EndpointFilter`. `q` holds the query. Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`. reNgine refuses a body that has a field not listed here, with HTTP 422.

| Field | Type | Default | Limits | Description |
|---|---|---|---|---|
| `q` | string or null |  | At most 2,000 characters | The query, in the [endpoints query language](../../reference/query/endpoints.md). An empty or null value returns every row in scope. |
| `ids` | array of string (uuid) |  | At most 1,000 items | Only these row ids. |
| `host` | string or null |  | At most 500 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `dir_path` | string or null |  | At most 1,500 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `subtree` | boolean | `true` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `endpoint_class` | string or null |  | At most 40 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `source` | string or null |  | At most 40 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `interest` | string or null |  | At most 40 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `status_class` | string or null |  | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `probed` | boolean or null |  |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `new` | boolean | `false` |  | Only rows that are new in the run. |
| `hide_static` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `hide_root_only` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sort` | string | `path` | At most 20 characters | Sort key: `relevance`, `path`, `url`, `host`, `status`, `length`, `params`, `depth`, `seen`, `class`. |
| `direction` | string | `asc` | At most 4 characters | `asc` or `desc`. |
| `page` | integer | `1` | 1 to 500,000 | Page number. |
| `size` | integer | `50` | 1 to 200 | Rows per page. |

## Response

The response is a `EndpointPage`.

| Field | Type | Description |
|---|---|---|
| `items` | array of EndpointRead | The rows. Each one is a `EndpointRead`. |
| `total` | integer | How many rows match, up to the count cap. |
| `total_capped` | boolean | `true` when the count stopped at the cap. The real total is then this number or more. |
| `page` | integer | The page returned. |
| `size` | integer | Rows per page. |
| `error` | QueryError or null | Set when reNgine cannot read the query. `items` is then empty. |

When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. `start` and `end` are the positions of the problem in the query. A body that is not valid returns HTTP 422.

### Row fields

Each row in `items` is a `EndpointRead` with 40 fields.

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `scan_id` | string (uuid) |
| `target_id` | string (uuid) |
| `target_value` | string or null |
| `signature` | string |
| `url` | string |
| `host` | string |
| `port` | integer |
| `scheme` | string |
| `path` | string |
| `dir_path` | string |
| `filename` | string or null |
| `extension` | string or null |
| `depth` | integer |
| `params` | array of string |
| `param_count` | integer |
| `variants` | integer |
| `more_variants` | boolean |
| `methods` | array of string |
| `sources` | array of string |
| `primary_source` | string |
| `evidence` | array of SourceEvidence |
| `found_on` | string or null |
| `is_probed` | boolean |
| `status_code` | integer or null |
| `content_type` | string or null |
| `content_length` | integer or null |
| `title` | string or null |
| `words` | integer or null |
| `lines` | integer or null |
| `response_time` | number or null |
| `redirect_location` | string or null |
| `tech` | array of string |
| `endpoint_class` | string |
| `interest` | array of string |
| `http_asset_id` | string (uuid) or null |
| `subdomain_id` | string (uuid) or null |
| `archive_last_seen` | string (date-time) or null |
| `discovered_at` | string (date-time) |
| `is_new` | boolean |

## Related operations

These operations start with the same path.

| Operation | Summary |
|---|---|
| `POST /api/v1/endpoints/search/counts` | Endpoint counts for several queries |
| `POST /api/v1/endpoints/search/groups` | Endpoints grouped by a field |
| `POST /api/v1/endpoints/search/leads` | Endpoint leads |
| `POST /api/v1/endpoints/search/tabs` | Endpoint tabs |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Request</b><span>POST</span></div>

/// tab | curl
```bash
# RENGINE=https://asm.example.com; jar holds the session
curl -b jar -X POST \
  "$RENGINE/api/v1/endpoints/search?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"q": "is:param and is:live", "size": 50}'
```
///

/// tab | Python
```python
import httpx

with httpx.Client(base_url="https://asm.example.com") as client:
    client.post("/api/v1/auth/login",
                json={"username": user, "password": password})
    r = client.post("/api/v1/endpoints/search",
                    params={"project_id": project},
                    json={"q": "is:param and is:live", "size": 50})
    page = r.json()
```
///

/// tab | MCP
```json
{
  "name": "query_assets",
  "arguments": {
    "target": "example.com",
    "dimension": "endpoints",
    "query": "is:param and is:live"
  }
}
```
///

<div class="rn-pane-label">response · 200, one row shown, fields abridged</div>

```json
{
  "items": [
    {
      "url": "https://shop.example.com/api/cart?id=",
      "status_code": 200,
      "param_count": 1,
      "endpoint_class": "api",
      "sources": [
        "crawl"
      ]
    }
  ],
  "total": 3,
  "total_capped": false,
  "page": 1,
  "size": 50,
  "error": null
}
```

</div>
</div>
