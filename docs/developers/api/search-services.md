---
title: Search services
description: "`POST /api/v1/ports/search` searches services with a query. It returns the matching rows and their count. The Services table of the reNgine interface uses the same operation."
sources:
  - api/app/api/v1/ports.py
  - shared/definitions/asset_query.py
  - shared/services/surface_query/
revised: 2026-12-06
generated: scripts/gen_api.py
layout: pane
endpoint: POST /api/v1/ports/search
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

The body is JSON of type `ServiceFilter`. `q` holds the query. Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`. reNgine refuses a body that has a field not listed here, with HTTP 422.

| Field | Type | Default | Limits | Description |
|---|---|---|---|---|
| `q` | string or null |  | At most 2,000 characters | The query, in the [services query language](../../reference/query/services.md). An empty or null value returns every row in scope. |
| `ids` | array of string (uuid) |  | At most 1,000 items | Only these row ids. |
| `classes` | array of string |  | At most 10 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `ports` | array of integer |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `services` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sources` | array of string |  | At most 10 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `asns` | array of integer |  | At most 100 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `countries` | array of string |  | At most 100 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `cdn` | string | `any` | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `http` | string | `any` | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sensitive` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `named` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `new` | boolean | `false` |  | Only rows that are new in the run. |
| `sort` | string | `exposure` | At most 20 characters | Sort key: `exposure`, `port`, `ip`, `service`, `class`, `product`, `hosts`, `asn`, `country`, `status`. |
| `order` | string | `desc` | At most 4 characters | `asc` or `desc`. |
| `limit` | integer | `50` | 1 to 200 | Rows per page. |
| `offset` | integer | `0` | 0 to 100,000,000 | Rows to skip. |

## Response

The response is a `ServicePage`.

| Field | Type | Description |
|---|---|---|
| `items` | array of ServiceRead | The rows. Each one is a `ServiceRead`. |
| `total` | integer | How many rows match, up to the count cap. |
| `total_capped` | boolean | `true` when the count stopped at the cap. The real total is then this number or more. |
| `error` | QueryError or null | Set when reNgine cannot read the query. `items` is then empty. |

When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. `start` and `end` are the positions of the problem in the query. A body that is not valid returns HTTP 422.

### Row fields

Each row in `items` is a `ServiceRead` with 36 fields.

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `scan_id` | string (uuid) or null |
| `target_id` | string (uuid) or null |
| `target_value` | string or null |
| `ip` | string |
| `port` | integer |
| `protocol` | string |
| `state` | string |
| `service_name` | string or null |
| `service_class` | string |
| `description` | string |
| `registered` | boolean |
| `source` | string |
| `is_http` | boolean |
| `tls` | boolean |
| `product` | string or null |
| `version` | string or null |
| `banner` | string or null |
| `asn` | integer or null |
| `asn_org` | string or null |
| `country` | string or null |
| `prefix` | string or null |
| `is_cdn` | boolean |
| `cdn_name` | string or null |
| `scan_policy` | string or null |
| `host_count` | integer |
| `hosts` | array of string |
| `web_count` | integer |
| `status_code` | integer or null |
| `url` | string or null |
| `title` | string or null |
| `screenshot_path` | string or null |
| `is_sensitive` | boolean |
| `is_new` | boolean |
| `ai_services` | array of string |
| `ai_models` | array of string |

## Related operations

These operations start with the same path.

| Operation | Summary |
|---|---|
| `POST /api/v1/ports/search/counts` | Service counts for several queries |
| `POST /api/v1/ports/search/groups` | Services grouped by a field |
| `POST /api/v1/ports/search/leads` | Service Leads |
| `POST /api/v1/ports/search/tabs` | Service Tabs |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Request</b><span>POST</span></div>

/// tab | curl
```bash
# RENGINE=https://asm.example.com; jar holds the session
curl -b jar -X POST \
  "$RENGINE/api/v1/ports/search?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"q": "port:22 and is:sensitive", "limit": 50}'
```
///

/// tab | Python
```python
import httpx

with httpx.Client(base_url="https://asm.example.com") as client:
    client.post("/api/v1/auth/login",
                json={"username": user, "password": password})
    r = client.post("/api/v1/ports/search",
                    params={"project_id": project},
                    json={"q": "port:22 and is:sensitive", "limit": 50})
    page = r.json()
```
///

/// tab | MCP
```json
{
  "name": "query_assets",
  "arguments": {
    "target": "example.com",
    "dimension": "services",
    "query": "port:22 and is:sensitive"
  }
}
```
///

<div class="rn-pane-label">response · 200, one row shown, fields abridged</div>

```json
{
  "items": [
    {
      "ip": "203.0.113.10",
      "port": 22,
      "service_name": "ssh",
      "product": "OpenSSH",
      "version": "9.6",
      "is_sensitive": true
    }
  ],
  "total": 3,
  "total_capped": false,
  "error": null
}
```

</div>
</div>
