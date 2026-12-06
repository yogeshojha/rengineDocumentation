---
title: Export results
description: POST /api/v1/exports writes the results of a run, a target or a project to a CSV, JSON or plain text file. A worker writes the file in the background. A file has up to 50,000 rows and is kept for 30 days.
layout: pane
endpoint: POST /api/v1/exports
sources:
  - api/app/api/v1/exports.py
  - api/app/services/export.py
  - worker/app/tasks/export.py
  - shared/definitions/exports.py
  - shared/definitions/surface.py
  - shared/models/export.py
  - shared/services/asset_export/runner.py
  - shared/services/asset_export/columns.py
  - shared/services/asset_export/writer.py
  - shared/services/surface_query/__init__.py
  - shared/services/asset_query/parser.py
  - api/app/core/validation_errors.py
  - shared/utils/text.py
  - shared/definitions/access_keys.py
  - shared/definitions/features.py
  - api/app/api/result_gates.py
  - shared/services/secret_values.py
revised: 2026-12-06
---

reNgine selects the rows of an export with the same filter a search uses. The interface makes the same exports, as [Reports and exports](../../pentesters/reports.md#export-table-rows) shows. A Read [access key](authentication.md#access-keys) can create, read and download exports. Rerun and delete need Read and write. Every export route needs the **Reporting** feature. See [Features](../../pentesters/users.md#features). Without it, the answer is 403 with `Reporting is not granted to this account.` reNgine judges an access key by the features of its owner.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Export results

An export takes an optional search filter such as `is:live`, written in the [query language](../../reference/query/index.md).

1. Send the dimension, the scope and the search filter to `POST /api/v1/exports`. A dimension is one kind of result, such as web assets. The response is 202, and the export has the status `queued`. <span class="rn-ref" data-tab="curl" data-mark="create">Shown in the pane</span>
2. Call `GET /api/v1/exports/{export_id}` every few seconds. It returns `status`, `progress` from 0 to 100 and the current `step`. <span class="rn-ref" data-tab="curl" data-mark="poll">Shown in the pane</span>
3. When `status` is `completed`, `GET /api/v1/exports/{export_id}/download` returns the file. The file name is in `Content-Disposition`. <span class="rn-ref" data-tab="curl" data-mark="download">Shown in the pane</span>

This table lists the fields of the create request:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | Project |
| `dimension` | body | string, at most 32 characters | Yes | | `web_assets`, `endpoints`, `services`, `ips`, `vulnerabilities`, `software` or `secrets`. `bundle` writes every dimension into one ZIP archive. |
| `scan_id` | body | UUID or null | No | `null` | Export the rows of one run |
| `target_id` | body | UUID or null | No | `null` | Export the latest run of one target that covered the dimension. reNgine ignores it when `scan_id` is set. |
| `export_format` | body | string, at most 16 characters | No | `csv` | `csv`, `json` or `txt` |
| `filters` | body | object | No | `{}` | The search body of the dimension, such as `{"q": "is:live"}`. reNgine ignores it for `bundle`. |
| `include_evidence` | body | boolean | No | `false` | For `vulnerabilities`, adds the `curl_command`, `request` and `response` columns |

The API refuses a request with any other field with 422.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Export</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="create">request · create</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/exports?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"dimension": "web_assets",
       "scan_id": "'"$SCAN"'",
       "export_format": "csv",
       "filters": {"q": "is:live"}}'
```

<div class="rn-pane-label">response · 202</div>

```json
{
  "id": "e5f7a9b1-3c4d-4e6f-8a0b-2c4d6e8f0a1b",
  "dimension": "web_assets",
  "scope": "scan",
  "subject": "example.com",
  "query": "is:live",
  "export_format": "csv",
  "status": "queued",
  "progress": 0,
  "step": "",
  "filename": null,
  "row_count": 0,
  "total_rows": 0,
  "capped": false,
  "expires_at": null,
  …
}
```

<div class="rn-pane-label" data-mark="poll">request · poll</div>

```bash
curl -b jar "$RENGINE/api/v1/exports/$EXPORT?project_id=$PROJECT"
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "status": "completed",
  "progress": 100,
  "step": "Ready",
  "filename": "web-assets-example-com.csv",
  "bytes_written": 5821,
  "row_count": 31,
  "total_rows": 31,
  "capped": false,
  "expires_at": "2026-11-02T10:58:13.402917Z",
  …
}
```

<div class="rn-pane-label" data-mark="download">request · download</div>

```bash
curl -b jar -OJ \
  "$RENGINE/api/v1/exports/$EXPORT/download?project_id=$PROJECT"
