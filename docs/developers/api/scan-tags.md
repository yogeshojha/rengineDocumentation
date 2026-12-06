---
title: Tag runs
description: A run tag is a short label on a run, such as `quarterly` or `pre-release`. The API sets tags at launch or on existing runs and filters runs by tag. A tag belongs to a project.
layout: pane
endpoint: POST /api/v1/scan-tags/assign
sources:
  - api/app/api/v1/scan_tags.py
  - api/app/api/v1/scans.py
  - api/app/services/scan_tags.py
  - shared/models/scan_tag.py
  - shared/models/scan.py
  - api/app/api/features.py
  - shared/definitions/features.py
revised: 2026-12-06
---
Each tag name is unique in its project. `POST /api/v1/scans/batch` sets tags at launch. `POST /api/v1/scan-tags/assign` adds tags to runs that already exist. `GET /api/v1/scans` filters runs by tag. The scan list in the interface shows the same tags, as [Run a scan](../../pentesters/run-a-scan.md#tag-runs) describes.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Tag runs

1. To tag at launch, add `tags` to the launch body of `POST /api/v1/scans/batch`, described in [Start a scan](start-scan.md). Every run that the launch creates gets these tags. <span class="rn-ref" data-tab="curl" data-mark="launch">Shown in the pane</span>
2. To tag existing runs, send the runs and the tag names to `POST /api/v1/scan-tags/assign`. One call can have both `add` and `remove`. reNgine removes first, then adds. The response lists the tags each run has after the change. <span class="rn-ref" data-tab="curl" data-mark="assign">Shown in the pane</span>
3. Call `GET /api/v1/scan-tags`. It returns every tag that is on at least one run, with the number of runs, sorted by name. <span class="rn-ref" data-tab="curl" data-mark="list">Shown in the pane</span>
4. Call `GET /api/v1/scans`, described in [List runs](get-scan.md#list-runs), with `tag`. The parameter can be repeated, and the call returns the runs that have any of the names. Each `ScanRead` lists its `tags`. <span class="rn-ref" data-tab="curl" data-mark="filter">Shown in the pane</span>

This table lists the parameters of the assign call:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | The project the runs belong to |
| `scan_ids` | body | array of UUIDs, 1 to 500 | Yes | | The runs to change. Each one must be in the project. |
| `add` | body | array of strings, at most 20 | No | `[]` | Tags to add to every run. If a tag does not exist yet, reNgine creates it. |
| `remove` | body | array of strings, at most 20 | No | `[]` | Tags to remove from every run |

The assign call needs the **Target editing** feature. See [Features](../../pentesters/users.md#features). Without it, the answer is 403 with `Target editing is not granted to this account.`

reNgine normalizes every name before it stores or matches it. It removes whitespace at the start and the end, replaces each group of whitespace with a single space and makes the name lower case. After that, the name must have 1 to 50 characters. `Pre-release` and `pre-release` are the same tag. If a name appears twice in one request, reNgine uses it once.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Scan tags</b><span>acme</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="launch">request · tag at launch</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/scans/batch?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"engine_id": "'"$ENGINE"'",
       "target_values": ["example.com", "asm.example.com"],
       "tags": ["q4 baseline"]}'
```

<div class="rn-pane-label" data-mark="assign">request · assign</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/scan-tags/assign?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"scan_ids": ["'"$SCAN"'"],
       "add": ["pre-release"],
       "remove": ["q4 baseline"]}'
```

<div class="rn-pane-label">response · 200</div>

```json
[
  {
    "scan_id": "6f1d…",
    "tags": [
      { "id": "9a2c…", "name": "pre-release" }
    ]
  }
]
```

<div class="rn-pane-label" data-mark="list">request · list</div>

```bash
curl -b jar "$RENGINE/api/v1/scan-tags?project_id=$PROJECT"
```

<div class="rn-pane-label">response · 200</div>

```json
[
  { "id": "9a2c…", "name": "pre-release", "scan_count": 3 },
  { "id": "2e8b…", "name": "q4 baseline", "scan_count": 12 }
]
```

<div class="rn-pane-label" data-mark="filter">request · runs with a tag</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/scans?project_id=$PROJECT&tag=pre-release&tag=q4%20baseline"
```
///

/// tab | Python
<div class="rn-pane-label">tag the newest run of every target</div>

```python
# client: httpx.Client signed in, see Authentication
params = {"project_id": PROJECT}
page = client.get("/scans", params={**params, "latest": True, "size": 100}).json()
scan_ids = [run["id"] for run in page["items"]]

for start in range(0, len(scan_ids), 500):
    r = client.post("/scan-tags/assign", params=params, json={
        "scan_ids": scan_ids[start:start + 500],
        "add": ["q4 baseline"],
    })
    r.raise_for_status()

for tag in client.get("/scan-tags", params=params).json():
    print(tag["name"], tag["scan_count"])
```
///

</div>
</div>

## Where tags appear

| Operation | Field | Content |
|---|---|---|
| `POST /api/v1/scans/batch` | `tags` in the body | At most 20 names. reNgine normalizes them and adds them to every run of the launch. |
| `GET /api/v1/scans`, `GET /api/v1/scans/{id}` | `tags` in each `ScanRead` | `[{"id", "name"}]`, sorted by name |
| `GET /api/v1/scans?tag=` | `tag`, which can be repeated | Runs that have any of the names. reNgine ignores blank values. |
| `GET /api/v1/scans/stats` | `tags` | One `{"name", "count"}` for each tag |
| `GET /api/v1/scan-tags` | | `ScanTagRead`: `id`, `name`, `scan_count` |
| `POST /api/v1/scan-tags/assign` | | One `ScanTagAssignment` for each run: `scan_id` and its `tags` |

reNgine creates a tag the first time a request uses its name in a project. A name is unique in its project, so two launches that send `q4 baseline` use the same tag. `GET /api/v1/scan-tags` does not list a tag that is no longer on any run. Deleting a run removes the run from its tags. Deleting a [project](../../pentesters/targets.md#projects) removes its tags.

## Limits

| Limit | Value |
|---|---|
| Length of a name after normalizing | 1 to 50 characters |
| Names added or removed in one call | 20 each |
| Runs changed in one call | 500 |
| Tags on a launch body | 20 |

## Errors

This table lists the status and `detail` of each refusal. For a 422, `detail` is a list in the request validation format.

| Status | `detail` | What to do |
|---|---|---|
| 403 | `Target editing is not granted to this account.` | The assign call returns it. Ask an administrator to grant **Target editing**. |
| 404 | `Scan not found.` | A run in `scan_ids` is not in the project. reNgine changes nothing. |
| 422 | `[{"loc": ["body", "add"], "msg": "Value error, Tag name is empty.", "type": "value_error"}]` | A name is empty after normalizing. `remove` and `tags` in a launch body return the same error. |
| 422 | `[{"loc": ["body", "add"], "msg": "Value error, Tag name is longer than 50 characters.", "type": "value_error"}]` | Use a shorter name. |
| 422 | Validation list | `scan_ids` is empty or has more than 500 runs, or there are more than 20 names in `add`, `remove` or `tags`. `loc` has the field. |

## Where to go next

- [Start a scan](start-scan.md): the launch body that accepts `tags`.
- [Follow a scan](get-scan.md#list-runs): the list of runs and its other filters.
- [Errors, limits and counts](errors.md#validation-errors): the validation list in the 422 responses.
