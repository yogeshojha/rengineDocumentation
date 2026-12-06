---
title: Follow a scan
description: "GET /api/v1/scans/{id} returns the status, stages, commands and result counts of a run. GET /api/v1/events/stream sends scan events as server-sent events."
layout: pane
endpoint: GET /api/v1/scans/{id}
sources:
  - api/app/api/v1/scans.py
  - api/app/services/scan.py
  - api/app/api/v1/events.py
  - api/app/api/deps.py
  - shared/models/scan.py
  - shared/models/scan_activity.py
  - shared/models/scan_command.py
  - shared/enums/scan.py
  - shared/enums/sse.py
  - shared/enums/scan_schedule.py
  - shared/sse.py
  - shared/services/orchestrator/events.py
  - shared/services/orchestrator/aggregate.py
  - shared/services/scan_resolve.py
  - shared/definitions/vulnerabilities.py
  - shared/models/scan_tag.py
  - shared/definitions/source_ip.py
  - shared/definitions/activity.py
  - shared/services/scan_admission.py
  - shared/services/notification_sync.py
  - shared/definitions/access_keys.py
revised: 2026-12-06
---

reNgine reports the result counts for each dimension, with what changed since the previous run. A dimension is one kind of result, such as web assets or endpoints. [Start a scan](start-scan.md) returns the run ids.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Read a run

1. Call `GET /api/v1/scans/{id}` with `project_id`. It returns a `ScanRead` object with the status, the counts for each dimension and what changed since the last run. <span class="rn-ref" data-tab="curl" data-mark="get">Shown in the pane</span>
2. Call `GET /api/v1/scans/{id}/activities`. It returns one activity for each stage, with its status and figures. <span class="rn-ref" data-tab="curl" data-mark="activities">Shown in the pane</span>
3. Optional. `GET /api/v1/scans/{id}/commands` lists the tool commands of the run. `GET /api/v1/scans/{id}/commands/{command_id}` also returns the output of one command.
4. To follow the run without polling, open `GET /api/v1/events/stream?channels=project:<project_id>`. It sends the scan events of the project as they happen. <span class="rn-ref" data-tab="curl" data-mark="events">Shown in the pane</span>
5. Call the search operation of a dimension with `scan_id`. See [Search web assets](search-web-assets.md).

`GET /api/v1/scans/{id}` takes these parameters:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `id` | path | UUID | Yes | | The id of the run |
| `project_id` | query | UUID | Yes | | The project the run belongs to |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Run</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="get">request · run</div>

```bash
curl -b jar "$RENGINE/api/v1/scans/$SCAN?project_id=$PROJECT"
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "id": "6f1d2c8e-5b7a-4e09-a3c4-1d2e3f4a5b6c",
  "target_id": "2d7c9e14-5a3b-4f86-b1c0-8e9f7a6d5c4b",
  "engine_name": "Default",
  "scope": "full",
  "status": "completed",
  "auth_summary": "None",
  "subdomains_found": 42,
  "http_assets_found": 31,
  "vulnerabilities_found": 7,
  "secrets_found": 0,
  "error": null,
  "started_at": "2026-10-03T10:24:05.112840Z",
  "completed_at": "2026-10-03T10:51:47.903114Z",
  "duration_seconds": 1662.8,
  "new_subdomains": 3,
  "gone_subdomains": 1,
  "prev_subdomains_found": 40,
  "is_first_scan": false,
  "findings": {
    "critical": 0, "high": 1, "medium": 2,
    "covered": true,
    "scan_id": null
  },
  "web_assets_ok": 29,
  "tags": [{ "id": "b8d2f4a6-1c3e-4f5a-9b7d-2e4f6a8c0d1e", "name": "weekly" }],
  "queue_position": null,
  "source_ip": {
    "state": "measured",
    "checks": [
      { "phase": "start", "checked_at": "2026-10-03T10:24:05.311209Z",
        "proxied": false, "ipv4": "198.51.100.23", "ipv6": null, "failure": null }
    ]
  },
  …
}
```

<div class="rn-pane-label" data-mark="activities">request · activities</div>

```bash
curl -b jar "$RENGINE/api/v1/scans/$SCAN/activities?project_id=$PROJECT"
```

<div class="rn-pane-label">response · 200</div>

