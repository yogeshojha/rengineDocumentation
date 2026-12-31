---
title: Start a scan
description: The route POST /api/v1/scans/batch starts one run for each target, for up to 500 targets in one call. The runs use a saved scan engine or the stages set in the request.
layout: pane
endpoint: POST /api/v1/scans/batch
sources:
  - api/app/api/v1/scans.py
  - api/app/services/scan.py
  - shared/models/scan.py
  - shared/models/scan_preview.py
  - shared/models/scan_tag.py
  - api/app/services/target.py
  - shared/utils/validation.py
  - shared/definitions/activity.py
  - shared/services/scan_resolve.py
  - shared/services/launch_plan.py
  - shared/services/credential_access.py
  - shared/definitions/launch.py
  - shared/definitions/constants.py
  - shared/enums/scan.py
  - stages/config.py
  - frontend/src/lib/components/scans/launch/launch-state.svelte.ts
revised: 2026-12-06
---

A run is one execution of a scan on a target. Each run starts with the status `pending`. The interface sends the same request from **Start scan**, as [Run a scan](../../pentesters/run-a-scan.md) shows.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Start a scan

A scan engine is a saved list of stages with their settings and an intensity. Scan engines are managed under [Scan engines and intensity](../../pentesters/scan-engines.md). The launch takes a scan engine, or the stages set in the request.

1. **Find the scan engine.** `GET /api/v1/engines?project_id=<project>` lists the scan engines of the project with `id`, `name` and `intensity`. The list includes the five built-in engines. Each has `builtin` set to `true` and a `builtin_key`, which is `default` for the engine called `Default`. <span class="rn-ref" data-tab="curl" data-mark="engines">Shown in the pane</span>
2. **Preview the run.** This step is optional. `POST /api/v1/scans/preview` returns the stages that would run for one target, the request rate and any warnings. It stores nothing.
3. **Launch.** Send the targets and the engine to `POST /api/v1/scans/batch`. reNgine scans each target in its own run. <span class="rn-ref" data-tab="curl" data-mark="launch">Shown in the pane</span>
4. **Follow the runs.** The response lists one run for each target, with the status `pending`. Keep the run ids for [Follow a scan](get-scan.md).

The launch accepts these fields:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | The project that the targets, the engine and the context belong to |
| `target_ids` | body | array of UUIDs, at most 500 | No | `[]` | Targets that already exist in the project |
| `target_values` | body | array of strings, at most 500 | No | `[]` | Target values. If a value is not yet a target of the project, reNgine creates the target. |
| `engine_id` | body | UUID or null | No | `null` | The saved scan engine. With null, every stage runs with its default settings, and `overrides` can change them. |
| `context_id` | body | UUID or null | No | `null` | The [scan context](../../pentesters/scan-contexts.md). It sets the scope, authentication, rate limits and proxy for the runs. |
| `overrides` | body | object | No | `{}` | Stage settings for these runs only. The keys are stage ids. reNgine applies them on top of the engine's stage settings, or on top of the stage defaults when there is no engine. |
| `intensity` | body | string or null | No | `null` | `passive`, `normal` or `aggressive`. With null, reNgine uses the engine's intensity, or `normal` when there is no engine. |
| `new_checks` | body | boolean or null | No | `null` | Sets **Monitor against new checks** on every target of the launch. With null, the targets stay as they are. |
| `tags` | body | array of strings, at most 20 | No | `[]` | Run tags to add to every run of the launch. If a tag does not exist in the project, reNgine creates it. |

Send between 1 and 500 targets in total in `target_ids` and `target_values`. If a target is listed twice, reNgine scans it once. The API refuses a request with a field that is not in this table with 422.

The request has no idempotency key. A second `POST /api/v1/scans/batch` for the same targets, for example after a timeout, creates a second run for each target. Before a retry, list the runs in progress with `GET /api/v1/scans?project_id=<project>&target_id=<id>&status=pending&status=running`. The preview uses the same count for its warning `1 run in progress on example.com.`

reNgine removes spaces around each tag name, makes it lowercase and removes names that appear twice. A name longer than 50 characters gets 422 with `Value error, Tag name is longer than 50 characters.` An empty name gets 422 with `Value error, Tag name is empty.` See [Tag runs](scan-tags.md).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Launch</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="engines">request · engines</div>

```bash
curl -b jar "$RENGINE/api/v1/engines?project_id=$PROJECT"
```

<div class="rn-pane-label" data-mark="launch">request · launch</div>

```bash
curl -b jar -X POST \
  "$RENGINE/api/v1/scans/batch?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"target_values": ["example.com"],
       "engine_id": "'"$ENGINE"'"}'
```

<div class="rn-pane-label">response · 201</div>

