---
title: Secrets in agent answers
description: reNgine does not return secret values to agents over MCP, in Telegram or in Ask. An agent gets the count, kind and location of the secrets, and the server masks credentials in every other answer.
layout: pane
sources:
  - mcp/server.py
  - shared/services/tool_output.py
  - shared/services/issue_tracking/body.py
  - shared/services/scan_resolve.py
  - shared/definitions/ask.py
  - mcp/telemetry.py
  - mcp/result.py
  - api/app/services/ask/tools.py
  - channels/dispatch.py
  - api/app/api/v1/secrets.py
  - tests/api/test_security_mcp_ask.py
  - shared/definitions/access_keys.py
  - api/app/api/result_gates.py
  - shared/definitions/features.py
revised: 2026-12-06
---

Every tool result goes to a model provider outside the instance, so the server refuses the calls that would return secret values, such as API keys and passwords. A scan saves the values, and a signed-in person reads them on the [**Secrets** tab](../../pentesters/secret-mining.md).

| The agent asks for | Result |
|---|---|
| How many secrets a scan found, and whether the dimension was scanned | [`resolve_target`](../../reference/mcp-tools.md#resolve_target) returns the `secrets` row of `data.surface` with `covered` and `count` |
| Leads with counts, such as the exposed values or the new ones | [`surface_brief`](../../reference/mcp-tools.md#surface_brief) with `dimension: "secrets"` |
| Counts by kind, family, provider, state, web asset, subject or target | [`group_assets`](../../reference/mcp-tools.md#group_assets) with `dimension: "secrets"` and `group_by` set to `secret`, `group`, `vendor`, `state`, `host`, `subject` or `target` |
| The values | Refused. These calls answer `Secret values are not returned by tools.`: `query_assets` and `compare_runs` with `dimension: "secrets"`, and `group_assets` with `dimension: "secrets"` and `group_by: "value"`. |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Count secrets { #count-secrets-without-reading-them }

1. **Check the dimension.** Call `resolve_target` with the target. The `secrets` row of `data.surface` reports whether the secret mining stage ran and how many secrets it found. It also has the `scan_id` that the other tools take. `covered: false` means the dimension was not scanned, which is different from a count of 0.
2. **Group them.** Call `group_assets` with `dimension: "secrets"`. Set `group_by: "state"` to count the exposed, public and expired secrets. Set `group_by: "secret"` to count the secrets for each detector, such as `aws_access_key`. Each group comes with the query that selects it in the interface. <span class="rn-ref" data-tab="MCP" data-mark="group">Shown in the pane</span>
3. **Do not ask for the rows.** reNgine refuses `query_assets` with `dimension: "secrets"` before the tool runs. The agent gets a tool error and no rows. The call history records the call as refused. <span class="rn-ref" data-tab="MCP" data-mark="refused">Shown in the pane</span>
4. **Read the values yourself.** Open the `open_in_rengine` link of the group. The HTTP API also returns them to a signed-in session and to an [access key](../../developers/api/authentication.md#access-keys), Read included. `POST /api/v1/secrets/search` returns each row with the start of its `value` followed by `••••••••`, and `GET /api/v1/secrets/{secret_id}` returns the whole value. For an account without the **Secret values** feature, the value is `••••••••`. See [Features](../../pentesters/users.md#features). <span class="rn-ref" data-tab="HTTP API" data-mark="search">Shown in the pane</span>

The states and kinds are the ones the **Secrets** tab shows. The state is `exposed`, `public` or `expired`. The kind is one of the 44 detectors. See [Secret mining](../../pentesters/secret-mining.md).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Secrets</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="group">tools/call group_assets</span></div>

```json
{ "name": "group_assets",
  "arguments": { "target": "example.com", "dimension": "secrets",
                 "group_by": "state" } }
```

<div class="rn-pane-label"><span data-mark="refused">tools/call query_assets · refused</span></div>

```json
{
  "jsonrpc": "2.0", "id": 9, "method": "tools/call",
  "params": {
    "name": "query_assets",
    "arguments": { "target": "example.com", "dimension": "secrets",
                   "query": "is:exposed" }
  }
}
```

<div class="rn-pane-label">result</div>

```json
{
  "jsonrpc": "2.0", "id": 9,
  "result": {
    "content": [{ "type": "text",
                  "text": "Secret values are not returned by tools." }],
    "isError": true
  }
}
```
///

/// tab | HTTP API
<div class="rn-pane-label"><span data-mark="search">request · a signed-in session</span></div>

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar -X POST \
  "$RENGINE/api/v1/secrets/search?project_id=$PROJECT&target_id=$TARGET" \
  -H "Content-Type: application/json" \
  -d '{"q": "is:exposed", "limit": 20}'
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "items": [{
    "fingerprint": "7d2a…",
    "kind": "aws_access_key", "kind_label": "AWS access key",
    "group": "cloud",
    "state": "exposed", "is_secret": true,
    "value": "AKIA••••••••",
    "host": "static.example.com",
    "url": "https://static.example.com/app.js",
    "source": "endpoint_body",
    "sightings": 2, "hosts": 1, …
  }],
  "total": 3,
  "total_capped": false
}
```
///

</div>
</div>

## Masked values { #what-is-masked-in-every-answer }

Before a result leaves the server, reNgine checks `summary` and every string in `data`. It replaces each of the items in this table with `••••••••`.

| Masked | Example of what is replaced |
|---|---|
| The value of a credential header on a recorded command line | The value that a tool got after `-H` or `-header` for `Authorization:`, `Cookie:`, `X-Api-Key:`, or any header with a name like a token, secret, key, session or password |
| Credentials in a URL or a command line | `user:pass@` before a host, `-u user:pass`, and the value of a flag such as `--token`, `--password`, `--api-key` or `-b` |
| A value that one of the 44 secret detectors matches | An AWS access key, a GitHub token, a Stripe key, a private key block, a database URL with a password |
| A provider key, recognized by its format | `sk-…`, `sk_live_…`, `ghp_…`, `glpat-…`, `xox…`, `AKIA…`, `AIza…`, `npm_…`, `SG.…`, and a three-part JSON web token |
| A bearer token | The token after `Bearer ` |
| An assignment or a query parameter with a name like a secret | The value after `token=`, `password=`, `api_key:` or `"secret":`, in a URL, a body or a configuration line |

reNgine masks `summary` and `data`. It does not mask `caveats` and `open_in_rengine`.

## Extracted values of findings

An extracted value is a piece of text that a check copied from a response. Two tools report extracted values, and both hide them when they are credentials.

| Tool | What is hidden |
|---|---|
| [`explain_finding`](../../reference/mcp-tools.md#explain_finding) | `evidence.extracted`, when the template id of the check or one of its tags has a word such as `token`, `secret`, `key`, `apikey`, `credential`, `password`, `exposure`, `disclosure` or `leak`. A check such as `github-token-exposure` reports that it matched, and the mask replaces each value. A version banner that another check extracted stays readable. |
| [`compare_runs`](../../reference/mcp-tools.md#compare_runs) | `was` and `now` of every **Extracted** field change, for every check |

## Telegram and Ask

Telegram, Ask and MCP use the same tool call, so reNgine refuses and masks in the same way on all three. A chat command that would read secret values gets the reply `Secret values are not returned by tools.`

Ask refuses earlier and in more cases, because it writes queries itself. Before Ask calls a tool, it refuses four things with `Secret values are not read through Ask.`:

- A call that the server would refuse.
- A findings query that uses the `extracted` field.
- `group_by: "extracted"` on findings.
- A findings query that reNgine cannot parse.

Ask also refuses a findings query with free text, because a word without a field would search the extracted values too. The message is `Free text in a findings query also searches extracted values. Name a field.` See [Ask](../../pentesters/ask.md).

## Call history { #the-call-history }

The call history also records refused calls. The entry has the tool, the arguments without keys that have a secret-like name, the error `Secret values are not returned by tools.` and the refused mark. The entry is under **Refused or failed** on the agent's history sheet, with **Refused.** and the error. reNgine masks the error text and the arguments before it saves them. See [See what an agent did](capabilities.md#see-what-an-agent-did) and [Limits and errors](limits.md#tool-errors).

## Where to go next

- [Limits and errors](limits.md#untrusted-content): how reNgine flags text written by the target in every answer.
- [Control what an agent can do](capabilities.md#see-what-an-agent-did): the refused calls in the agent's call history.
- [Ask across your attack surface](../../pentesters/ask.md): how Ask applies the same rule earlier, when it writes the queries itself.