```json
[
  {
    "id": "c2e4a6b8-0d1f-4e3a-9b5c-7d9e1f3a5b7c",
    "name": "http_probe",
    "title": "HTTP probe",
    "status": "success",
    "duration_seconds": 48.3,
    "figures": [ … ],
    …
  }
]
```

<div class="rn-pane-label" data-mark="events">request · events</div>

```bash
curl -N -b jar \
  "$RENGINE/api/v1/events/stream?channels=project:$PROJECT"
```

<div class="rn-pane-label">stream</div>

```text
event: message
data: {"channel": "project:9b2f…", "type": "scan", "data": {"kind": "stage_started", "scan_id": "6f1d…", "activity_id": "c2e4…", "stage": "http_probe", "title": "HTTP probe"}, "ts": "2026-10-03T10:30:12.408211+00:00"}

event: heartbeat
data: {}
```
///

/// tab | Python
<div class="rn-pane-label">poll until the run settles</div>

```python
# client: httpx.Client signed in, see Authentication
import time

OPEN = {"pending", "running", "paused"}
params = {"project_id": PROJECT}

while True:
    scan = client.get(f"/scans/{SCAN}", params=params).json()
    if scan["status"] not in OPEN:
        break
    time.sleep(30)

print(scan["status"], scan["duration_seconds"], scan["error"])
for a in client.get(f"/scans/{SCAN}/activities", params=params).json():
    print(a["name"], a["status"], a["duration_seconds"])
```

<div class="rn-pane-label">output</div>

```text
completed 1662.8 None
subdomain_discovery success 312.4
http_probe success 48.3
…
```
///

</div>
</div>

## Response

The response is 200 with a `ScanRead` object. The launch, pause, resume and cancel operations and `GET /api/v1/scans` return the same model.