```
///

/// tab | Python
<div class="rn-pane-label">create, poll, download</div>

```python
# client: httpx.Client signed in, see Authentication
import time

params = {"project_id": PROJECT}
r = client.post("/exports", params=params, json={
    "dimension": "vulnerabilities",
    "target_id": TARGET,
    "export_format": "json",
    "filters": {"q": "severity:[critical,high]"},
    "include_evidence": True,
})
r.raise_for_status()
export = r.json()

while export["status"] in ("queued", "running"):
    time.sleep(5)
    export = client.get(f"/exports/{export['id']}", params=params).json()

if export["status"] != "completed":
    raise RuntimeError(export["error"])

file = client.get(f"/exports/{export['id']}/download", params=params)
with open(export["filename"], "wb") as out:
    out.write(file.content)
print(export["row_count"], "rows", "capped" if export["capped"] else "")
```
///

</div>
</div>

## Scope { #scope }

The scope decides which runs the rows come from. reNgine works out the scope when the export runs, not when it is created. A covering run is a run that scanned the dimension. The latest covering run is the same one that [Your attack surface](../../pentesters/attack-surface.md#project-scope) shows on a project page.

| Request has | `scope` | Rows |
|---|---|---|
| `scan_id` | `scan` | The rows of that run |
| `target_id` | `target` | The latest run of the target that covered the dimension |
| Neither | `project` | The latest covering run of every target in the project |

For a `bundle` with `target_id` or no scope, reNgine uses the latest covering run of each dimension separately.

## Copy results into your own database { #pull-results-into-your-own-store }

To keep a copy of the results in another database, export the latest rows of the project once. Each later pull asks only for the rows reNgine recorded since the last pull. The `q` filters below use the [query language](../../reference/query/index.md), so they also work in `POST /api/v1/<dimension>/search`.

This table shows the request for each kind of pull:

| Pull | Request |
|---|---|
| The first pull | `POST /api/v1/exports` for each dimension with neither `scan_id` nor `target_id`. It returns the latest covering run of every target. |
| Changes since the last pull | The same export with `"filters": {"q": "seen:<7d"}`, where `7d` is the time since the last pull. `seen` is when reNgine recorded the row. It works on every dimension. [Dates](../../reference/query/index.md#dates) lists the units. |
| Only new rows | Add `is:new` to `q`. It keeps the rows that no earlier run of the target recorded. See [New rows](errors.md#new-rows). |
| The runs to read | `GET /api/v1/scans?project_id=<project>&latest=true&started_from=<date-time>`. It returns the newest run of each target that started at or after that time. |
| Findings and other events | `GET /api/v1/whats-new?project_id=<project>&since=<date-time>`. It returns the critical and high findings and the other feed events since that time. See [Compare runs and What's new](../../pentesters/compare-runs.md#http-api-and-mcp). |

To match the rows of two pulls, use the identity key of the dimension. [How data is stored](../data-model.md#result-tables) lists the key for each dimension. The `is_new` column of `endpoints`, `services` and `vulnerabilities` has the same flag as `is:new`. A pull of more than 50,000 rows is cut at 50,000. To get every row, split the pull by `target_id` or use a shorter time window.

## File formats { #formats }

| `export_format` | Content | Media type |
|---|---|---|
| `csv` | UTF-8 with a byte order mark and a header row. reNgine joins lists with `; `, writes booleans as `true` or `false` and writes objects as JSON. When a cell starts with `=`, `+`, `-`, `@`, a tab or a carriage return, reNgine puts `'` in front of it. | `text/csv` |
| `json` | An array with one object per row. The keys are the column names. | `application/json` |
| `txt` | One value per line. Empty values are left out. | `text/plain` |
| `bundle` with any format | A ZIP archive with one file per dimension, named `{dimension}.{csv,json,txt}` | `application/zip` |

