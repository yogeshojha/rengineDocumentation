---
title: Investigate a finding
description: POST /api/v1/investigate/run starts the Investigate agent on one finding. The agent reads the stored evidence, proposes checks and records a verdict. The API sends its steps as server-sent events.
layout: pane
endpoint: POST /api/v1/investigate/run
sources:
  - api/app/api/v1/investigate.py
  - api/app/services/investigate/service.py
  - api/app/services/investigate/tools.py
  - shared/models/investigate.py
  - shared/models/ask.py
  - shared/definitions/investigate.py
  - shared/definitions/ai.py
  - shared/definitions/launch.py
  - shared/services/credential_access.py
  - shared/models/instance_settings.py
  - shared/definitions/access_keys.py
  - api/app/api/features.py
  - shared/definitions/features.py
revised: 2026-12-06
---

Investigate is an AI agent in reNgine that checks whether one finding is real. The stored evidence is the request, the response and the matcher of the finding. To send traffic to a host, the agent makes a plan, and every plan waits for approval through `POST /api/v1/investigate/approve`. Investigate needs an AI provider, set up under [AI providers](../../pentesters/ai-providers.md). Every route needs the **AI** feature, and approve also needs **Scanning**. See [Features](../../pentesters/users.md#features). Without a feature it needs, a route answers 403 with `AI is not granted to this account.` or `Scanning is not granted to this account.` Every route under `/api/v1/investigate` needs a session. An access key gets 403 `Access keys cannot call this endpoint.`, as [Sign in to the API](authentication.md#refused) lists.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Investigate a finding

When the stored evidence is not enough for a verdict, the agent proposes a plan. A plan either replays the finding's own check against the same host, or runs another check, chosen by name, on a host that is in scope.

1. Call `GET /api/v1/investigate/brief`. It reports whether Investigate is available and which model answers. It also returns the investigation that is already stored for the finding, if there is one. <span class="rn-ref" data-tab="curl" data-mark="brief">Shown in the pane</span>
2. Send the run and the finding's fingerprint to `POST /api/v1/investigate/run`. The response is a `text/event-stream`. It has a `trace` event for each tool step and `delta` events with the rationale as the agent writes it. The last event is one `done` event with the finished `InvestigationRead`. <span class="rn-ref" data-tab="curl" data-mark="run">Shown in the pane</span>
3. The `done` event lists the `plans`. Send the ids of the plans to run to `POST /api/v1/investigate/approve`. Each one becomes a focused run against the plan's host with the plan's check. `POST /api/v1/investigate/decline` rejects the plans in its body. <span class="rn-ref" data-tab="curl" data-mark="approve">Shown in the pane</span>

This table lists the parameters of the four routes:

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | The project. Every route needs it. |
| `scan_id` | query, body | UUID | Brief, run | | The run in which the finding was found |
| `fingerprint` | query, body | string, 1 to 500 characters | Brief, run | | The finding's fingerprint, from [Search vulnerabilities](search-vulnerabilities.md). |
| `plan_ids` | body | array of UUIDs, 1 to 64 | Approve, decline | | The plans to approve or decline. They must all belong to one investigation. |

The run body is an `InvestigateRequest` and accepts no other field. There is one investigation for each finding and target. A second run of the agent points the investigation at the run in the request, sets the verdict back to `pending` and removes the plans that were still `proposed` or `refused`.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Investigate</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="brief">request · brief</div>

```bash
curl -b jar "$RENGINE/api/v1/investigate/brief?project_id=$PROJECT\
&scan_id=$SCAN&fingerprint=$FINGERPRINT"
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "investigation": null,
  "available": true,
  "off_reason": null,
  "model": "…"
}
```

<div class="rn-pane-label" data-mark="run">request · run</div>

```bash
curl -b jar -N -X POST "$RENGINE/api/v1/investigate/run?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"scan_id": "'"$SCAN"'", "fingerprint": "'"$FINGERPRINT"'"}'
```

<div class="rn-pane-label">response · 200 text/event-stream</div>

```text
event: trace
data: {"index": 0, "tool": "explain_finding", "label": "Explain finding", "status": "running"}

event: trace
data: {"index": 0, "tool": "explain_finding", "label": "Explain finding", "status": "done", "rows": 1, "ms": 42, …}

event: delta
data: {"text": "The response carries the matcher string in a 200 body…"}

event: trace
data: {"index": 3, "tool": "propose_replay", "label": "Replay the check", "status": "running"}

event: done
data: {"id": "0c4a…", "verdict": "needs_person", "verdict_label": "Needs a person", "verified": false, "plans": [{"id": "7e2f…", "kind": "replay", "state": "proposed", …}], …}
```

<div class="rn-pane-label" data-mark="approve">request · approve</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/investigate/approve?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"plan_ids": ["7e2f…"]}'
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "id": "0c4a…",
  "verdict": "needs_person",
  "requests_spent": 3,
  "plans": [
    {
      "id": "7e2f…",
      "kind": "replay",
      "kind_label": "Replay the check",
      "template_id": "CVE-2024-12345",
      "host": "https://staging.example.com/",
      "state": "running",
      "state_label": "Running",
      "request_count": 3,
      "approved_at": "2026-11-08T10:24:51Z",
      "launched_scan_id": "9b1e…",
      "result": null,
      …
    }
  ],
  …
}
```
///

/// tab | Python
<div class="rn-pane-label">run, then approve every replay</div>

```python
# client: httpx.Client signed in, see Authentication
import json

