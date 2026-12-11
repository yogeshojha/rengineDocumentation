---
title: Search web assets
description: "`POST /api/v1/subdomains/search` searches web assets with a query. It returns the matching rows and their count. The Web assets table of the reNgine interface uses the same operation."
sources:
  - api/app/api/v1/subdomains.py
  - shared/definitions/asset_query.py
  - shared/services/surface_query/
revised: 2026-12-07
generated: scripts/gen_api.py
layout: pane
endpoint: POST /api/v1/subdomains/search
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_api.py` and it reads `data/openapi.json` and `data/query-schema.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Query parameters

These parameters go in the URL. They set the project, runs and targets that reNgine searches.

| Name | Type | Required | Description |
|---|---|---|---|
| `project_id` | string (uuid) | Yes | Project ID. |
| `scan_id` | string (uuid) or null | No | Scan ID. |
| `target_id` | array of string (uuid) or null | No | Only these targets. |
| `organization_id` | string (uuid) or null | No | Only targets of this organization. |
| `tag_id` | string (uuid) or null | No | Only targets with this tag. |

`project_id` limits the search to one project. `scan_id` limits it to one run. `target_id` limits it to one target and can be repeated for several targets. Any signed-in user can call this operation. A standard user searches only the projects it is a member of. A `project_id` or `scan_id` of another project answers 404.

## Request body

The body is JSON of type `SubdomainFilter`. `q` holds the query. Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`. reNgine refuses a body that has a field not listed here, with HTTP 422.

| Field | Type | Default | Limits | Description |
|---|---|---|---|---|
| `q` | string or null |  | At most 2,000 characters | The query, in the [web assets query language](../../reference/query/web-assets.md). An empty or null value returns every row in scope. |
| `ids` | array of string (uuid) |  | At most 1,000 items | Only these row ids. |
| `statuses` | array of string |  | At most 10 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `tech` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `services` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `cert` | array of string |  | At most 10 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `hygiene` | array of string |  | At most 40 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `posture` | array of string |  | At most 40 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sources` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `cdn` | string | `any` | At most 10 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `waf` | string | `any` | At most 20 characters | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `live` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `screenshot` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `issues` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `new` | boolean | `false` |  | Only rows that are new in the run. |
| `sort` | string | `name` | At most 20 characters | Sort key: `name`, `status`, `size`, `time`, `title`, `cert`, `discovered`, `ip`. |
| `order` | string | `asc` | At most 4 characters | `asc` or `desc`. |
| `limit` | integer | `50` | 1 to 200 | Rows per page. |
| `offset` | integer | `0` | 0 to 100,000,000 | Rows to skip. |

## Response

The response is a `SubdomainSearchResult`.

| Field | Type | Description |
|---|---|---|
| `items` | array of SubdomainRow | The rows. Each one is a `SubdomainRow`. |
| `total` | integer | How many rows match, up to the count cap. |
| `total_capped` | boolean | `true` when the count stopped at the cap. The real total is then this number or more. |
| `error` | QueryError or null | Set when reNgine cannot read the query. `items` is then empty. |

When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. `start` and `end` are the positions of the problem in the query. A body that is not valid returns HTTP 422.

### Row fields

Each row in `items` is a `SubdomainRow` with 53 fields.

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `scan_id` | string (uuid) |
| `target_id` | string (uuid) |
| `name` | string |
| `sources` | array of string |
| `resolved_ips` | array of string |
| `cname` | string or null |
| `is_active` | boolean |
| `is_wildcard` | boolean |
| `is_excluded` | boolean |
| `is_important` | boolean |
| `http_url` | string or null |
| `final_url` | string or null |
| `http_status` | integer or null |
| `page_title` | string or null |
| `content_type` | string or null |
| `content_length` | integer or null |
| `response_time` | number or null |
| `webserver` | string or null |
| `tech` | array of string |
| `is_cdn` | boolean |
| `cdn_name` | string or null |
| `waf` | string or null |
| `asn` | integer or null |
| `asn_org` | string or null |
| `favicon_hash` | string or null |
| `tls_not_after` | string (date-time) or null |
| `tls_expired` | boolean or null |
| `tls_self_signed` | boolean or null |
| `screenshot_path` | string or null |
| `hygiene_issues` | array of string |
| `hygiene_checked` | array of string |
| `posture_issues` | array of string |
| `posture_checked` | array of string |
| `ai_services` | array of string or null |
| `discovered_at` | string (date-time) |
| `target_value` | string or null |
| `ports` | array of integer |
| `endpoint_count` | integer |
| `title_count` | integer |
| `title_targets` | integer |
| `favicon_count` | integer |
| `favicon_targets` | integer |
| `render_hash` | string or null |
| `render_count` | integer |
| `render_targets` | integer |
| `vuln_count` | integer |
| `vuln_severity` | string or null |
| `vuln_severities` | object |
| `vuln_kev` | boolean |
| `exposure_score` | integer |
| `matched_in` | array of MatchEvidence |
| `cross_links` | array of CrossLink |

## Related operations

These operations start with the same path.

| Operation | Summary |
|---|---|
| `POST /api/v1/subdomains/search/counts` | Web asset counts for several queries |
| `POST /api/v1/subdomains/search/groups` | Web assets grouped by a field |
| `POST /api/v1/subdomains/search/leads` | Subdomain search leads |
| `POST /api/v1/subdomains/search/renders` | Subdomain search renders |
| `POST /api/v1/subdomains/search/tabs` | Subdomain search tabs |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Request</b><span>POST</span></div>

/// tab | curl
```bash
# RENGINE=https://asm.example.com; jar holds the session
curl -b jar -X POST \
  "$RENGINE/api/v1/subdomains/search?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"q": "tech:jenkins is:live", "limit": 50}'
```
///

/// tab | Python
```python
import httpx

with httpx.Client(base_url="https://asm.example.com") as client:
    client.post("/api/v1/auth/login",
                json={"username": user, "password": password})
    r = client.post("/api/v1/subdomains/search",
                    params={"project_id": project},
                    json={"q": "tech:jenkins is:live", "limit": 50})
    page = r.json()
```
///

/// tab | MCP
```json
{
  "name": "query_assets",
  "arguments": {
    "target": "example.com",
    "dimension": "web_assets",
    "query": "tech:jenkins is:live"
  }
}
```
///

<div class="rn-pane-label">response · 200, one row shown, fields abridged</div>

```json
{
  "items": [
    {
      "name": "ci.example.com",
      "http_status": 200,
      "page_title": "Dashboard [Jenkins]",
      "tech": [
        "Jenkins",
        "Jetty"
      ],
      "resolved_ips": [
        "203.0.113.10"
      ]
    }
  ],
  "total": 3,
  "total_capped": false,
  "error": null
}
```

</div>
</div>