A `txt` file has one value for each row.

| Dimension | Value |
|---|---|
| `web_assets` | `name` |
| `endpoints` | `url` |
| `services` | `ip` and `port` as `host:port` |
| `ips` | `ip` |
| `vulnerabilities` | `matched_at` |
| `software` | `cve` |
| `secrets` | `value` |

The file name is the dimension label followed by the subject, in lowercase with hyphens, such as `web-assets-example-com.csv` and `all-dimensions-acme.zip`. For a run or target scope, the subject is the target value. For a project scope, the subject is the project name.

When the account that created the export does not hold **Secret values**, reNgine writes `••••••••` in place of each secret `value`, and in place of the secret values in `curl_command`, `request` and `response`. A rerun keeps the account that created the export.

## Columns

CSV and JSON files have these columns, in this order:

| Dimension | Columns |
|---|---|
| `web_assets` | `name`, `http_status`, `page_title`, `http_url`, `tech`, `webserver`, `resolved_ips`, `cname`, `is_cdn`, `cdn_name`, `waf`, `asn_org`, `ports`, `tls_expired` |
| `endpoints` | `url`, `host`, `path`, `status_code`, `content_type`, `content_length`, `title`, `methods`, `param_count`, `endpoint_class`, `interest`, `primary_source`, `is_probed`, `is_new` |
| `services` | `ip`, `port`, `protocol`, `service_name`, `service_class`, `product`, `version`, `is_http`, `tls`, `status_code`, `title`, `url`, `hosts`, `asn_org`, `country`, `is_cdn`, `is_sensitive`, `source`, `is_new` |
| `ips` | `ip`, `version`, `asn`, `asn_org`, `country`, `prefix`, `is_cdn`, `cdn_name`, `is_alive`, `ports`, `port_count`, `host_count`, `hosts`, `has_sensitive` |
| `vulnerabilities` | `fingerprint`, `template_id`, `template_name`, `severity`, `scanner`, `matched_at`, `host`, `ip`, `port`, `cve_ids`, `cvss_score`, `epss_score`, `is_kev`, `state`, `is_new`, `tags`. With `include_evidence`: `curl_command`, `request`, `response`. |
| `software` | `cve`, `name`, `version`, `product`, `vendor`, `cpe`, `severity`, `cvss_score`, `epss_score`, `is_kev`, `exploit_score`, `evidence`, `confidence`, `caveats`, `version_source`, `host`, `ip`, `port`, `url` |
| `secrets` | `value`, `kind`, `group`, `vendor`, `state`, `subject`, `host`, `url`, `source`, `sightings`, `hosts`, `is_secret` |

The query reference page of each dimension lists the same columns. See [Query language](../../reference/query/index.md).

## Limits

| Limit | Value |
|---|---|
| Rows per file | 50,000, in the sort order of the search for that dimension |
| Exports queued or running per project | 3 |
| Statement time | 600 seconds |
| How long the file is kept | 30 days after the export completes |
| Exports returned by `GET /api/v1/exports` | 100, newest first |

`capped` is `true` when more than 50,000 rows matched, and the file then has only the first 50,000. A narrower filter or scope returns the rest. `total_rows` counts the matching rows up to 50,001. In a `bundle`, `row_count` and `total_rows` are the totals of all dimensions. `capped` is `true` when any dimension was capped.

## Statuses

An export is finished when its status is no longer `queued` or `running`.

| `status` | Meaning |
|---|---|
| `queued` | The export was created and is waiting for the worker |
| `running` | reNgine is writing the file. `progress` and `step` show how far it is, such as `Reading 31 rows` and `Wrote 1000 rows`. |
| `completed` | The file is ready. `step` is `Ready`. `expires_at` is 30 days after completion. |
| `failed` | `error` has one of three messages. `The export did not finish. Run it again.` is the general one. `The export stopped without finishing. Run it again.` is for an export that is still queued or running an hour after creation. `Export not queued. Check that the redis and worker services are running.` is for a create or rerun that could not send the export to the worker. |
| `expired` | reNgine removed the file after 30 days. It keeps the settings of the export, and a rerun writes the file again. |