| Field | Type | Description |
|---|---|---|
| `id` | UUID | The id of the run |
| `project_id`, `target_id` | UUID | The project and the target of the run |
| `engine_id` | UUID or null | The saved scan engine. Null when the run has none. |
| `engine_name` | string | The name of the scan engine. For a run without an engine, reNgine builds a name from the stages of the run. |
| `context_id`, `context_name` | UUID, string, or null | The scan context of the run |
| `schedule_id` | UUID or null | The schedule that started the run |
| `schedule_type` | string or null | `one_off`, `interval`, `daily_at` or `cron` |
| `scope` | string | `full`, or `focused` for a focused rescan |
| `parent_scan_id` | UUID or null | For a focused rescan, the run its assets were chosen from |
| `run_group_id` | UUID or null | For focused rescans, the group of runs that one request started |
| `seed_count` | integer | The number of seed assets in the run configuration |
| `execution_config` | object | The final configuration of the run: `target_value`, `target_type`, `intensity`, `stages`, `transports`, `per_tool_rate_limits`, exclusions and `overrides`. reNgine masks header values, the proxy URL and tool options that contain credentials. |
| `auth_summary` | string | `None`, `Bearer ••••`, `Basic · {user}`, `Cookie ••••`, a header name, an API key name, `1 header` or `{n} headers` |
| `status` | string | See [Statuses](#statuses) |
| `subdomains_found`, `http_assets_found`, `endpoints_found`, `open_ports_found`, `ips_found`, `vulnerabilities_found`, `secrets_found` | integer | How many results the run has in each dimension. The search operation of a dimension returns the rows with `scan_id`. |
| `error` | string or null | Why the run failed or was cancelled |
| `created_by`, `created_at` | UUID, date-time | The user who started the run and when it was created |
| `started_at`, `completed_at` | date-time or null | When the run started and ended |
| `paused_at` | date-time or null | When the current pause started |
| `paused_seconds` | number | How long the run was paused |
| `duration_seconds` | number or null | How long the run ran, without the paused time, to one decimal. For an open run, this is the time up to now. |
| `new_subdomains` | integer or null | Web assets that this run was the first to report for its target |
| `gone_subdomains` | integer or null | Web assets that the previous completed run reported and this run did not |
| `prev_subdomains_found` | integer or null | For a completed full run, the `subdomains_found` of the previous completed full run of the target. Null in every other case. |
| `is_first_scan` | boolean or null | `true` when the run is the first full run of its target |
| `rescans` | object or null | The focused rescans started from this run: `total`, `running`, `failed` |
| `recheck` | object or null | For focused runs: `assets`, `changed` and counts for each field |
| `findings` | object or null | The open findings of the run with severity `critical`, `high` and `medium`, and `covered`. Findings that a reviewer [set aside](../../pentesters/findings.md#review-states) are not counted. |
| `web_assets_ok` | integer or null | Web assets of the run that answered with a 2xx status. Null when the run did not probe. |
| `tags` | array | The run tags, each with `id` and `name`. See [Tag runs](scan-tags.md). |
| `target_runs` | integer or null | The number of runs of the target. `GET /api/v1/scans` with `latest=true` and `GET /api/v1/scans/latest` set it. |
| `queue_position` | integer or null | For a `pending` run that waits because of the instance limit on concurrent scans, the number of runs ahead of it. Only runs of projects the account opens are counted. |
| `staged` | boolean or null | `true` when the run recorded at least one stage |
| `source_ip` | object or null | The [address the run scanned from](../../pentesters/run-a-scan.md#source-ip). It has `state`, which is `off` or `measured`, and `checks[]` with `phase` `start` or `end`, `checked_at`, `proxied`, `ipv4`, `ipv6` and `failure`. |

`findings.covered` is `true` when the run wrote findings, or when a stage that looks for vulnerabilities ended `success` or `partial`. A run with `covered: false` did not look for vulnerabilities, so its zero counts do not mean zero findings. See [Not scanned and zero](errors.md#not-scanned-and-zero).

The launch, pause, resume and cancel operations leave some fields empty. In their responses, `new_subdomains`, `gone_subdomains`, `prev_subdomains_found`, `is_first_scan`, `rescans`, `recheck`, `findings`, `web_assets_ok`, `queue_position` and `staged` are null, and `tags` is empty. `GET /api/v1/scans/{id}` returns them.

## Statuses

The run page shows the same statuses, as [Read the run page](../../pentesters/run-a-scan.md#after-the-launch) describes.

| Status | Meaning |
|---|---|
| `pending` | The run was created and is in the queue. It waits for the worker, or for a free slot under the instance limit on concurrent scans. |
| `running` | Stages are running |
| `paused` | `POST /api/v1/scans/{id}/pause` stopped the run. `POST /api/v1/scans/{id}/resume` queues the stages that are left. |
| `completed` | Every stage ended `success`, `partial` or `skipped` |
| `failed` | A stage failed, or the run could not be queued |
| `cancelled` | `POST /api/v1/scans/{id}/cancel` cancelled the run. `error` is `Cancelled by {username}.` |

`pending`, `running` and `paused` are open statuses. An open run can still produce rows. `completed`, `failed` and `cancelled` are final.

## Activities

An activity is the record of one stage of a run.

`GET /api/v1/scans/{id}/activities?project_id=<project>` returns one `ScanActivityRead` object for each stage, in the order they were created. Each one has these fields:

| Field | Type | Description |
|---|---|---|
| `id` | UUID | The id of the activity |
| `scan_id` | UUID | The run |
| `name` | string | The id of the stage. See [Stages](../../reference/stages/index.md). |
| `title` | string | The title of the stage |
| `status` | string | `pending`, `running`, `paused`, `success`, `partial`, `failed`, `skipped` or `aborted` |
| `error` | string or null | The error message of the stage |
| `result` | object | The result data of the stage |
| `figures` | array | The numbers the stage reports. Each one has `key`, `value` and `label`. |
| `created_at`, `started_at`, `completed_at` | date-time | When the activity was created, started and ended |
| `duration_seconds` | number or null | The end time minus the start time, to one decimal |

## Commands

`GET /api/v1/scans/{id}/commands?project_id=<project>` returns the tool commands of the run, in the order they started. Add `activity_id` to get the commands of one stage only. [Troubleshooting](../../pentesters/troubleshooting.md#failure-modes) lists the messages of a failed stage. The run page shows the same commands in the stage dialog. See [Run a scan](../../pentesters/run-a-scan.md#after-the-launch).

Each command has these fields:

| Field | Type | Description |
|---|---|---|
| `id` | UUID | The id of the command |
| `activity_id` | UUID or null | The activity of the stage |
| `tool` | string | The name of the tool |
| `command` | string | The command line, with credentials hidden |
| `status` | string | One of the activity statuses |
| `return_code` | integer or null | The exit code |
| `error` | string or null | The error message |
| `started_at`, `completed_at`, `duration_seconds` | | When the command started and ended, and how long it ran |

`GET /api/v1/scans/{id}/commands/{command_id}?project_id=<project>` returns the same fields and also `output`, with credentials hidden.

## Event stream

`GET /api/v1/events/stream` sends server-sent events over one open HTTP connection. [How reNgine works](../architecture.md#live-updates) describes how reNgine publishes them. The stream authenticates with the `access_token` cookie or a bearer header. An access key cannot open it and gets 403 `Access keys cannot call this endpoint.` To follow a run with a key, poll `GET /api/v1/scans/{id}`.

The stream takes one parameter:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `channels` | query | string | Yes | | A list of channels separated by commas. Use `project:<project_id>` for the events and notifications of a project and `broadcast` for notifications of the whole instance. reNgine drops a project channel of a project the account does not open. |

Each event arrives as one `message` frame. Its `data` is a JSON object with these keys:

| Key | Content |
|---|---|
| `channel` | The channel the event was published on |
| `type` | `scan`, `activity` or `notification` |
| `data` | The event payload |
| `ts` | When the event was published |

An `activity` event contains one entry of the project activity log. reNgine publishes a `notification` event on `project:<project_id>` for a notification of a project, and on `broadcast` for a notification of the whole instance. A `scan` event has `kind` and `scan_id` in `data`.

| `kind` | Fields |
|---|---|
| `scan_started` | `status`, `engine` |
| `stage_started` | `activity_id`, `stage`, `title` |
| `stage_progress` | `activity_id`, `stage`, `message`, `source` |
| `command_started` | `command_id`, `activity_id`, `tool`, `command` |
| `command_finished` | `command_id`, `activity_id`, `tool`, `return_code`, `status`, `duration_seconds` |
| `results_found` | `dimension`, `counts` |
| `stage_completed` | `activity_id`, `stage`, `status`, `counts` |
| `scan_paused` | `status`, `stages_stopped` |
| `scan_resumed` | `status`, `stages_left` |
| `scan_completed` | `status`, `counts`, `duration_seconds` |
| `scan_failed` | `status`, `error` |
| `scan_cancelled` | `status` |
| `interest_ready` | `hosts`, `signals`, `bands`, `ai_used` |

This table lists the cases a client of the stream has to handle:

| Case | What happens |
|---|---|
| Heartbeat | About every 30 seconds, the stream checks the token and sends the named event `event: heartbeat` with `data: {}`. An `EventSource` sends it to a listener for `heartbeat`. It does not send it to `onmessage`. |
| Event id and replay | Frames have no `id:` line and the server does not read `Last-Event-ID`, so it does not send missed events again after a reconnect. After each reconnect, read the followed runs again with `GET /api/v1/scans/{id}`, or list them with `GET /api/v1/scans`. |
| Expired or revoked token | The stream sends `event: unauthorized` and closes. Refresh the session and reconnect. |
| Slow reader | The server closes a stream that has 100 events waiting to be delivered |
| Capacity | 1,000 streams per api process, then 503. 20 streams per user, then 429. |
| Rate limit | The global rate limit does not apply to the stream path |

## List runs

`GET /api/v1/scans?project_id=<project>` lists runs. The run that started last comes first. `page` and `size` select the page.

These parameters filter and sort the list:

- `target_id`, `status` and `tag`, which can be repeated. `tag` returns the runs that have any of the given run tags. See [Tag runs](scan-tags.md).
- `engine`.
- `search`, with at most 200 characters.
- `severity`, `short`, `added`, `started_from`, `started_to`, `include_focused` and `latest`.
- `sort_by`, which is `started`, `duration`, `status`, `subdomains` or `vulnerabilities`.
- `sort_dir`, which is `asc` or `desc`.

## Errors

| Status | `detail` | What to do |
|---|---|---|
| 404 | `Scan not found.` | Send a run that belongs to the project. |
| 404 | `Command not found.` | Send a command that belongs to the run. |
| 400 | `At least one channel is required.` | Send `channels`. |
| 403 | `No valid channels in request.` | Send `project:<project_id>` or `broadcast`. |
| 429 | `Too many event streams for this user.` | Close one of the 20 streams your account has open. |
| 503 | `Too many event streams.` | Close the streams you do not use. |
| 422 | Validation list | Send `id` and `project_id` as UUIDs. See [Validation errors](errors.md#validation-errors). |

## Where to go next

- [Compare two runs](compare-runs.md): what changed between two runs.
- [Search web assets](search-web-assets.md): the rows behind the counters, with `scan_id`.
- [Errors, limits and counts](errors.md): the limit on streams and the validation list.