params = {"project_id": PROJECT}
brief = client.get("/investigate/brief", params={
    **params, "scan_id": SCAN, "fingerprint": FINGERPRINT,
}).json()
if not brief["available"]:
    raise SystemExit(brief["off_reason"])

done = None
with client.stream("POST", "/investigate/run", params=params,
                   json={"scan_id": SCAN, "fingerprint": FINGERPRINT},
                   timeout=None) as stream:
    event = None
    for line in stream.iter_lines():
        if line.startswith("event: "):
            event = line[7:]
        elif line.startswith("data: "):
            data = json.loads(line[6:])
            if event == "error":
                raise RuntimeError(data["message"])
            if event == "done":
                done = data

print(done["verdict_label"], "-", done["rationale"])
replays = [p["id"] for p in done["plans"]
           if p["state"] == "proposed" and p["kind"] == "replay"]
if replays:
    inv = client.post("/investigate/approve", params=params,
                      json={"plan_ids": replays}).json()
    for p in inv["plans"]:
        print(p["state_label"], p["template_id"], p["launched_scan_id"])
```
///

</div>
</div>

## Event stream { #the-stream }

The run returns `200` with `Content-Type: text/event-stream` and these headers: `Cache-Control: no-cache`, `Connection: keep-alive`, `X-Accel-Buffering: no`. Each event is an `event: <name>` line followed by one `data:` line of JSON. There are four event names:

| Event | `data` | When |
|---|---|---|
| `trace` | `index`, `tool`, `label` and `status`. After the step ends, it also has the rest of a `TraceStep`: `rows`, `pivot`, `ms`, `detail`, `args`. | Once when a tool call starts, with `status` `running`. Once more when it ends, with `done` or `failed`. `index` is the position of the step in `trace`. |
| `delta` | `text` | A piece of the rationale, sent while the model writes it |
| `done` | An `InvestigationRead` | The run finished and reNgine stored the investigation. This is the last event. |
| `error` | `message` | The run was refused or did not finish. This is the last event. When the run is refused before the agent starts, reNgine stores nothing. When the run fails later, reNgine keeps the investigation with verdict `pending` and the plans proposed so far. |

Most tools the agent calls only read data. Three tools change the investigation: `propose_replay`, `propose_check` and `conclude`. A proposed plan appears in `plans` of the `done` event with `state` `proposed`. When a rule blocks the plan, its `state` is `refused` and it has a `refusal_reason`.

## Verdicts

`verified` is `true` for `reproduced` and `confirmed`, and `verified_at` is the time of the verdict.

| `verdict` | Label | Meaning |
|---|---|---|
| `pending` | Open | There is no verdict yet. |
| `reproduced` | Reproduced | The check ran again and matched. |
| `confirmed` | Confirmed from evidence | The stored evidence is enough to prove the finding. |
| `not_reproduced` | Not reproduced | The check ran again and did not match. |
| `false_positive` | False positive | The stored evidence shows that the match is wrong. |
| `needs_person` | Needs a person | To verify the finding, someone must do a step that the agent does not do. |

When the agent does not reach a verdict, reNgine stores the run as `needs_person`. [Find verified findings](../../pentesters/investigate.md#query) shows the query that finds findings by verdict.

## Plans

Each plan is a `PlanRead` object in `plans`. It has these fields:

| Field | Description |
|---|---|
| `id` | The id that approve and decline take |
| `kind`, `kind_label` | `replay` (Replay the check) runs the finding's own check on the host where it was found. `check` (Run a check) runs another check, chosen by name, on an in-scope host that the agent's reasoning pointed to. |
| `template_id`, `template_name` | The check |
| `host` | The host the check runs against |
| `reason` | Why the agent proposes the plan, in at most 280 characters |
| `state`, `state_label` | `proposed`, `refused`, `approved`, `running`, `done`, `declined` or `failed` |
| `refusal_reason`, `refusal_label` | Why a `refused` plan cannot run. See the next table. |
| `request_count` | The number of requests the check sends |
| `approved_by`, `approved_at` | Who approved it and when |
| `launched_scan_id` | The focused run that runs the plan |
| `result`, `result_label` | `reproduced` (Reproduced), `not_reproduced` (Not reproduced) or `error` (Did not run). Set after the run ends. |

reNgine refuses a plan when one of these rules applies, whoever proposed it.

| `refusal_reason` | Label | Meaning |
|---|---|---|
| `intrusive` | Tagged intrusive | The check is tagged intrusive. Only a person can run it. |
| `dos` | Tagged for denial of service | The check is tagged for denial of service. |
| `fuzz` | Fuzzes the target | The check fuzzes parameters. Only a person can run it. |
| `callback` | Needs a callback | The check needs a callback listener to prove the result, and none is configured. |
| `credentials` | Sends credentials | The check signs in to the target. |
| `out_of_scope` | Host is not under this target | The host does not belong to the finding's target. |
| `requests` | Sends too many requests | The check sends more requests than a replay is allowed to send. |
| `budget` | Request budget is spent | The investigation has used all of its request budget. |

On approve, reNgine starts one [focused run](../../pentesters/focused-rescans.md) for each plan. The focused run is set up like this:

- Its parent is the investigated run.
- Its seed is the plan's host.
- It uses the scan engine and the scan context of the parent.
- Its vulnerability stage runs only the plan's check.

The plan moves to `running` and gets a `launched_scan_id`. `requests_spent` on the investigation grows by the cost of the plan. reNgine skips, without an error, the plans in `plan_ids` that are not `proposed` and the plans that belong to a different investigation than the first plan. On decline, `proposed` plans change to `declined`.

## Limits { #budgets }

| Limit | Value |
|---|---|
| Requests the check of one plan can send | 10 |
| Requests one investigation can spend on all its approved plans | 40 |
| Plans one investigation can propose | 8 |
| Tool rounds, tool calls per round | 8, 3 |
| Runs per user | 6 a minute |
| Rationale | 2,000 characters |
| Plan reason | 280 characters |
| Known-exploited findings the replay rule starts per run | 25 |

The replay rule is the instance setting `investigate_replay_kev`. It is off by default. [Replay known exploited findings without approval](../../pentesters/investigate.md#replay-rule) describes it. When it is on, reNgine starts investigations of known-exploited findings without a request. These investigations have `by_rule` `true` and `started_by` `null`.

## Response

The brief, approve and decline routes, and the `done` event, return the objects below. An `InvestigateBrief` has these fields:

| Field | Type | Description |
|---|---|---|
| `investigation` | `InvestigationRead` or null | The stored investigation of the finding, if there is one |
| `available` | boolean | `true` when Investigate can run |
| `off_reason` | string or null | Why Investigate cannot run. See [Errors](#errors). |
| `model` | string or null | The model that answers, when Investigate is available |

An `InvestigationRead` has these fields:

| Field | Type | Description |
|---|---|---|
| `id`, `target_id`, `scan_id` | UUID | The investigation, its target and the run it read last |
| `dimension`, `fingerprint` | string | `vulnerabilities` and the finding's fingerprint |
| `verdict`, `verdict_label`, `verified`, `verified_at` | | See [Verdicts](#verdicts) |
| `rationale` | string or null | The agent's reasoning, in at most 2,000 characters |
| `trace[]` | array of `TraceStep` | Every tool step: `tool`, `label`, `status`, `rows`, `pivot`, `ms`, `detail`, `args` |
| `by_rule`, `started_by` | boolean, UUID or null | Whether the replay rule started it, and the user who started it |
| `requests_spent` | integer | The requests that approved plans have spent, out of the budget of 40 |
| `model`, `cost_usd` | string or null, number or null | The model and the total cost of all runs |
| `plans[]` | array of `PlanRead` | See [Plans](#plans) |
| `created_at`, `updated_at` | date-time | |

## Errors

Before the stream starts, the run route checks the request body, the project, the run and the **AI** feature. A refusal from these checks is a status and a `detail`, as on the other HTTP routes. It is 422 for the body, 404 `Project not found.` or `Scan not found.`, or 403 `AI is not granted to this account.` The other refusals of the run and every failure during it arrive as one `error` event, and then the stream ends. For a 422, `detail` is a list in the request validation format.

| Where | `message` or `detail` | What to do |
|---|---|---|
| `error` event | `AI is switched off.`, `No AI provider is in use.`, `No AI provider key is set.`, `The AI provider is not supported.`, `Investigate is switched off in AI settings.` | Set up a provider and turn Investigate on. See [AI providers](../../pentesters/ai-providers.md). |
| `error` event | `Too many investigations. Wait a minute.` | This user started more than 6 runs in a minute. Wait a minute. |
| `error` event | `Finding not found in that scan.` | Send the fingerprint of a finding that is in `scan_id`. |
| `error` event | `Investigate did not complete. Check the api log.` | The run failed. Look at the log of the api service. |
| `error` event | A provider error message | The AI provider refused or failed. |
| 404 | `Investigation not found.` | None of the `plan_ids` is a plan of an investigation in `project_id`. |
| 404 | `Scan not found.` | On the run and the brief, `scan_id` is unknown or not in `project_id`. The run answers this before the stream starts. On approve, the investigated run no longer exists. |
| 403 | `AI is not granted to this account.`, `Scanning is not granted to this account.` | The account does not hold a feature the route needs. Every route needs **AI**, and approve also needs **Scanning**. Ask an administrator to grant it. |
| 403 | `Context {name} carries credentials. Its creator or an administrator can launch with it.` | The scan context of the run has credentials that the user is not allowed to launch with. This is the [credential launch rule](../../pentesters/users.md#credential-launch-rule). Ask its creator or an administrator to approve. |
| 422 | Validation list | A body field that is not in the schema, a `fingerprint` shorter than 1 or longer than 500 characters, or `plan_ids` that is empty or has more than 64 ids. `loc` has the field. |

The brief returns the same `off_reason` values when `available` is `false`.

## Where to go next

- [Search vulnerabilities](search-vulnerabilities.md): the fingerprint of a finding and its `verified` state.
- [Follow a scan](get-scan.md): the status of the focused run that an approved plan started.
- [Errors, limits and counts](errors.md): the validation list and the rate limits that apply to these routes.