```json
[
  {
    "id": "6f1d2c8e-5b7a-4e09-a3c4-1d2e3f4a5b6c",
    "project_id": "9b2f6d4e-1c3a-4f5b-8e7d-0a1b2c3d4e5f",
    "target_id": "2d7c9e14-5a3b-4f86-b1c0-8e9f7a6d5c4b",
    "engine_id": "0e4b6c8a-9d1f-4a3b-8c5d-7e6f5a4b3c2d",
    "engine_name": "Default",
    "context_id": null,
    "context_name": null,
    "scope": "full",
    "status": "pending",
    "execution_config": {
      "target_value": "example.com",
      "target_type": "domain",
      "intensity": "normal",
      …
    },
    "auth_summary": "None",
    "subdomains_found": 0,
    "ips_found": 0,
    "open_ports_found": 0,
    "http_assets_found": 0,
    "vulnerabilities_found": 0,
    "endpoints_found": 0,
    "secrets_found": 0,
    "error": null,
    "created_at": "2026-10-03T10:24:02.871266Z",
    "started_at": null,
    "completed_at": null,
    "tags": [],
    "source_ip": null,
    …
  }
]
```
///

/// tab | Python
<div class="rn-pane-label">request</div>

```python
# client: httpx.Client signed in, see Authentication
engines = client.get("/engines", params={"project_id": PROJECT}).json()
engine = next(e for e in engines if e["name"] == "Default")

r = client.post(
    "/scans/batch",
    params={"project_id": PROJECT},
    json={"target_values": ["example.com", "example.org"],
          "engine_id": engine["id"]},
)
r.raise_for_status()
for scan in r.json():
    print(scan["id"], scan["execution_config"]["target_value"],
          scan["status"])
```

<div class="rn-pane-label">response · 201</div>

```text
6f1d2c8e-5b7a-4e09-a3c4-1d2e3f4a5b6c example.com pending
a3b5c7d9-1e2f-4a6b-8c0d-2e4f6a8b0c1d example.org pending
```
///

</div>
</div>

## Choose the stages

When you send `engine_id`, `overrides` changes the engine's settings for these runs only. The saved engine keeps its settings.

```json
{
  "target_ids": ["2d7c9e14-5a3b-4f86-b1c0-8e9f7a6d5c4b"],
  "engine_id": "0e4b6c8a-9d1f-4a3b-8c5d-7e6f5a4b3c2d",
  "overrides": { "port_scan": { "enabled": true } },
  "intensity": "aggressive"
}
```

This table shows how reNgine reads `overrides`:

