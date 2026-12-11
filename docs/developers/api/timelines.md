---
title: Read a timeline
description: The timeline routes return how the web assets, screenshots, services or findings of a target changed over its last runs. Each answer has one column per run and one row per asset.
summary: The timeline routes return how the web assets, screenshots, services or findings of a target changed over its last runs, with one column per run.
layout: pane
endpoint: POST /api/v1/subdomains/timeline
sources:
  - api/app/api/v1/subdomains.py
  - api/app/api/v1/ports.py
  - api/app/api/v1/vulnerabilities.py
  - api/app/services/timeline.py
  - api/app/services/render_timeline.py
  - api/app/services/service_timeline.py
  - api/app/services/finding_timeline.py
  - shared/definitions/timeline.py
  - shared/models/timeline.py
  - shared/models/asset_query.py
  - shared/services/asset_query/lead_cache.py
  - shared/services/scan_scope.py
revised: 2026-12-06
---
The same data is in the interface under [Timeline](../../pentesters/timeline.md). The routes read the census runs of the target. A census run is a full run, one that looks at the whole target. A flag marks each row that is new, gone, changed or keeps changing.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Read a timeline

The routes do not read focused rescans. The columns are the runs up to the run you choose, with the oldest first. The rows are the assets, and each row has one cell per run.

1. **Choose the run and the window.** Send `project_id` and `scan_id` in the query. The run you choose is the last column. `window` in the body sets how many runs to read, from 2 to 50. The interface offers 10, 25 and 50. <span class="rn-ref" data-tab="curl" data-mark="request">Shown in the pane</span>
2. **Filter the rows.** The body is the same as the search body of the dimension, as in [Search web assets](search-web-assets.md). `q` and the facets work as they do in a search. `flag` keeps only the rows with that flag. The services and findings routes also take `mode`, which sets the kind of row. <span class="rn-ref" data-tab="curl" data-mark="request">Shown in the pane</span>
3. **Check `error` first.** The route returns 200 with `error` set and no rows when the query has a syntax error, when too many findings match, or when the request times out. A search does the same. <span class="rn-ref" data-tab="curl" data-mark="response">Shown in the pane</span>
4. **Read the columns, then the rows.** `scans` has one column per run with its `observation`. `runs` is the number of census runs the target has, up to the run you are viewing. `counts` gives the number of rows for each flag. <span class="rn-ref" data-tab="curl" data-mark="response">Shown in the pane</span>

Four routes work this way.

| Route | Body | Rows | `mode` |
|---|---|---|---|
| `POST /api/v1/subdomains/timeline` | `TimelineFilter` | `items[]` of `TimelineRow`, one per web asset | |
| `POST /api/v1/subdomains/timeline/renders` | `RenderFilter` | `items[]` of `RenderRow`, one per web asset with its screenshots | |
| `POST /api/v1/ports/timeline` | `ServiceTimelineFilter` | `addresses[]` of `ServiceAddressRow`, or `ports[]` of `ServicePortRow` | `address` (default) or `port` |
| `POST /api/v1/vulnerabilities/timeline` | `FindingTimelineFilter` | `items[]` of `FindingLifespan` with `stats`, or `checks[]` of `CheckRow` with `check_stats` | `lifespans` (default) or `checks` |

