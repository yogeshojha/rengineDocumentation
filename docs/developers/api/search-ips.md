---
title: Search IP addresses
description: "`POST /api/v1/ips/search` searches addresses with a query. It returns the matching rows and their count. The IP addresses table of the reNgine interface uses the same operation."
sources:
  - api/app/api/v1/ip_addresses.py
  - shared/definitions/asset_query.py
  - shared/services/surface_query/
revised: 2026-12-06
generated: scripts/gen_api.py
layout: pane
endpoint: POST /api/v1/ips/search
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

The body is JSON of type `IpGroupFilter`. `q` holds the query. Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`. reNgine refuses a body that has a field not listed here, with HTTP 422.

| Field | Type | Default | Limits | Description |
|---|---|---|---|---|
| `q` | string or null |  | At most 2,000 characters | The query, in the [ip addresses query language](../../reference/query/ips.md). An empty or null value returns every row in scope. |
| `ids` | array of string |  | At most 1,000 items | Only these row ids. |
| `exposure` | array of string |  | At most 4 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `asns` | array of integer |  | At most 100 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `countries` | array of string |  | At most 100 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `ports` | array of integer |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `services` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `cdn` | string | `any` | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `alive` | string | `any` | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `version` | integer | `0` | 0 to 6 | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sensitive` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `hosted` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `open` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sort` | string | `hosts` | At most 20 characters | Sort key: `ip`, `hosts`, `ports`, `assets`, `asn`, `country`. |
| `order` | string | `desc` | At most 4 characters | `asc` or `desc`. |
| `limit` | integer | `50` | 1 to 200 | Rows per page. |
| `offset` | integer | `0` | 0 to 100,000,000 | Rows to skip. |

## Response

The response is a `IpGroupPage`.

| Field | Type | Description |
|---|---|---|
| `items` | array of IpGroupRead | The rows. Each one is a `IpGroupRead`. |
| `total` | integer | How many rows match, up to the count cap. |
| `total_capped` | boolean | `true` when the count stopped at the cap. The real total is then this number or more. |
| `error` | QueryError or null | Set when reNgine cannot read the query. `items` is then empty. |

When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. `start` and `end` are the positions of the problem in the query. A body that is not valid returns HTTP 422.

### Row fields

Each row in `items` is a `IpGroupRead` with 18 fields.

| Field | Type |
|---|---|
| `ip` | string |
| `version` | integer |
| `targets` | array of string |
| `target_ids` | array of string (uuid) |
| `asn` | integer or null |
| `asn_org` | string or null |
| `country` | string or null |
| `prefix` | string or null |
| `is_cdn` | boolean |
| `cdn_name` | string or null |
| `is_alive` | boolean or null |
| `ptr_hostnames` | array of string |
| `ports` | array of PortRead |
| `host_count` | integer |
| `hosts` | array of string |
| `port_count` | integer |
| `has_sensitive` | boolean |
| `asset_count` | integer |

## Related operations

These operations start with the same path.

| Operation | Summary |
|---|---|
| `POST /api/v1/ips/search/counts` | IP address counts for several queries |
| `POST /api/v1/ips/search/groups` | IP addresses grouped by a field |
| `POST /api/v1/ips/search/leads` | Suggested IP address queries with counts |
| `POST /api/v1/ips/search/tabs` | Ip Search Tabs |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Request</b><span>POST</span></div>

/// tab | curl
```bash
# RENGINE=https://asm.example.com; jar holds the session
curl -b jar -X POST \
  "$RENGINE/api/v1/ips/search?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"q": "is:open not is:cdn", "limit": 50}'
```
///

/// tab | Python
```python
import httpx

with httpx.Client(base_url="https://asm.example.com") as client:
    client.post("/api/v1/auth/login",
                json={"username": user, "password": password})
    r = client.post("/api/v1/ips/search",
                    params={"project_id": project},
                    json={"q": "is:open not is:cdn", "limit": 50})
    page = r.json()
```
///

/// tab | MCP
```json
{
  "name": "query_assets",
  "arguments": {
    "target": "example.com",
    "dimension": "ips",
    "query": "is:open not is:cdn"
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
      "version": 4,
      "asn_org": "Example Hosting",
      "port_count": 3,
      "host_count": 2,
      "is_cdn": false
    }
  ],
  "total": 3,
  "total_capped": false,
  "error": null
}
```

</div>
</div>
