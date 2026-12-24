---
title: Ask about your scan results
description: The Ask routes answer a question about the targets of a project or about one run with an AI model. Each number in the answer is a block, which is a saved query. The answer is a stream of server-sent events.
summary: The Ask routes answer a question about a project or one run with an AI model. Each number in the answer is a saved query.
layout: pane
endpoint: POST /api/v1/ask/estate/threads/{thread_id}/messages
sources:
  - api/app/api/v1/ask.py
  - api/app/api/scope.py
  - api/app/services/ask/service.py
  - api/app/services/ask/estate/service.py
  - api/app/services/ask/estate/scope.py
  - api/app/services/ask/estate/show.py
  - api/app/services/ask/estate/blocks.py
  - api/app/services/ask/estate/starters.py
  - api/app/services/ask/estate/busy.py
  - shared/definitions/ask.py
  - shared/definitions/ai.py
  - shared/models/ask.py
  - api/app/services/ask/software_context.py
  - shared/definitions/access_keys.py
  - api/app/api/features.py
  - shared/definitions/features.py
revised: 2026-12-24
---

The routes are under `/api/v1/ask`, and the question is written in plain words. Ask only reads the scan results. The model runs queries on the scope of the thread, and each block has its query and its count. To answer questions, Ask needs an [AI provider](../../pentesters/ai-providers.md). reNgine counts matches for suggested questions without calling the provider. Opening a thread, asking, editing a block and deleting threads need the **AI** feature. See [Features](../../pentesters/users.md#features). Without it, these routes answer 403 with `AI is not granted to this account.` before any stream starts. Every route under `/api/v1/ask` needs a session. An access key gets 403 `Access keys cannot call this endpoint.`, as [Sign in to the API](authentication.md#refused) lists.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Ask a question { #ask-about-the-estate }

A thread is one conversation. The scope of the thread decides which results the model can read. [What is sent to the AI provider](../../pentesters/ask.md#what-is-sent-to-the-ai-provider) lists what leaves the instance.

1. **Check that Ask is on.** `GET /api/v1/ask/estate/status` reports whether Ask can answer and which provider and model it uses. <span class="rn-ref" data-tab="curl" data-mark="status">Shown in the pane</span>
2. **Open a thread.** Send `POST /api/v1/ask/estate/threads` with a `scope`. The scope is the whole project, up to 500 targets, an organization, a tag, or one run by `scan_id`. The response is 201 with an `EstateThreadRead`. <span class="rn-ref" data-tab="curl" data-mark="thread">Shown in the pane</span>
3. **Ask.** Send `POST /api/v1/ask/estate/threads/{thread_id}/messages` with the question. The answer is a `text/event-stream`. It sends `trace` events for the tools the model runs, `block` events when the model adds a block, and `delta` events with the text. The last event is one `done` event with the saved question, answer and thread. <span class="rn-ref" data-tab="curl" data-mark="ask">Shown in the pane</span>
4. **Open the numbers.** `GET …/blocks` reads every block of the thread with its current rows. `GET …/blocks/{block_id}?offset=` pages through one block. `PUT …/blocks/{block_id}/query` runs a block with a new query in the [query language](../../reference/query/index.md), and saves it. <span class="rn-ref" data-tab="curl" data-mark="blocks">Shown in the pane</span>

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Create, list | | The project |
| `thread_id` | path | UUID | | | A thread of yours |
| `scope.target_ids` | body | array of UUIDs, at most 500 | No | `[]` | Only these targets |
| `scope.organization_id`, `scope.tag_id` | body | UUID or null | No | `null` | Only the targets of this organization or with this tag |
| `scope.scan_id` | body | UUID or null | No | `null` | One run. In such a thread, the model does not get the tools that read other runs. |
| `title` | body | string, at most 80 characters | No | The first question | Thread title |
| `text` | body | string, 1 to 4,000 characters | Yes | | The question. reNgine removes control characters. |
| `about` | body | string or null, at most 500 characters | No | `null` | A block id such as `B2`, or a row as `dimension:value`, that the question is about |
| `intelligent` | body | boolean | No | `false` | `false` selects **Quick answer** (8 tool rounds). `true` selects **Cross-check** (12 tool rounds and a model call for follow-up questions). |
| `pinned` | body | object or null | No | `null` | A block to show before the model answers. It has `dimension`, `query` (at most 2,000 characters) and `title`. |

A body cannot have a field that is not in its schema.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Ask</b><span>acme</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="status">request · status</div>

```bash
curl -b jar "$RENGINE/api/v1/ask/estate/status"
```

<div class="rn-pane-label">response · 200</div>

```json
{ "available": true, "off_reason": null, "off_code": null, "provider": "openai", "model": "…" }
```

<div class="rn-pane-label" data-mark="thread">request · open a thread</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/ask/estate/threads?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"scope": {"tag_id": "'"$TAG"'"}, "title": "External estate"}'
```

<div class="rn-pane-label">response · 201</div>

```json
{
  "id": "5d2b…",
  "project_id": "…",
  "title": "External estate",
  "scope": { "target_ids": [], "organization_id": null, "tag_id": "…", "scan_id": null,
             "label": "external", "targets": 14, "filtered": true, "links": [] },
  "message_count": 0,
  "cost_usd": null,
  "created_at": "2026-11-08T10:02:11Z",
  "last_at": "2026-11-08T10:02:11Z"
}
```

<div class="rn-pane-label" data-mark="ask">request · ask</div>

```bash
curl -b jar -N -X POST \
  "$RENGINE/api/v1/ask/estate/threads/$THREAD/messages" \
  -H "Content-Type: application/json" \
  -d '{"text": "Which admin panels answer without a login?"}'
```

<div class="rn-pane-label">response · 200 text/event-stream</div>

```text
event: trace
data: {"index": 0, "tool": "show_rows", "label": "Web assets: exposure:admin_interface and not is:auth", "status": "running"}

event: block
data: {"block": {"id": "B1", "kind": "rows", "dimension": "web_assets", "query": "exposure:admin_interface and not is:auth", "total": 6, "capped": false, …}, "data": {"id": "B1", "kind": "rows", "total": 6, "rows": [{"name": "grafana.example.com", …}, …], "facts": [{"title": "with findings", "count": 2, …}], …}}

event: trace
data: {"index": 0, "tool": "show_rows", "label": "Web assets: exposure:admin_interface and not is:auth", "status": "done", "rows": 6, "ms": 118, …}

event: delta
data: {"text": "Six web assets show an admin panel with no login [B1]…"}

event: done
data: {"question": {"id": "…", "role": "user", "text": "…", …}, "answer": {"id": "…", "role": "assistant", "text": "…", "blocks": [{"id": "B1", …}], "follow_ups": [{"text": "Which of these carry findings", "query": "exposure:admin_interface and not is:auth and is:vulnerable", "count": 2, …}], "cost_usd": 0.0041, …}, "thread": {"id": "5d2b…", "message_count": 2, …}}
```

<div class="rn-pane-label" data-mark="blocks">request · page a block, then edit it</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/ask/estate/threads/$THREAD/blocks/B1?offset=8"

curl -b jar -X PUT \
  "$RENGINE/api/v1/ask/estate/threads/$THREAD/blocks/B1/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "exposure:admin_interface and not is:auth and is:new"}'
```
///

/// tab | Python
<div class="rn-pane-label">ask and read the blocks</div>

```python
# client: httpx.Client signed in, see Authentication
import json

params = {"project_id": PROJECT}
if not client.get("/ask/estate/status").json()["available"]:
    raise SystemExit("Ask is off")

thread = client.post("/ask/estate/threads", params=params, json={
    "scope": {"scan_id": SCAN},
}).json()

text, blocks = [], {}
with client.stream("POST", f"/ask/estate/threads/{thread['id']}/messages",
                   json={"text": "Which findings are known exploited?"},
                   timeout=None) as stream:
    event = None
    for line in stream.iter_lines():
        if line.startswith("event: "):
            event = line[7:]
        elif line.startswith("data: "):
            data = json.loads(line[6:])
            if event == "error":
                raise RuntimeError(data["message"])
            if event == "delta":
                text.append(data["text"])
            if event == "block":
                blocks[data["block"]["id"]] = data["data"]

print("".join(text))
for block_id, data in blocks.items():
    print(block_id, data["dimension"], data["total"], "rows",
          "(capped)" if data["capped"] else "")
```
///

</div>
</div>

## Routes

| Operation | Takes | Returns |
|---|---|---|
| `GET /status` | | `EstateStatus`: `available`, `off_reason`, `off_code`, `provider`, `model` |
| `GET /starters` | `project_id`, and `target_id` (repeatable), `organization_id`, `tag_id`, `scan_id` | `EstateStarters` with `targets`, `filtered`, `scope_values`, `example` and up to 6 [suggested questions](../../pentesters/ask.md#suggested-questions) in `starters[]` |
| `GET /scans` | `project_id`, `search` (at most 100 characters), `target_id`, `organization_id`, `tag_id` | Up to 40 runs as `EstateScanOption`: `id`, `target`, `engine`, `status`, `scope`, `at`, newest first. These are the runs that a thread about one run can use. |
| `GET /threads` | `project_id` | The caller's threads with at least one message, newest first, at most 60 |
| `POST /threads` | `project_id`, `EstateThreadCreate` | 201, `EstateThreadRead` |
| `GET /threads/{thread_id}` | | `EstateThreadDetail`: `thread` and `messages[]` |
| `DELETE /threads/{thread_id}` | | 204 |
| `POST /threads/{thread_id}/messages` | `EstateQuestion` | The stream |
| `GET /threads/{thread_id}/blocks` | | `BlockData` for every block of the thread, with its current rows |
| `GET /threads/{thread_id}/blocks/{block_id}` | `offset`, 0 to 100,000 | One `rows` block, 8 rows from `offset` |
| `PUT /threads/{thread_id}/blocks/{block_id}/query` | `BlockQueryEdit`: `query`, 1 to 2,000 characters | The block, run with the new query and saved with `edited` `true` |

For `GET /starters`, `targets` counts all targets in scope. Each entry in `starters[]` has a `count` of matching rows. If `capped` is `true`, the count is a lower bound. The `covered` field counts targets with a scan for that result type. A value of `null` means coverage is unknown. For example, `count: 7` and `covered: 235` mean 7 rows matched across 235 checked targets.

A thread belongs to the user who opened it. A request for another user's thread gets `Thread not found.` reNgine removes a thread with no message 15 minutes after it was opened, the next time the user opens a thread.

## Stream events { #the-stream }

The message route answers `200` with `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `Connection: keep-alive` and `X-Accel-Buffering: no`. Each event is `event: <name>` and one `data:` line of JSON.

| Event | `data` | When |
|---|---|---|
| `trace` | `index`, `tool`, `label`, `status`. When the step has ended, it also has the rest of a `TraceStep`: `rows`, `pivot`, `ms`, `detail`, `args`. | A tool call starts, with `status` `running`, and ends, with `done` or `failed` |
| `block` | `block`, an `AnswerBlock`, and `data`, its `BlockData` | The model added a block. It comes right after the `trace` of the tool call that made it. |
| `delta` | `text` | A piece of the answer |
| `done` | `question` and `answer` as `AskMessageRead`, `thread` as `EstateThreadRead` | reNgine saved the answer. This is the last event. |
| `error` | `message` | reNgine refused the question or the answer did not finish. This is the last event. reNgine saves nothing. |

reNgine writes only one answer in a thread at a time. A second question sent while an answer is being written gets the `error` `An answer is being written in this thread. Ask again when it finishes.`

## Blocks

The model adds blocks with three tools: `show_rows`, `show_groups` and `show_cve`. It refers to them in the text as `[B1]`. `show_rows` and `show_groups` take `replaces` with the id of a block of the same answer that has no rows. The new block then takes that id, and the stream sends a second `block` event with the same id. An `AnswerBlock` is saved on a message and describes the query of the block.

| `AnswerBlock` field | Description |
|---|---|
| `id` | `B1`, `B2` and so on in the order the blocks were added, unique in the thread |
| `kind` | `rows`, `groups` or `cve` |
| `dimension`, `query` | The query, in the query language of the dimension |
| `group_by` | For `groups`, the group key |
| `cve` | For `cve`, the CVE id |
| `title`, `total`, `capped` | The title, and the count at the time the block was made |
| `about` | The block or row that the question was about |
| `edited` | The query was changed with `PUT …/query` |
| `cause_key` | The group key whose largest group explains the set |
| `sort`, `order` | For `rows`, the ranking and `desc` or `asc`. A block with no `sort` has the default order of the search. |
| `top` | For `rows`, the number of rows that the block opens with, from 1 to 20. Without it, a block opens with 8 rows. |

`BlockData` is the content of a block at the time it is read.

| `BlockData` field | Description |
|---|---|
| `id`, `kind`, `dimension` | The same as on the block |
| `total`, `capped` | The current count, capped at 10,000 |
| `rows[]` | For `rows`, 8 rows, or `top` rows, in the form that the search of the dimension returns. A row of a ranked block has the ranking value in `_ranked`. |
| `ranked` | For a ranked block, `label`, `kind` (`number`, `date`, `bytes` or `percent`), `order` and `fixed`. `fixed` is true for a ranking that has one direction. |
| `groups[]` | For `groups`, up to 12 `BlockGroup`: `value`, `label`, `count`, `query` |
| `covered` | For `rows` and `groups`, the number of targets with a scan for this result type, or `null` if unknown |
| `record` | For `cve`, the CVE record |
| `scope_values` | The targets, organization or tag that the thread is limited to |
| `error` | reNgine could not parse the query, or the database refused it |
| `causes` | The groups that contain a large share of the rows: `key`, `one`, `many`, `prep`, `total_groups`, `groups[]` of `BlockCause` |
| `facts[]` | Facts about the rows, each with a count, such as `known exploited` or `new in the latest scans`. Each fact has `title`, `question`, `query`, `count`, `capped`. |
| `reading[]` | The query in a form a person can read, with one `ReadToken` for each clause: `kind`, `text`, `field`, `op`, `negated`, `hint` |
| `scope_total`, `scope_capped` | The rows of the dimension in the whole scope |

An answer adds at most 6 blocks, and a thread has at most 60. `follow_ups[]` on the answer are suggested next questions. reNgine builds them from the largest group of each block of the answer, newest block first. It keeps up to 4 that return rows. Each one has its `dimension`, `query`, `count` and `capped`.

## Ask about one finding, web asset or software CVE { #per-finding-ask }

Ask can also answer questions about one finding, one web asset or one software CVE. It uses the evidence of that row as context. [Findings and triage](../../pentesters/findings.md#ask) shows this in the interface. The table lists these routes. They are under `/api/v1/ask`.

| Operation | Takes | Returns |
|---|---|---|
| `GET /brief/{vulnerability_id}` | The scope of a vulnerabilities search: `scan_id` or `project_id`, `target_id`, `organization_id`, `tag_id` | `AskBrief`: `verdict`, `label`, `facts[]`, `available`, `off_reason`, `model`, `starters[]` |
| `GET /brief/web-asset` | `scan_id`, `name`, `project_id` | `AskBrief` for the web asset |
| `GET /brief/software` | `scan_id`, `fingerprint`, `project_id` | `AskBrief` for the software CVE. The `verdict` is `inferred`. 404 `Software CVE not found.` when the run has no such match. |
| `GET /threads` | `target_id`, `asset_key`, `dimension` | The caller's threads about the asset, as `AskThreadRead` |
| `POST /threads` | `project_id`, `AskThreadCreate`: `target_id`, `dimension`, `asset_key`, `title` | 201, `AskThreadRead` |
| `DELETE /threads` | `target_id`, `asset_key`, `dimension` | `{"deleted": n}` |
| `GET /threads/{thread_id}`, `DELETE /threads/{thread_id}` | | `AskThreadDetail`, 204 |
| `POST /threads/{thread_id}/messages` | `AskQuestion`: `text`, `scan_id` | The stream, with `trace`, `delta`, `done` and `error` events |

`dimension` is `vulnerabilities` (the default), `web_assets` or `software`. `asset_key` is the fingerprint of the finding, the name of the web asset or the `fingerprint` of the software CVE. A finding, web asset or software CVE keeps at most 12 threads for each user. An answer about a web asset or a software CVE has no suggested decision.

## Limits

The table lists the limits of Ask over the API. [Ask across your attack surface](../../pentesters/ask.md#limits) lists them for the interface.

| Limit | Value |
|---|---|
| Question | 1 to 4,000 characters |
| Questions per user | 10 a minute, 200 a day |
| Blocks | 6 an answer, 60 a thread |
| Threads per user and project | 300 |
| Threads listed, runs listed by `GET /scans` | 60, 40 |
| Targets in a scope | 500 |
| Rows on a block page, groups in a block | 8, 12 |
| Tool rounds | 8, or 12 with `intelligent` |
| Answer | 12,000 characters |
| Follow-ups | 4 |
| Block query, block title | 2,000, 120 characters |

## Errors

When reNgine refuses a question after the stream starts, it sends one `error` event and the stream ends. Before the stream starts, and on the other routes, reNgine answers with a status and a `detail`. A 422 `detail` is a list in the same form as a request validation error.

| Where | `message` or `detail` | What to do |
|---|---|---|
| `error` event | `AI is switched off.`, `No AI provider is in use.`, `No AI provider key is set.`, `The AI provider is not supported.`, `Ask is switched off in AI settings.` | Set up a provider and turn Ask on. See [AI providers](../../pentesters/ai-providers.md). |
| `error` event | `Too many questions. Wait a minute.` | This user asked more than 10 questions in a minute. Wait and ask again. |
| `error` event | `200 questions a day reached. Ask again tomorrow.` | This user has used all the questions for today. |
| `error` event | `An answer is being written in this thread. Ask again when it finishes.` | Wait for the `done` event of the earlier question. |
| `error` event | `The thread lock is unavailable. Check that the redis service is running.` | Redis is down. Start it. |
| `error` event | `The model returned no answer.` | Ask again. |
| `error` event | `Ask did not complete. Check the api log.` | The answer failed. Look at the log of the api service. |
| `error` event | A provider error message | The AI provider refused or failed. |
| 403 | `AI is not granted to this account.` | Ask an administrator to grant **AI**. On the routes that stream an answer, reNgine sends it before the stream starts. |
| 404 | `Project not found.`, `Thread not found.`, `Block not found.`, `Target not found.`, `Finding not found.`, `Web asset not found.` | Send a thread of the caller, a block of the thread, or an asset of the project. |
| 409 | `Thread limit of 300 reached. Delete a thread to start another.` | Delete a project-wide thread. For one finding, the limit is 12. |
| 422 | `[{"loc": ["body", "scope"], "msg": "The scan in the scope is not in this project.", "type": "value_error"}]` | The message can also be `A target in the scope is not in this project.`, `The organization in the scope is not in this project.` or `The tag in the scope is not in this project.` On `GET /starters` the `loc` is `["query"]`. |
| 422 | `[{"loc": ["path", "block_id"], "msg": "A CVE block has no query.", "type": "value_error"}]` | Only a `rows` or `groups` block can be edited. |
| 422 | `[{"loc": ["body", "query"], "msg": "<the query error>", "type": "value_error"}]` | reNgine could not parse the new query, or refused it. The block keeps its old query. |
| 422 | `[{"loc": ["query", "dimension"], "msg": "Ask is not offered on that dimension.", "type": "value_error"}]` | On the routes for one finding, web asset or software CVE, send `vulnerabilities`, `web_assets` or `software`. |
| 422 | Validation list | The request has an empty `text`, a field outside the schema, more than 500 targets, or a `block_id` that is not `B` and one or two digits. The `loc` has the field. |

## Where to go next

- [Search web assets](search-web-assets.md): the route that runs the query of a block, with the same scope parameters.
- [Investigate a finding](investigate.md): the other agent route. It works on one finding and sends traffic only after approval.
- [Errors, limits and counts](errors.md#query-errors): the query errors that a block reports in `error`.