All four routes take these parameters. The rest of the body is the search body of the dimension.

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | Project of the run |
| `scan_id` | query | UUID | Yes | | The run shown in the last column. A census run. |
| `window` | body | integer, 2 to 50 | No | `25` | How many runs to read, including the run you are viewing |
| `flag` | body | string or null | No | `null` | Keep only the rows with this flag. See [Flags](#flags). |
| `mode` | body | string | No | `address`, `lifespans` | For services and findings only. Sets the kind of row. |
| `sort`, `order` | body | string | No | `last_change`, `desc` | Sort key and direction. Findings default to `age`. |
| `limit`, `offset` | body | integer | No | `50`, `0` | Page size, 1 to 200, and offset, at most 100,000,000 |
| `q` and facets | body | | No | | The search body of the dimension, such as `{"q": "tech:nginx"}` |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Timeline</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="request">request · web assets</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/subdomains/timeline?project_id=$PROJECT&scan_id=$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"window": 10, "flag": "flapping", "q": "not is:cdn"}'
```

<div class="rn-pane-label" data-mark="response">response · 200</div>

```json
{
  "scans": [
    { "id": "1b3d…", "started_at": "2026-09-01T09:00:12Z", "status": "completed", "observation": "observed" },
    { "id": "4c7e…", "started_at": "2026-09-08T09:00:09Z", "status": "completed", "observation": "partial" },
    …
    { "id": "6f1d…", "started_at": "2026-11-03T09:00:21Z", "status": "completed", "observation": "observed" }
  ],
  "runs": 14,
  "items": [
    {
      "host": { "name": "staging.example.com", "http_status": 200, … },
      "cells": [
        { "state": "live", "status": 200, "changed": [] },
        { "state": "gone", "status": null, "changed": [] },
        { "state": "live", "status": 200, "changed": ["page_title"] },
        …
      ],
      "state": "live",
      "flags": ["changed", "flapping", "attribute"],
      "transitions": 4,
      "attribute_changes": 1,
      "first_seen_at": "2026-07-14T08:59:40Z",
      "last_change_scan_id": "6f1d…"
    }
  ],
  "total": 3,
  "counts": { "new": 12, "gone": 4, "changed": 19, "ephemeral": 2, "flapping": 3, "attribute": 7, "all": 1204 },
  "error": null
}
```

<div class="rn-pane-label">request · services by port</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/ports/timeline?project_id=$PROJECT&scan_id=$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"window": 25, "mode": "port", "flag": "spread"}'
```

<div class="rn-pane-label">request · findings by check</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/vulnerabilities/timeline?project_id=$PROJECT&scan_id=$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"window": 25, "mode": "checks", "q": "severity:[critical,high]"}'
```

<div class="rn-pane-label">response · 422 focused run</div>

```json
{
  "detail": [
    {
      "loc": ["query", "scan_id"],
      "msg": "Timeline reads census runs. This run is focused.",
      "type": "value_error"
    }
  ]
}
```
///

/// tab | Python
<div class="rn-pane-label">findings that came back</div>

```python
# client: httpx.Client signed in, see Authentication
params = {"project_id": PROJECT, "scan_id": SCAN}
r = client.post("/vulnerabilities/timeline", params=params, json={
    "window": 25, "mode": "lifespans", "flag": "regressed",
})
r.raise_for_status()
page = r.json()

if page["error"]:
    raise RuntimeError(page["error"]["message"], page["error"]["hint"])

columns = page["scans"]
print(len(columns), "of", page["runs"], "runs read")
for life in page["items"]:
    f = life["finding"]
    print(f["severity"], f["template_name"], f["host"],
          "regressed", life["regressions"], "times,",
          "open since", life["open_since"])
