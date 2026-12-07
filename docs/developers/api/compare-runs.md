---
title: Compare two runs
description: GET /api/v1/scans/compare reports what changed on a target between two runs, such as new web assets, closed services or new findings. The response has a verdict on whether the two runs can be compared fairly.
layout: pane
endpoint: GET /api/v1/scans/compare
sources:
  - api/app/api/v1/scans.py
  - api/app/services/scan_compare.py
  - shared/definitions/compare.py
  - shared/models/compare.py
  - shared/definitions/surface.py
  - shared/services/scan_scope.py
  - shared/enums/scan.py
  - api/app/core/validation_errors.py
  - api/app/api/result_gates.py
revised: 2026-12-07
---

Only the later run is required, and reNgine picks the earlier run when none is sent. [Compare runs and What's new](../../pentesters/compare-runs.md) shows the same comparison in the interface.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Compare two runs

Pick the later run from the run list, as [Follow a scan](get-scan.md#list-runs) shows. It can also be one of the runs that a [schedule](../../pentesters/schedules.md#scheduled-runs) started.

1. **List the comparable runs.** `GET /api/v1/scans/{id}/comparable` returns up to 40 other runs of the same target, newest first. Each run has `comparable` and a `reason`. <span class="rn-ref" data-tab="curl" data-mark="comparable">Shown in the pane</span>
2. **Compare.** Call `GET /api/v1/scans/compare` with `current` set to the later run. Without `baseline`, reNgine uses the newest finished run of the same target and scope that started before `current` and ran at least one stage. <span class="rn-ref" data-tab="curl" data-mark="compare">Shown in the pane</span>
3. **Check `comparability`.** `like_for_like` means both runs finished, scanned the same dimensions and ran with the same settings. Any other value says what is different between the runs, and `suggestion` has an earlier run that can be compared fairly.
4. **Read the changed rows.** `GET /api/v1/scans/compare/rows` returns the changed rows of one dimension, sorted by rank. <span class="rn-ref" data-tab="curl" data-mark="rows">Shown in the pane</span>
5. **Get a text diff.** `GET /api/v1/scans/compare/diff` returns the comparison as plain text in the layout of a unified diff. <span class="rn-ref" data-tab="curl" data-mark="diff">Shown in the pane</span>

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | Project of the runs |
| `current` | query | UUID | Yes | | The later run |
| `baseline` | query | UUID | No | The previous run | The earlier run |

reNgine works out the comparison again on each request and saves nothing.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Compare</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="comparable">request · comparable runs</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/scans/$SCAN/comparable?project_id=$PROJECT"
```

<div class="rn-pane-label" data-mark="compare">request · compare</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/scans/compare?project_id=$PROJECT&current=$SCAN"
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "target_value": "example.com",
  "baseline": { "scan_id": "1b3d…", "engine_name": "Default", "status": "completed", … },
  "current": { "scan_id": "6f1d…", "engine_name": "Default", "status": "completed", … },
  "comparability": "like_for_like",
  "headline": "4 web assets changed",
  "summary": "39 rows matched by identity.",
  "changes_total": 4,
  "live": false,
  "dimensions": [
    {
      "dimension": "web_assets",
      "total_baseline": 40, "total_current": 42,
      "appeared": 3, "changed": 0, "disappeared": 1,
      "unconfirmed": 0, "unchanged": 39,
      "verdict": { "comparability": "like_for_like", "confirmed": true, … },
      …
    },
    …
  ],
  "run_diff": [],
  "setting_diff": [],
  "suggestion": null,
  …
}
```

<div class="rn-pane-label" data-mark="rows">request · rows</div>

```bash
curl -b jar "$RENGINE/api/v1/scans/compare/rows?project_id=$PROJECT\
&current=$SCAN&dimension=web_assets&verb=appeared"
```

<div class="rn-pane-label" data-mark="diff">request · diff</div>

```bash
curl -b jar "$RENGINE/api/v1/scans/compare/diff?project_id=$PROJECT\
&current=$SCAN&dimension=web_assets"
```

<div class="rn-pane-label">response · 200 text/plain</div>

```text
--- Default  01 Oct 2026 09:00  1,204 rows
+++ Default  03 Oct 2026 10:24  1,231 rows
# example.com
# Comparable · 39 rows matched by identity.
# web_assets 40→42 +3~0-1

@@ web_assets  40 → 42  +3 ~0 -1 @@
+ beta.example.com  Sign in
+ cdn2.example.com
+ status.example.com  Status
- old.example.com
```
///

/// tab | Python
<div class="rn-pane-label">request</div>

```python
# client: httpx.Client signed in, see Authentication
params = {"project_id": PROJECT, "current": SCAN}
report = client.get("/scans/compare", params=params).json()

if report["comparability"] != "like_for_like":
    print(report["summary"], report["suggestion"])

for d in report["dimensions"]:
    v = d["verdict"]
    if v["comparability"] == "not_covered":
        print(d["dimension"], v["note"])
        continue
    print(d["dimension"], d["appeared"], d["changed"],
          d["disappeared"], d["unconfirmed"])

rows = client.get("/scans/compare/rows", params={
    **params, "dimension": "web_assets", "size": 100,
}).json()
for row in rows["items"]:
    print(row["verb"], row["signal"], row["title"])
```
///

</div>
</div>

## Runs that can be compared { #which-runs-you-can-compare }

The table lists the responses for pairs of runs that reNgine cannot compare. [Focused runs](../../pentesters/focused-rescans.md) have their own rules.

| Condition | Response |
|---|---|
| The runs belong to different targets | 422 `Both runs must cover the same target.` |
| `baseline` is `pending`, `running` or `paused` | 422 `This run has not finished.` |
| `current` is a full run and `baseline` is a focused run | 422 `A focused run is compared with its parent run only. Open the focused run.` |
| `current` is a focused run and `baseline` is a full run | 422 `A full run cannot be compared with a focused run. Select two full runs.` |
| `baseline` ran no stages | 422 `This run ran no stages.` |
| `baseline` is the same run as `current` | 422 `Select two different runs.` |
| No `baseline` was sent and the target has no earlier finished run of the same scope that ran a stage | 404 `No earlier run of this target to compare with.` |
| A run is not in the project | 404 `Scan not found.` |

A 422 has the reason in the form of a validation list, with `loc` `["query", "baseline"]`:

```json
{
  "detail": [
    { "loc": ["query", "baseline"], "msg": "Select two different runs.", "type": "value_error" }
  ]
}
```

The rows and diff operations answer in the same way. [Validation errors](errors.md#validation-errors) explains the form of the list.

`current` does not have to be finished. If it is still open, the response has `live: true`, and `headline` reads `Scan in progress` or `Scan paused`.

`GET /api/v1/scans/{id}/comparable` returns `ComparableRun` items. Each item has `scan_id`, `engine_name`, `status`, `scope`, `started_at`, `duration_seconds`, `counts` of rows for each dimension, and the `dimensions` that the run covered. It also has `comparable` and a `reason` that says why the run cannot be compared. The `reason` is empty when the run can be compared.

## Comparability { #comparability }

`comparability` is the verdict of reNgine on the two runs. The interface shows it with the labels in [Comparability verdicts](../../pentesters/compare-runs.md#comparability).

| Value | Label | Cause |
|---|---|---|
| `like_for_like` | Comparable | None of the differences below |
| `settings_differ` | Settings differ | A stage that produces the dimension ran with different settings |
| `quality_differs` | Runs differ in depth | In the later run, a stage that decides the dimension did not end `success`, or none of them ran. Or the measured coverage of the two runs is different. |
| `not_covered` | Coverage differs | One run did not scan the dimension |

Each dimension has its own verdict in `verdict.comparability`. For the top-level `comparability`, reNgine looks at the items in the list below. It takes the first of `not_covered`, `settings_differ`, `quality_differs` and `like_for_like` that it finds there.

- The verdicts of the dimensions that either run scanned.
- `settings_differ`, when any stage setting or any material run setting is different.
- `quality_differs`, when a run ended `failed` or `cancelled`.

A dimension with `not_covered` reports zero changes and a `note`: `Not scanned in the earlier run.`, `Not scanned in the later run.` or `Neither run scanned this.` reNgine does not report its rows as appeared or disappeared. `GET /api/v1/scans/compare/rows` returns no rows for that dimension, for every verb.

## Response

The response is 200 with a `ScanComparison`.

| Field | Type | Description |
|---|---|---|
| `target_id`, `target_value`, `target_type` | | The target |
| `baseline`, `current` | object | The two runs. Each has `scan_id`, `engine_name`, `context_name`, `intensity`, `scope`, `status`, `started_at`, `completed_at`, `duration_seconds`, `stages_ran`, `stages_planned` and `counts` of rows for each dimension. |
| `dimensions[]` | array | One `DimensionDelta` for each dimension |
| `setting_diff[]` | array | The stage settings that are different: `stage`, `title`, `field`, `label`, `before`, `after` |
| `settings_identical` | integer | The number of stage settings that are the same in both runs |
| `run_diff[]` | array | The run settings that are different: `key`, `label`, `baseline`, `current`, `material`. At most 12. |
| `runs_between` | integer | The number of finished runs of the target and scope that started between the two runs |
| `comparability` | string | The overall verdict |
| `headline`, `summary` | string | A one-line description and a summary of the comparison |
| `changes_total` | integer | The number of appeared, changed, disappeared and unconfirmed rows in all dimensions |
| `live` | boolean | `true` when `current` is still open |
| `suggestion` | object or null | A run to compare with when the two runs cannot be compared fairly. It is the nearest earlier completed run of the same scope with the same run and stage settings, as a `ComparableRun`. |
| `generated_at` | date-time | When reNgine worked out the comparison |

Each entry of `dimensions[]` is a `DimensionDelta` with these fields. A watched field is a field that reNgine checks for changes.

| Field | Description |
|---|---|
| `dimension`, `label`, `noun`, `noun_plural` | The dimension, such as `web_assets`, `Web assets`, `web asset`, `web assets` |
| `total_baseline`, `total_current` | The number of rows in each run |
| `appeared` | Rows that are only in `current` |
| `changed` | Rows that are in both runs and have a watched field that is different |
| `disappeared` | Rows that are only in `baseline`, when at least one stage that decides the dimension ran in `current` and every one of them that ran ended `success` |
| `unconfirmed` | Rows that are only in `baseline`, when no stage that decides the dimension ran in `current`, or one of them did not end `success` |
| `unchanged` | Rows that are in both runs and have the same watched fields |
| `intel_moved` | Vulnerabilities only. Unchanged findings with exploit intelligence that is different, such as KEV or EPSS. |
| `verdict` | `comparability`, `covered_baseline`, `covered_current`, `compared`, `confirmed`, `note`, `stages`, `settings` and `coverage` |

The stages that decide a dimension are its [covering stages](../../pentesters/attack-surface.md#stages-that-produce-each-dimension) that apply to the target type of the run. When none of them applies, reNgine reads the stages that write the dimension and apply to the target type. reNgine leaves out a skipped stage and reads the latest attempt of a stage that ran again.

reNgine matches the rows of the two runs by their identity. The identity is the key that tells one row from another. [How data is stored](../data-model.md#result-tables) lists it for each table.

| Dimension | Identity |
|---|---|
| `web_assets` | Host name |
| `endpoints` | Endpoint signature |
| `services` | Address, port number and protocol |
| `ips` | Address |
| `vulnerabilities`, `software`, `secrets` | Fingerprint |

`run_diff` compares the run settings. A material setting is one that changes the verdict. These settings are material: engine, scan context, authentication, extra headers, intensity, proxy, HTTP protocol, excluded hosts, excluded paths, excluded addresses, included hosts and seed assets. reNgine reports the launch source, global rate limit, thread multiplier and timeout multiplier with `material: false`, and they do not change the verdict. For a proxy, reNgine only compares whether one is set.

## Rows

`GET /api/v1/scans/compare/rows` returns `ChangeRows` for one dimension.

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | Project of the runs |
| `current` | query | UUID | Yes | | The later run |
| `baseline` | query | UUID | No | The previous run | The earlier run |
| `dimension` | query | string, at most 40 characters | Yes | | `web_assets`, `endpoints`, `services`, `ips`, `vulnerabilities`, `software` or `secrets` |
| `verb` | query | string, repeatable | No | Every change | `appeared`, `changed`, `disappeared`, `unconfirmed` or `unchanged` |
| `page` | query | integer, 1 to 200 | No | `1` | Page number |
| `size` | query | integer, 1 to 100 | No | `50` | Rows per page |

Without `verb`, the response has the `appeared`, `changed`, `disappeared` and `unconfirmed` rows. It has `unchanged` rows only when `verb` asks for them. A row that is missing from `current` is `disappeared` when at least one stage that decides the dimension ran and every one that ran ended `success`. Otherwise it is `unconfirmed`. A request for the other one of these two verbs returns no rows.

The response has `dimension`, `items`, `total`, `page` and `size`. reNgine sorts the rows by `rank`, then by identity. Each item is a `ChangeRow` with these fields.

| `ChangeRow` field | Description |
|---|---|
| `key` | The identity of the row |
| `verb` | The change |
| `signal`, `rank` | The signal of the row and its rank. A signal is the name of an important kind of change, such as `kev_appeared`. Rows with a lower rank come first. Every row has a signal. An unchanged row has `attributes_changed`. |
| `title`, `subtitle` | The display name and a detail, such as the host name and the page title. For `secrets`, `title` is `••••••••` when the account does not hold **Secret values**. |
| `scan_id` | The run that reNgine read the row from. It is `baseline` for a missing row and `current` for every other row. |
| `fields[]` | For a changed row: `field`, `label`, `before`, `after` and `tone`. For the field `extracted_results`, a `before` or `after` that is not empty is `••••••••` when the account does not hold **Secret values**. |
| `severity`, `status`, `port`, `is_kev`, `sensitive` | Facts about the row |
| `screenshots` | The screenshot paths for `baseline` and `current`, for web assets |

These are the signals, from the first rank to the last. [Which changes come first](../../pentesters/compare-runs.md#named-changes) lists their labels. The signals are `kev_appeared`, `critical_appeared`, `sensitive_service_opened`, `auth_dropped`, `finding_appeared`, `severity_raised`, `cert_expired`, `posture_weakened`, `waf_gone`, `exposed_host_appeared`, `hosting_moved`, `host_woke`, `cdn_gone`, `service_opened`, `body_changed`, `host_appeared`, `address_appeared`, `endpoint_appeared`, `identifier_appeared`, `attributes_changed`, `finding_gone`, `service_closed`, `host_gone`, `asset_gone`.

An unknown `dimension` gets 404 `Unknown dimension '{dimension}'.`

## Diff

`GET /api/v1/scans/compare/diff` returns the comparison as `text/plain`. It takes `project_id` and `current`. `baseline`, `dimension`, of at most 40 characters, and one or more `verb` values are optional.

Each line starts with a marker.

| Line | Content |
|---|---|
| `--- ` and `+++ ` | The engine, start time and row total of the earlier run and of the later run |
| `# ` | The target, the verdict label and summary, the material run differences, the runs between, and the counts for each dimension |
| `@@ {dimension}  {before} → {after}  +{n} ~{n} -{n} ?{n} @@` | The start of a dimension |
| `+ ` | Appeared |
| `~ ` | Changed, followed by one indented line for each changed field |
| `- ` | Disappeared |
| `? ` | Unconfirmed |

For `secrets`, a line shows `••••••••` in place of the title when the account does not hold **Secret values**. If one run did not scan a dimension, the diff has one `#` line for it with its note. The text stops at 5,000 lines with `# truncated at 5,000 lines`.

## Where to go next

- [Read a timeline](timelines.md): one asset over many runs.
- [Tripwires](../../pentesters/tripwires.md): alerts that reNgine sends when a run changes.
- [Errors, limits and counts](errors.md#validation-errors): the form of the 422 answers above.
