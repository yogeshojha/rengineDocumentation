---
title: Search vulnerabilities
description: "`POST /api/v1/vulnerabilities/search` searches findings with a query. It returns the matching rows and their count. The Vulnerabilities table of the reNgine interface uses the same operation."
sources:
  - api/app/api/v1/vulnerabilities.py
  - shared/definitions/asset_query.py
  - shared/services/surface_query/
revised: 2026-12-07
generated: scripts/gen_api.py
layout: pane
endpoint: POST /api/v1/vulnerabilities/search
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

The body is JSON of type `VulnerabilityFilter`. `q` holds the query. Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`. reNgine refuses a body that has a field not listed here, with HTTP 422.

| Field | Type | Default | Limits | Description |
|---|---|---|---|---|
| `q` | string or null |  | At most 2,000 characters | The query, in the [vulnerabilities query language](../../reference/query/vulnerabilities.md). An empty or null value returns every row in scope. |
| `ids` | array of string (uuid) |  | At most 1,000 items | Only these row ids. |
| `severities` | array of string |  | At most 8 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `states` | array of string |  | At most 8 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `protocols` | array of string |  | At most 12 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `templates` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `tags` | array of string |  | At most 100 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `hosts` | array of string |  | At most 200 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `scanners` | array of string |  | At most 8 items | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `kev` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `cve` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `new` | boolean | `false` |  | Only rows that are new in the run. |
| `corroborated` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `proven` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `include_info` | boolean | `true` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `include_suppressed` | boolean | `false` |  | A filter that the interface sets from its controls. reNgine applies it together with `q`. |
| `sort` | string | `risk` | At most 20 characters | Sort key: `risk`, `severity`, `name`, `template`, `host`, `seen`, `cvss`, `epss`, `exploit`, `type`. |
| `order` | string | `desc` | At most 4 characters | `asc` or `desc`. |
| `limit` | integer | `50` | 1 to 200 | Rows per page. |
| `offset` | integer | `0` | 0 to 100,000,000 | Rows to skip. |

## Response

The response is a `VulnerabilityPage`.

| Field | Type | Description |
|---|---|---|
| `items` | array of VulnerabilityRead | The rows. Each one is a `VulnerabilityRead`. |
| `total` | integer | How many rows match, up to the count cap. |
| `total_capped` | boolean | `true` when the count stopped at the cap. The real total is then this number or more. |
| `error` | QueryError or null | Set when reNgine cannot read the query. `items` is then empty. |

When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. `start` and `end` are the positions of the problem in the query. A body that is not valid returns HTTP 422.

### Row fields

Each row in `items` is a `VulnerabilityRead` with 65 fields.

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `scan_id` | string (uuid) |
| `target_id` | string (uuid) |
| `target_value` | string or null |
| `fingerprint` | string |
| `scanner` | string |
| `template_id` | string |
| `template_name` | string |
| `template_path` | string or null |
| `template_url` | string or null |
| `severity` | string |
| `protocol` | string |
| `matcher_name` | string or null |
| `extractor_name` | string or null |
| `extracted_results` | array of string |
| `description` | string or null |
| `impact` | string or null |
| `remediation` | string or null |
| `references` | array of string |
| `tags` | array of string |
| `authors` | array of string |
| `cve_ids` | array of string |
| `cwe_ids` | array of string |
| `cvss_metrics` | string or null |
| `cvss_score` | number or null |
| `epss_score` | number or null |
| `epss_percentile` | number or null |
| `cpe` | string or null |
| `is_kev` | boolean |
| `exploit_score` | integer |
| `intel_kinds` | array of string |
| `kev_ransomware` | boolean |
| `kev_due_date` | string (date) or null |
| `poc_count` | integer or null |
| `template_available` | boolean or null |
| `hackerone_reports` | integer or null |
| `matched_at` | string |
| `host` | string or null |
| `ip` | string or null |
| `port` | integer or null |
| `scheme` | string or null |
| `url` | string or null |
| `path` | string or null |
| `curl_command` | string or null |
| `request` | string or null |
| `response` | string or null |
| `interaction` | object |
| `observed_at` | string (date-time) or null |
| `discovered_at` | string (date-time) |
| `state` | string |
| `reason` | string or null |
| `reason_at` | string (date-time) or null |
| `reason_by` | string or null |
| `is_new` | boolean |
| `host_count` | integer |
| `sets` | array of string |
| `corroborated_by` | array of Corroboration |
| `colocated` | integer |
| `evidence` | string |
| `replayed_from_id` | string (uuid) or null |
| `replays` | integer |
| `asset` | AssetContext or null |
| `host_findings` | object |
| `tickets` | array of TicketRef |
| `values_masked` | boolean |

## Related operations

These operations start with the same path.

| Operation | Summary |
|---|---|
| `POST /api/v1/vulnerabilities/search/counts` | Finding counts for several queries |
| `POST /api/v1/vulnerabilities/search/groups` | Findings grouped by a field |
| `POST /api/v1/vulnerabilities/search/issues` | Findings grouped into issues by check |
| `POST /api/v1/vulnerabilities/search/leads` | Vulnerability leads |
| `POST /api/v1/vulnerabilities/search/tabs` | Vulnerability tabs |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Request</b><span>POST</span></div>

/// tab | curl
```bash
# RENGINE=https://asm.example.com; jar holds the session
curl -b jar -X POST \
  "$RENGINE/api/v1/vulnerabilities/search?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"q": "severity:critical or is:kev", "limit": 50}'
```
///

/// tab | Python
```python
import httpx

with httpx.Client(base_url="https://asm.example.com") as client:
    client.post("/api/v1/auth/login",
                json={"username": user, "password": password})
    r = client.post("/api/v1/vulnerabilities/search",
                    params={"project_id": project},
                    json={"q": "severity:critical or is:kev", "limit": 50})
    page = r.json()
```
///

/// tab | MCP
```json
{
  "name": "query_assets",
  "arguments": {
    "target": "example.com",
    "dimension": "vulnerabilities",
    "query": "severity:critical or is:kev"
  }
}
```
///

<div class="rn-pane-label">response · 200, one row shown, fields abridged</div>

```json
{
  "items": [
    {
      "template_id": "CVE-2024-23897",
      "severity": "critical",
      "host": "ci.example.com",
      "is_kev": true,
      "cve_ids": [
        "CVE-2024-23897"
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
