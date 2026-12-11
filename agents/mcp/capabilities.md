# Control what an agent can do

> A key sets what an agent can read and change in reNgine, which projects it can use and when it expires. Administrators create, edit and turn off keys on the **Agents** page.

Applies to reNgine 3.0.0. Sources: `mcp/capabilities.py`, `mcp/service.py`, `mcp/models.py`, `mcp/settings.py`, `mcp/limits.py`, `mcp/telemetry.py`, `mcp/context.py`, `mcp/tools/_scope.py`, `mcp/tools/start_scan.py`, `mcp/transport.py`, `mcp/server.py`, `shared/utils/bearer.py`, `api/app/api/v1/mcp.py`, `frontend/src/routes/(app)/agents/+page.svelte`, `frontend/src/lib/components/agents/`, `frontend/src/lib/components/access/ladder-pick.svelte`, `frontend/src/lib/types/mcp.ts`, `frontend/src/lib/utilities/mcp.ts`, `frontend/src/lib/stores/mcp.svelte.ts`, `mcp/registry.py`, `mcp/errors.py`, `mcp/tools/manage_targets.py`, `mcp/tools/record_triage.py`, `mcp/tools/scan_runs.py`, `mcp/tools/focused_rescan.py`, `shared/definitions/features.py`. Revised 2026-12-06.

Each agent connects to reNgine with a key. A key has up to four capabilities, which are read, plan, write and launch.

The instance also has a ceiling, which is the highest access that any key can have. In the ceiling, launch is off by default. reNgine records the changes an agent makes with a key under the administrator who created the key.