reNgine checks the `filters` object when you create the export. The check refuses a filter that the search body of the dimension does not accept, a `q` that does not compile and a filter key or value that holds a NUL byte. If the check fails, the response is 422, as the [Errors](#errors) section shows, and reNgine creates no export. A failed export also sends the notification **Export failed**, through the channels in [Notifications](../../pentesters/notifications.md).

## Other operations

These operations list, rerun and delete exports:

| Operation | What it does |
|---|---|
| `GET /api/v1/exports` | Lists the exports of the project, newest first. Add `scan_id` or `target_id` to shorten the list. |
| `GET /api/v1/exports/{export_id}` | Returns one export |
| `GET /api/v1/exports/{export_id}/download` | Returns the file of a completed export |
| `POST /api/v1/exports/{export_id}/rerun` | Creates a new export with the same settings and returns 202. It works on an expired or failed export. |
| `DELETE /api/v1/exports/{export_id}` | Deletes the export and its file, and returns 204 |

Each operation needs `project_id` in the query.

## Response

The create, read and rerun operations return an `ExportRead` object with these fields:

| Field | Type | Description |
|---|---|---|
| `id` | UUID | Export identifier |
| `project_id` | UUID | Project |
| `dimension` | string | Dimension, or `bundle` |
| `scope` | string | `scan`, `target` or `project` |
| `scan_id`, `target_id` | UUID or null | The scope sent in the request |
| `subject` | string | Target value or project name |
| `query` | string | The `q` of the filters |
| `export_format` | string | `csv`, `json` or `txt` |
| `include_evidence` | boolean | Whether the file has the evidence columns |
| `status` | string | See [Statuses](#statuses) |
| `progress` | integer | 0 to 100 |
| `step` | string | The current step |
| `error` | string or null | The failure message |
| `filename` | string or null | The file name, once the export is completed |
| `bytes_written` | integer | File size |
| `row_count` | integer | Rows written |
| `total_rows` | integer | Rows that matched, counted up to 50,001 |
| `capped` | boolean | `true` when more than 50,000 rows matched |
| `created_at`, `completed_at` | date-time | When the export was created and when it ended |
| `duration_seconds` | number or null | How long the export ran |
| `expires_at` | date-time or null | When reNgine removes the file |

## Errors

| Status | `detail` | What to do |
|---|---|---|
| 400 | `'{dimension}' cannot be exported.` | Send a listed dimension or `bundle`. |
| 400 | `'{format}' is not an export format.` | Send `csv`, `json` or `txt`. |
| 403 | `Reporting is not granted to this account.` | Ask an administrator to grant **Reporting**. |
| 403 | `Secret values are masked for this account.` | The account does not hold **Secret values**, and the file of a `secrets` or `bundle` export, or of a `vulnerabilities` export with `include_evidence`, is not masked. That is a file written for an account that holds **Secret values**, or an export that is not `completed` yet. Create the export again with this account, and download it when it is `completed`. |
| 404 | `Scan not found.` | Send a run that belongs to the project. |
| 404 | `Target not found.` | Send a target that belongs to the project. |
| 404 | `Export not found.` | Send an export that belongs to the project. |
| 404 | `The export has no file. Run it again.` | Wait for `completed`, or rerun an expired or failed export. |
| 409 | `{n} exports are running. Wait for one to finish.` | Wait for an export to complete. |
| 422 | `msg` `Export filter {field} is not valid.`, `loc` `["body", "filters"]` | Send a `filters` object that the search body of the dimension accepts. `{field}` is the field that was refused, such as `limit` or `statuses.0`. For a `q` that does not compile, `{field}` is `q`. For a NUL byte, it is the key that holds it. |
| 422 | Validation list | Send only the fields listed above. |

For a refused filter, `detail` is a validation list:

```json
{
  "detail": [
    { "loc": ["body", "filters"], "msg": "Export filter limit is not valid.", "type": "value_error" }
  ]
}
```

A `bundle` export ignores `filters` and never returns this error. [Validation errors](errors.md#validation-errors) explains the format.

## Where to go next

- [Search web assets](search-web-assets.md): returns rows page by page.
- [Count several queries at once](search-counts.md): counts the rows a filter matches.
- [Errors, limits and counts](errors.md): the validation list and the export limit in the list of operation limits.