```
///

</div>
</div>

## Columns { #which-runs-make-the-columns }

Each column is a census run of the target. A run counts as a census run for the timeline when all of these are true:

- Its scope is `full`.
- It is in the same project.
- It reached a final status.
- It ran at least one stage.
- It started no later than the run you chose.

The run you are viewing is always the last column, even while it is still running. reNgine sorts the runs by start time and keeps the newest ones, up to `window`. `runs` counts every census run that meets the conditions. When `runs` is larger than the number of `scans`, older runs did not fit in the window.

Each column has an `observation`. It says how completely that run observed the dimension. reNgine works it out from the observing stages of the dimension. These are the covering stages of the dimension, listed in [Which stages fill each table](../../pentesters/attack-surface.md#stages-that-produce-each-dimension), and the stages that always run and produce its rows. The screenshots route also reads the `screenshot` stage. The services route reads only the `port_scan` stage.

| `observation` | Meaning |
|---|---|
| `observed` | Every observing stage ended with `success`. A missing row means the asset was gone. |
| `partial` | Every observing stage of the run ended with `success` or `partial`, and at least one ended with `partial`. A missing row is `unconfirmed`. |
| `unobserved` | No observing stage ran, or a required stage is missing from the run, or an observing stage ended with another status. The required stages are the observing stages that always run for web assets, plus `screenshot` for screenshots, and `port_scan` for services. On the web assets and screenshots routes, a run in which no covering stage of web assets ran and that wrote no web asset row is also `unobserved`. Every cell is `unobserved`. |

The interface shows a different label for `partial` on each route. For screenshots it is **Some screenshots missing**, for services **Port scan partial**, and for findings **Vulnerability scan incomplete**.

## Cell states

Each row has one cell per column, and each cell has a `state`. [What a web asset cell means](../../pentesters/timeline.md#web-asset-states) shows how the interface draws each `state`.

| Route | `state` values |
|---|---|
| Web assets | `live`, `redirect`, `client_error`, `server_error`, `no_http`, `unresolved`, `gone`, `unconfirmed`, `unobserved`, `unseen` |
| Screenshots | `first`, `changed`, `same`, `not_captured`, `no_http`, `gone`, `unconfirmed`, `unobserved`, `unseen` |
| Services, `address` mode | `same`, `opened`, `closed`, `both`, `first`, `gone`, `unconfirmed`, `unobserved`, `unseen`. Each lane cell is `open`, `closed`, `unconfirmed`, `unobserved` or `unseen`. |
| Services, `port` mode | `same`, `unconfirmed` or `unobserved`, with `count`, `delta`, `added`, `removed` and `more` per cell |
| Findings, `lifespans` mode | `open`, `regressed`, `fixed`, `not_tested`, `unobserved`, `unseen` |
| Findings, `checks` mode | `tested`, `not_tested`, `not_in_library`, `unobserved` |

`unseen` means the run happened before the asset was first seen. `gone` means the run looked for the asset and did not find it. `unconfirmed` means the run could have missed it. A web asset cell also has the HTTP `status` and the list of `changed` attributes. The attributes are `page_title`, `final_url`, `resolved_ips`, `cname`, `webserver`, `waf`, `cdn_name` and `tls_expired`. A screenshot cell has the image `path` and the `distance` from the previous screenshot.

## Flags

A flag is a short summary of what happened to a row over the window. Send one in `flag` to keep only the rows with that flag. `counts` returns the number of rows for every flag, and also `all`. The table lists the flags of each route, with the label and the help text that the interface shows.

| Route and `mode` | `flag` | Label | Meaning |
|---|---|---|---|
| Web assets | `new` | New in this scan | First seen in this scan. |
| | `gone` | Gone | Absent from this scan after an earlier sighting. |
| | `changed` | Changed | At least one transition in the window. |
| | `ephemeral` | Ephemeral | Appeared and gone inside the window. |
| | `flapping` | Flapping | Three or more state transitions in the window. |
| | `attribute` | Attribute changed | Title, address, redirect, CNAME, server, WAF, CDN or certificate changed with the state unchanged. |
| Screenshots | `new` | First screenshot | The first screenshot of this web asset was taken in this scan. |
| | `changed` | Changed | The page looked different in at least one run of the window. |
| | `flapping` | Keeps changing | The page looked different three or more times in the window. |
| | `expired` | Image removed | Retention removed an older image in the window. |
| | `not_captured` | No screenshot | Answered HTTP in this scan with no screenshot taken. |
| Services, `address` | `opened` | Ports opened | A port opened on the address inside the window. |
| | `closed` | Ports closed | A port closed on the address inside the window. |
| | `new` | New address | The address answered on a port for the first time in this scan. |
| | `gone` | Gone | No port answers on the address in this scan. |
| | `software` | Software changed | A service on the address reported different software. |
| | `flapping` | Keeps changing | One port opened and closed three or more times in the window. |
| Services, `port` | `spread` | Spread | The port opened on more addresses inside the window. |
| | `shrank` | Shrank | The port closed on some addresses inside the window. |
| | `new` | New on target | The port answered on this target for the first time in this scan. |
| | `gone` | Gone | No address answers on the port in this scan. |
| Findings, `lifespans` | `regressed` | Regressed | Came back after a run that found it fixed. |
| | `new` | New in this scan | First seen in this scan. |
| | `open` | Open | Found in this scan, or absent with the check untested since. |
| | `fixed` | Fixed | A later run tested for it and found nothing. |
| | `set_aside` | Set aside | Reviewed as a false positive or an accepted risk. |
| Findings, `checks` | `spread` | Spread | The check matches more web assets than in the first run of the window that found it. |
| | `shrank` | Shrank | The check matches fewer web assets than in the first run of the window that found it. |
| | `cleared` | Cleared | No web asset carries the finding in this scan. |
| | `library_new` | New to the library | The library gained the check inside the window. |

In `lifespans` mode each finding belongs to exactly one group. `flag` selects a group, and `counts` has one entry per group. `total` is the count for the flag you sent, or `all` when you sent no flag. [When a finding counts as fixed](../../pentesters/timeline.md#fixed) explains the `fixed` and `regressed` groups.

## Rows

Each route returns its own kind of row. The table lists the fields of each row, apart from `cells` and `flags`.

| Row | Fields |
|---|---|
| `TimelineRow` | `host` (a web asset as the search returns it), the current `state`, `transitions`, `attribute_changes`, `first_seen_at`, `last_change_scan_id` |
| `RenderRow` | `host`, `changes`, `first_capture_at`, `last_change_scan_id` |
| `ServiceAddressRow` | `ip`, `hosts` and `host_count`, `asn_org`, `country`, `is_cdn`, `lanes[]` with one `ServiceLane` per port (`port`, `protocol`, `service_name`, `service_class`, `product`, `version`, `open_now`, `cells`, `first_seen_at`, `opened_scan_id`, `closed_scan_id`, `events`, `software_changes`), `open_now`, `changes`, `first_seen_at`, `last_change_scan_id`. An address cell lists the ports that were `opened` or `closed` in that run, and the ports with changed `software`. |
| `ServicePortRow` | `port`, `protocol`, `service_name`, `product`, `now`, `peak`, `first_seen_at`, `last_change_scan_id`. A port cell lists up to 8 `added` and 8 `removed` addresses and counts the rest in `more`. |
| `FindingLifespan` | `finding` (as the vulnerabilities search returns it), `group`, `state`, `segments[]` of `state`, `start`, `end` and `days`, `first_seen_at`, `open_since`, `open_days`, `fixed_at`, `fixed_scan_id`, `regressions`, `returned_at`, `returned_scan_id`, `not_tested_runs`, `tested_runs`, `is_new`, `triage_state`, `last_change_scan_id` |
| `CheckRow` | `template_id`, `template_name`, `severity`, `is_kev`, `hosts_now`, `peak`, `library_scan_id`, `first_seen_at`, `last_change_scan_id`. A check cell has the counts `hosts` and `delta` and lists up to 8 `added` and 8 `removed` hosts. |

The findings route also returns totals. In `lifespans` mode it returns `stats`, with `open_now`, `open_delta`, `untested`, `regressed`, `fixed`, `fixed_median_days`, `oldest_open_days`, `oldest_open_name` and `oldest_open_severity`. `stats` also has `runs[]`, with one `RunPoint` per column. A `RunPoint` has `open` per severity, `fixed`, `regressed`, `tested_checks` and `tested_origins`. In `checks` mode the route returns `check_stats`, with `checks`, `tested_checks`, `spread`, `shrank`, `cleared` and `library_new`.

## Limits

| Limit | Value |
|---|---|
| Runs in a window | 2 to 50, default 25 |
| Rows per page | 1 to 200, default 50 |
| Findings read before the route asks for a narrower query | 5,000 |
| Addresses listed on a port cell, hosts listed on a check cell | 8 each, the rest in `more` |
| Transitions that make a row `flapping` | 3 |
| How long reNgine keeps the answer for a finished run | 600 seconds |

## Errors

When there is a problem with the query, the route returns 200 with `error` set and no rows, as a search does. When the route refuses the request, it returns an error status and a `detail`. For a 422, `detail` is a list in the format of a request validation error.

| Status | `detail` or `error` | What to do |
|---|---|---|
| 200 | `error.message` `Too many findings for the Timeline.`, `hint` `Narrow the query.` | More than 5,000 findings matched over the window. Send a narrower `q` or facets. |
| 200 | `error.message` `The Timeline timed out.`, `hint` `Choose a smaller window.` | The database stopped the query because it took too long. Send a smaller `window`. |
| 200 | `error` with `start` and `end` | The query has a syntax error. See [Query errors](errors.md#query-errors). |
| 404 | `Scan not found.` | `scan_id` is not a run of `project_id`. |
| 422 | `[{"loc": ["query", "scan_id"], "msg": "Timeline reads census runs. This run is focused.", "type": "value_error"}]` | The run is a focused rescan. Send its parent run, or another full run. |
| 422 | Validation list | `window` is outside 2 to 50, the route does not know the `flag` or `mode`, or a body field is not part of the search body. `loc` gives the field. |

## Where to go next

- [Compare two runs](compare-runs.md): the changes between two runs, and a check that the two runs can be compared.
- [Search vulnerabilities](search-vulnerabilities.md): the body that the findings route takes, and the finding rows inside a lifespan.
- [Errors, limits and counts](errors.md#query-errors): the `error` object that a timeline returns when a query has a syntax error.