The access, the project and the expiry are set when you [create the key](https://rengine.wiki/agents/mcp/connect.md#add-an-agent). The access can be changed and the key turned off at any time.

## Capabilities

A capability is one group of things an agent can do.

The interface uses the word key, and it calls the client that has the key an agent. The protocol messages and the HTTP API use the word token for the same key.

| Capability | Label | What the agent can do | Reach line | Tools | Ceiling default |
|---|---|---|---|---|---|
| `read` | **Read** | Query assets, services, endpoints, findings and coverage. | **Reads** | 16 tools: `resolve_target`, `surface_brief`, `describe_query_language`, `list_targets`, `list_projects`, `list_engines`, `list_contexts`, `scan_status`, `query_assets`, `group_assets`, `what_changed`, `compare_runs`, `cve_exposure`, `domain_posture`, `explain_finding`, `scan_coverage` | On. Every key has it. |
| `plan` | **Plan** | Resolve a scan plan without running it. | **Reads and plans scans** | `plan_scan` | On |
| `write` | **Write** | Add, change and delete targets. Record triage decisions. | **Reads and changes targets and triage** | `add_target`, `update_target`, `delete_target`, `record_triage` | On |
| `launch` | **Launch** | Start, pause, resume and cancel scans and focused rescans. | **Launches scans** | `start_scan`, `focused_rescan`, `pause_scan`, `resume_scan`, `cancel_scan` | Off |

`launch` is the only capability that sends traffic to targets, and reNgine marks it as reaching targets. The tools that send traffic are `start_scan`, `resume_scan` and `focused_rescan`. A `start_scan` at passive intensity sends no traffic.

Two tools depend on `write`:

- `start_scan` can add a target that is not in the project yet, but only when the key also has `write` and the account holds **Target editing**.
- `delete_target` is part of `write`. It is the only tool marked `destructiveHint`.

Every tool is listed in [Tools](https://rengine.wiki/agents/mcp/tools.md) and in the [MCP tools reference](https://rengine.wiki/reference/mcp-tools.md).

`tools/list` returns only the tools that the capabilities of the key allow. A call to any other tool gets JSON-RPC error `-32002` with `This token lacks the <capability> capability.` The call history records that call as refused.

Each `write` and `launch` tool also needs an account [feature](https://rengine.wiki/pentesters/users.md#features). A key acts for an administrator, who holds every feature. A remote control chat and Ask act for their own account. `tools/list` leaves out the tools that account cannot use. A call to one of them gets JSON-RPC error `-32002` with `{Feature} is not granted to this account.`, and the call history records it as refused.

| Tools | Feature |
|---|---|
| `add_target`, `update_target` | **Target editing** |
| `delete_target` | **Deletion** |
| `record_triage` | **Triage** |
| `start_scan`, `focused_rescan`, `pause_scan`, `resume_scan`, `cancel_scan` | **Scanning** |

## Choose the access

**Access** in the connect sheet sets the access. The key gets the selected level and every capability below that level, as long as the ceiling allows it. The default is **Plan**, which gives `read` and `plan`.

In the HTTP API, `capabilities` is a list. reNgine stores any set of capabilities it receives. It adds `read` and removes names it does not know.

**Edit access** on the agent's row changes **Project** and **Access**. The sheet does not change the name or the expiry of a key. A revoked or expired key has no **Edit access**.

## Instance ceiling

The ceiling is the highest access that any key can have. Select **Settings** on the **Agents** page to open **Agent settings**. The switches are under **Ceiling**, one for each capability.

| Capability | Switch | Default |
|---|---|---|
| Read | You cannot change it. It is marked **required**. | On |
| Plan | **Allow Plan** | On |
| Write | **Allow Write** | On |
| Launch | **Allow Launch**. It has a warning icon with the label **Reaches targets**. | Off |

reNgine checks the ceiling on every request, so a change to the ceiling also applies to keys that already exist.

| What happens | Result |
|---|---|
| An agent sends a request | The key works with the capabilities stored for it, limited by the ceiling at that moment. The key always has `read`. |
| You create or edit a key above the ceiling | reNgine refuses with `<Label> is switched off for this instance. Raise the ceiling first.` |
| You lower the ceiling | Every key that was above the new ceiling loses the capabilities that are now off. |
| You raise the ceiling | Keys keep the capabilities stored for them. If a key lost a capability when the ceiling was lowered, give it back with **Edit access**. |

## Project scope

A key belongs to one project or to **Every project**. A key for one project can use every target in that project. A key for **Every project** can use every active project. The projects and targets a key can use are called its scope.

This table shows what reNgine does when a tool call mentions a target or a project.

| Case | Result |
|---|---|
| A tool call gives a target | reNgine looks for the target inside the key's scope. It searches by value, by id, or by a part of the value that matches only one target. |
| A tool accepts `project_id` and the call does not send it | reNgine uses the key's project. For **Every project**, it uses the only active project. |
| Several projects are in scope and the call has no `project_id` | Tool error `Pass project_id. This token can see several projects: <name (id)>, …`. The error lists up to 8 projects. |
| The `project_id` is outside the scope | Tool error `The project is out of scope.` |
| The scope has no targets at all | Tool error `No targets in scope.` |
| The key's project is deleted | reNgine refuses every request with `The token's project was deleted.` |

## Issuer

Each key acts for the administrator who created it, who is called the issuer. The key works only while the issuer's account is active and is still an administrator. If you deactivate that account or remove its administrator role, reNgine refuses the key with `The token's issuer is not an active administrator.` A password change does not affect the key.

The **Issued by** column of the **Agents** table shows the issuer. When the issuer is no longer an active administrator, the name is grey and its hint reads `Not an active administrator. The key is refused.` When the account was deleted, the column reads **Deleted user**.

When an agent uses a key to start a scan or a rescan, change a target or record a triage decision, reNgine records the issuer as the person who did it.

The results of `start_scan`, `pause_scan`, `resume_scan`, `cancel_scan`, `record_triage` and `delete_target` show the name of the key in a caveat, which is a short note in the result. One caveat is `Started by claude-code.` The others have the same form. They are `Paused by …`, `Resumed by …`, `Stopped by …`, `Recorded by …` and `Deleted by …`.

## Key format

| Property | Value |
|---|---|
| Format | `rngmcp_` followed by 48 lowercase hexadecimal characters. That is 55 characters in total. |
| Made from | 24 random bytes |
| What reNgine stores | The SHA-256 hash of the key. It also stores a short prefix for display, which is `rngmcp_` and the first 8 hexadecimal characters. |
| When you see it | Once, in the connect sheet and in the `secret` field of the create response |
| How to send it | `Authorization: Bearer <key>`. reNgine also accepts the key alone, without `Bearer`. |

If a value has a different prefix or length, reNgine refuses it before it looks anything up.

## Expiry

The expiry is chosen when the key is created.

| Choice | Days |
|---|---|
| **In 7 days** | 7 |
| **In 30 days** | 30, the default |
| **In 90 days** | 90 |
| **In a year** | 365 |
| **Never** | No expiry |

In the HTTP API, `expires_in_days` accepts a number from 1 to 365, or `null` for no expiry. The default is 30. reNgine refuses an expired key with `The token expired.`

## Rotate a key

reNgine cannot change the secret of a key that exists. To rotate a key, replace it in these steps:

1. Create a new key with the same project and access.
2. Change the client so it uses the new key, and check that its first call works.
3. Select **Cut access** on the row of the old agent.

## Cut access and delete

**Cut access** revokes a key, and the key stops working. **Delete** removes the row of a revoked or expired key.

| Action | Where | Confirmation | Result |
|---|---|---|---|
| **Cut access** | The row menu of a key that still works | **Cut access**: `Agent {name} is disconnected and key {prefix}… stops working.` | reNgine revokes the key and closes its live sessions. The row shows **Key revoked**. |
| **Delete** | The row menu of a revoked or expired key | **Delete agent**: `Agent {name} and its key are removed.` | reNgine removes the row. |

reNgine refuses a revoked key with `The token was revoked.`

## Keys per instance

An instance can have at most 50 keys that are not revoked. Expired keys count toward the 50 until you cut their access or delete them. When you reach the limit, **Connect an agent** is turned off and shows **Limit of 50 agents reached.** The HTTP API answers `The instance has 50 agents. Revoke one first.`

## Rate limit

The rate limit is the number of calls each agent can make in one minute.

| Setting | Value |
|---|---|
| Where | **Agent settings**, **Rate limit**, **calls per minute, per agent** |
| Default | 120 |
| Range | 1 to 10,000 |
| What counts | Every JSON-RPC request made with the key. This includes `initialize`, `tools/list` and `ping`. |
| Window | 60 seconds, starting at the first request of the window |
| Over the limit | JSON-RPC error `-32002`, `Rate limit exceeded. Retry in a minute.` |

reNgine does not apply the limit while it cannot reach Redis. For the other limits on the HTTP endpoint, see [Limits and errors](https://rengine.wiki/agents/mcp/limits.md).

## The Agents table

Each row of the table on the **Agents** page starts with a presence dot. Under the agent name, a usable key shows the client name and version of its last request, or the key prefix when it is unused.

This table lists what the dot and the line under the name mean.

| What the row shows | Meaning |
|---|---|
| Coloured dot | The agent sent a request in the last minute |
| Faded coloured dot | The last request was between one and five minutes ago |
| Grey dot | The agent sent no request in the last five minutes |
| **Key expired** under the name, and the row is grey | The key has expired |
| **Key revoked** under the name, and the row is grey | Someone cut the access |

The page refreshes every 10 seconds while it is visible.

## Call history

The call history lists every tool call an agent made. To open it, select the name of an agent, or select **History** in its row menu.

| Part | What it shows |
|---|---|
| Filters | **All**, **Changes**, **Refused or failed**, each with a count. **Changes** are successful calls of `write` and `launch` tools. |
| Session | The calls of one agent and client that are at most five minutes apart. It shows the day, the time, the client, **{n} calls** and the duration. It also shows the number of changes and failures. |
| Call | The time to the second, the tool title and the arguments. Then the result summary, or **Refused.** with the error. Then the tool name. A change also shows **· changed data** or **· sent traffic**. |
| **Open** | Opens the `open_in_rengine` link of the result in the interface |

The history records every tool call. This includes calls to unknown tools, calls refused for a missing capability or feature, calls with invalid arguments, tool errors and successful calls.

The history also records these three cases, and it marks each of them as refused:

- A `tools/call` that the rate limit stopped. Its error is `Rate limit exceeded. Retry in a minute.`
- A call that reNgine refused because it would return secret values. Its error is `Secret values are not returned by tools.`
- A chat command that the channel refused.

The history does not record `initialize`, `tools/list` and `ping`.

The arguments line has at most 200 characters. reNgine leaves out arguments whose names contain `token`, `secret`, `password`, `header`, `cookie`, `auth` or `key`. It also removes URL query strings and masks the secrets it detects.

The instance keeps the newest 200 tool calls in Redis. This one list holds the calls from MCP keys, remote control chats and Ask conversations. The list expires seven days after the last call. The history sheet shows only the MCP calls from this list.

## Tools sheet

**Tools** on the **Agents** page lists every tool, grouped by capability. Each group shows the number of tools and an estimate of the context tokens they use.

## Agent settings

**Settings** on the **Agents** page opens **Agent settings**. It has **Start server** or **Stop server** under **Server**, the **Ceiling** switches and the **Rate limit**. Stopping the server disconnects every agent. When agents are connected, **Stop server** asks for confirmation first.

## HTTP API

The endpoints in this table create and manage keys without the **Agents** page. They need an administrator session, and an MCP key does not work for them. `GET /api/v1/mcp/status` and `GET /api/v1/mcp/tools` are open to any signed-in user. Only administrators get the live sessions in the status.

| Method and path | What it does |
|---|---|
| `GET /api/v1/mcp/status` | Returns the server state, endpoint, stdio command, protocol version, rate limit, ceiling, live sessions, and the capability and client catalogues |
| `PATCH /api/v1/mcp/settings` | Changes `enabled`, `rate_limit_per_minute`, `ceiling` |
| `GET /api/v1/mcp/tools` | Returns every tool with its schema, examples and `context_tokens` |
| `GET /api/v1/mcp/calls` | Returns the call history. `limit` is from 1 to 200, and the default is 100. |
| `GET /api/v1/mcp/tokens` | Returns every key |
| `POST /api/v1/mcp/tokens` | Creates a key. Answers `201` with the key row, `secret` and the client configurations. |
| `PATCH /api/v1/mcp/tokens/{token_id}` | Changes `name`, `project_id`, `capabilities` |
| `POST /api/v1/mcp/tokens/{token_id}/revoke` | Cuts access. Answers `204`. |
| `DELETE /api/v1/mcp/tokens/{token_id}` | Deletes the key. Answers `204`. |

The first example creates a key. The second example turns on every capability in the ceiling.

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar -X POST "$RENGINE/api/v1/mcp/tokens" \
  -H "Content-Type: application/json" \
  -d '{"name": "triage-bot", "project_id": "'"$PROJECT"'",
       "capabilities": ["read", "write"], "expires_in_days": 90}'
```

```bash
curl -b jar -X PATCH "$RENGINE/api/v1/mcp/settings" \
  -H "Content-Type: application/json" \
  -d '{"ceiling": {"read": true, "plan": true, "write": true, "launch": true}}'
```

A `ceiling` object sets every capability. A capability that is left out goes back to its default. When reNgine refuses a change, it returns `400` with the message as `detail`. If the id does not match any key, `PATCH`, revoke and `DELETE` answer `Agent not found.` A `PATCH` on a revoked key answers `Agent key revoked.`

## Where to go next

- [Limits and errors](https://rengine.wiki/agents/mcp/limits.md#request-limits): what happens when an agent goes over its rate limit.
- [Secrets in agent answers](https://rengine.wiki/agents/mcp/secrets.md): what the server keeps out of every answer, for any key.
- [Plan and launch a scan](https://rengine.wiki/agents/mcp/recipe-launch.md): how an agent with **Launch** starts a scan.