| Rule | What reNgine does |
|---|---|
| Keys | The keys are stage ids, such as `port_scan`. See [Stages](../../reference/stages/index.md). |
| Values | The values are the settings of that stage. `enabled` turns the stage on or off. |
| Unknown stage | 400 `Unknown stage '{name}' in run overrides.` |
| Unknown setting | 400 `{stage} has no setting named '{setting}'.` |
| Invalid value | 400 `{stage}.{setting}: {reason}` |
| Stages that always run | reNgine ignores `enabled` |
| Passive intensity | reNgine turns off every stage that sends traffic to the target and does not support [passive intensity](../../pentesters/scan-engines.md#intensity) |

reNgine gives a run without an engine a name made from its stages. The interface sends `overrides` and `intensity` only for **Custom scan**. It sends neither when you use a scan engine.

## Response

The route returns 201 with a list of `ScanRead` objects, one for each target. The runs for `target_ids` come first, then the runs for `target_values`. Each run starts with the status `pending` and goes into the queue. If reNgine cannot queue a run, the run has the status `failed` and the `error` `Not queued. Check that the worker is running.`

An instance has a limit on how many scans run at the same time. While the instance is at that limit, a new run stays `pending`. It starts when a slot is free, as [When a scan waits for a slot](../../pentesters/run-a-scan.md#waiting-for-a-slot) describes. [Follow a scan](get-scan.md#response) lists the fields of `ScanRead`. In the launch response, `tags` is an empty list even when the launch set tags. `GET /api/v1/scans/{id}` returns them.

## Preview a run

`POST /api/v1/scans/preview` works out the same configuration for one target and returns what the run would do. It does not create a scan or a target.

It accepts these fields:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | Project |
| `target_id` | body | UUID or null | One of the two | `null` | A target that already exists |
| `target_value` | body | string or null, at most 500 characters | One of the two | `null` | A target value. reNgine does not store it. |
| `engine_id` | body | UUID or null | No | `null` | The saved scan engine |
| `context_id` | body | UUID or null | No | `null` | The scan context |
| `overrides` | body | object | No | `{}` | Stage settings, the same as in the launch |
| `intensity` | body | string or null | No | `null` | The intensity of the run |

Send exactly one of `target_id` and `target_value`. A request with both or neither gets 422 with `msg` `Value error, Provide either target_id or target_value.` and `loc` `["body"]`.

The preview returns these fields:

| Response field | Content |
|---|---|
| `target_value`, `target_type`, `engine_name`, `context_name` | The target, engine and context the run would use |
| `phases[]` | `phase`, `label` and `tools[]`. Each tool has `capability`, `label`, `status`, `reason`, `rate`, `threads` and `timeout`. |
| `phases[].tools[].status` | `will_run`, `skipped_disabled`, `skipped_needs_key`, `skipped_not_applicable` or `skipped_no_input` |
| `summary` | `auth_summary`, `rate_summary`, `thread_multiplier`, `timeout_multiplier`, `http_protocol`, `follow_redirects`, exclusions, `seed_count`, `proxy_name`, `estimated_duration_seconds` and `estimated_duration_human` |
| `warnings[]` | Sentences such as `1 run in progress on example.com.` |

`summary.rate_summary` is `~{n}/s to target` or `no target traffic`. When the context sets a ceiling, `, ceiling {n}/s per tool` follows.

## Pause, resume or cancel a run

This table lists the operations that pause, resume, cancel or delete a run. The second column shows the statuses in which each operation works. [How reNgine works](../architecture.md#cancel-pause-and-resume) describes what happens to the stages that are running.

| Operation | Works in status | What it does | If it is refused |
|---|---|---|---|
| `POST /api/v1/scans/{id}/pause` | `running` | Stops the stages in progress. Their activities become `paused` and their commands become `aborted`. The run becomes `paused`. | 409 `The scan is not running.` 409 `A watch probe cannot be paused. Cancel it to stop the run.` |
| `POST /api/v1/scans/{id}/resume` | `paused` | The run becomes `running`, and reNgine queues the stages that are left again. | 409 `The scan is not paused.` 503 `The scan was not resumed. Check that the worker service is running.` |
| `POST /api/v1/scans/{id}/cancel` | `pending`, `running`, `paused` | The run becomes `cancelled` with `error` `Cancelled by {username}.`, where `{username}` is the account that cancelled it. Unfinished activities and commands become `aborted`. A run in any other status comes back unchanged. | |
| `POST /api/v1/scans/cancel-all` | | Cancels every open run of the project. If you send `target_id` query values, which you can repeat, it cancels only the open runs of those targets. Returns `{"cancelled": n}`. | |
| `DELETE /api/v1/scans/{id}` | Any status | Deletes the run and the focused rescans started from it, with their rows, activity log entries, exports, export files, screenshots and stored responses. Returns 204. | |

Each operation needs `project_id` in the query. Pause, resume and cancel return the updated `ScanRead`. Pause, resume, cancel and cancel-all need the **Scanning** feature, and `DELETE /api/v1/scans/{id}` needs **Deletion**. Without the feature, the call returns 403 `{Feature} is not granted to this account.` See [Features](../../pentesters/users.md#features).

## Errors

| Status | `detail` | What to do |
|---|---|---|
| 400 | `Unrecognised target "{value}". Enter a domain, IP address, CIDR range, URL or ASN.` | Correct the value in `target_values`. The message repeats your value, cut at 120 characters. |
| 400 | `{value} is out of range. An AS number runs from 1 to 4294967295.`, `{value} covers every address. Enter a narrower range.` or `{value} is out of scope. Loopback, link-local, multicast and reserved address space are not scanned.` | The value has the form of an ASN or a range but reNgine does not scan it. Send another value. |
| 400 | `Target value is longer than 500 characters` | Send a shorter value in `target_values`. |
| 400 | `Unknown stage '{name}' in run overrides.` | Use a stage id from [Stages](../../reference/stages/index.md). |
| 400 | `Intensity must be one of passive, normal, aggressive.` | Send one of the three intensities. |
| 403 | `Scanning is not granted to this account.` | An administrator grants **Scanning** in the **Access** dialog. See [Features](../../pentesters/users.md#features). |
| 403 | `Target editing is not granted to this account.` | `target_values` holds a value that is not a target yet. Send `target_ids` of existing targets, or ask an administrator for **Target editing**. |
| 403 | `Engine {name} carries credentials. Its creator or an administrator can launch with it.` | Launch as the creator of the engine or as an administrator. |
| 403 | `Context {name} carries credentials. Its creator or an administrator can launch with it.` | Launch as the creator of the context or as an administrator. |
| 404 | `Scan engine not found.` | Send an engine that belongs to the project. |
| 404 | `Scan context not found.` | Send a context that belongs to the project. |
| 404 | `{n} targets not found. Reload the target list.` | Send targets that belong to the project. For one target, `{n} targets` is `1 target`. |
| 404 | `Project not found.` | Send a `project_id` that exists. |
| 422 | `msg` `Value error, Select at least one target.`, `loc` `["body"]` | Send at least one target. |
| 422 | `msg` `Value error, Select at most 500 targets.`, `loc` `["body"]` | `target_ids` and `target_values` together hold more than 500. Split the launch into several calls. |
| 422 | `msg` `List should have at most 500 items after validation, not {n}`, `type` `too_long`, `loc` `["body", "target_ids"]` or `["body", "target_values"]` | One list holds more than 500 values. Split the launch into several calls. |
| 422 | `msg` `Value error, Tag name is longer than 50 characters.` or `Value error, Tag name is empty.`, `loc` `["body", "tags"]` | Correct the tag name. |

In every 422, `detail` is a list. [Validation errors](errors.md#validation-errors) explains the format. The credential 403 responses follow the [credential launch rule](../../pentesters/users.md#credential-launch-rule).

## Where to go next

- [Follow a scan](get-scan.md): the status of a run and the event stream.
- [Tag runs](scan-tags.md): labels for the runs of one launch.
- [Errors, limits and counts](errors.md): the validation list in the 422 responses.
