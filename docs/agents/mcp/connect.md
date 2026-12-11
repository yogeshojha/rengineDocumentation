---
title: Connect your agent
description: An agent connects to the reNgine MCP server with a key from the **Agents** page. reNgine writes the configuration for Claude Code, Claude Desktop, Cursor, VS Code and other MCP clients.
layout: pane
sources:
  - frontend/src/lib/components/agents/connect-sheet.svelte
  - frontend/src/routes/(app)/agents/+page.svelte
  - frontend/src/lib/components/agents/settings-sheet.svelte
  - frontend/src/lib/components/agents/agents-table.svelte
  - frontend/src/lib/types/mcp.ts
  - frontend/src/lib/utilities/mcp.ts
  - mcp/clients.py
  - mcp/settings.py
  - mcp/server.py
  - mcp/protocol.py
  - mcp/transport.py
  - mcp/stdio.py
  - mcp/service.py
  - mcp/telemetry.py
  - shared/utils/bearer.py
  - shared/config.py
  - api/app/api/v1/mcp.py
  - install.sh
revised: 2026-12-06
---
An administrator creates the key on the **Agents** page under **Integrations**.

Each key sets [how much the agent can do](capabilities.md), which project it can see and when it expires. When the key is created, reNgine writes the configuration for the client. On a new instance the MCP server is stopped until an administrator starts it.

| Item | Value |
|---|---|
| Endpoint | `<interface origin>/api/v1/mcp`, for example `https://asm.example.com/api/v1/mcp`. It accepts `POST` only. |
| Transports | HTTP and stdio. Both use the same key checks, capabilities and rate limit. |
| Protocol | MCP `2025-06-18` over JSON-RPC 2.0. `initialize` also accepts `2026-07-28` and `2025-03-26`. |
| Authentication | On HTTP, send `Authorization: Bearer <key>`. On stdio, set the `RENGINE_MCP_TOKEN` environment variable. |
| Key | `rngmcp_` followed by 48 hexadecimal characters. reNgine shows it once and stores only its SHA-256 hash. |
| Tools | {{ counts.mcp_tools }}. `tools/list` returns the tools for the capabilities the key has. |
| Server | Stopped on a new instance. reNgine refuses every call until the server starts. |
| Managed by | Administrators. Other users see **Agents are managed by administrators** on the **Agents** page. |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add an agent

In the interface, the token is called a **key**. The client that uses the key is called an **agent**.

1. If the **Agents** page shows **MCP server stopped**, select **Start server**. **Connect an agent** appears once the server runs.
2. Select **Connect an agent** on the **Agents** page. Choose the client under **Client**. reNgine fills in **Name**, for example `claude-code`. The name can be changed and has up to 80 characters.
3. For **Project**, choose **Every project** or one project. For **Access**, choose a level. The key gets that level and every capability below it, as long as the instance ceiling allows it. The default is **Plan**. With **Plan**, the agent reads results and plans scans, and it sends no traffic.
4. Choose **Key expires**. The default is **In 30 days**.
5. Select **Create key**. reNgine shows the key once. It also shows a configuration for each client, and the HTTP configuration under **Other**. Copy it before you select **Done**.
6. If the sheet shows **Server stopped. Calls are refused.**, select **Start server**.

**Settings** on the **Agents** page also starts and stops the server. To change the access of a key or turn the key off, see [Control what an agent can do](capabilities.md).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Connect an agent</b><span>asm.example.com</span></div>

/// tab | HTTP
<div class="rn-pane-label"><span data-mark="config">MCP configuration · Other</span></div>

```json
{
  "mcpServers": {
    "rengine": {
      "type": "http",
      "url": "https://asm.example.com/api/v1/mcp",
      "headers": {
        "Authorization": "Bearer rngmcp_000000000000000000000000000000000000000000000000"
      }
    }
  }
}
```

<div class="rn-pane-label">check from a shell</div>

```bash
curl -s -X POST https://asm.example.com/api/v1/mcp \
  -H "Authorization: Bearer $RENGINE_MCP_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "ping"}'
```

<div class="rn-pane-label">response · 200</div>

```json
{"jsonrpc":"2.0","id":1,"result":{}}
```
///

/// tab | stdio
<div class="rn-pane-label">shell, in the install directory</div>

```bash
cd /opt/rengine
export RENGINE_MCP_TOKEN=rngmcp_eb50a761…
docker compose exec -T -e RENGINE_MCP_TOKEN api \
  /app/.venv/bin/python -m mcp.stdio
```

<div class="rn-pane-label">MCP configuration</div>

```json
{
  "mcpServers": {
    "rengine": {
      "command": "docker",
      "args": ["compose", "exec", "-T", "-e", "RENGINE_MCP_TOKEN",
               "api", "/app/.venv/bin/python", "-m", "mcp.stdio"],
      "env": { "RENGINE_MCP_TOKEN": "rngmcp_eb50a761…" }
    }
  }
}
```

<div class="rn-pane-label">one message per line</div>

```text
→ {"jsonrpc": "2.0", "id": 1, "method": "ping"}
← {"jsonrpc": "2.0", "id": 1, "result": {}}
```
///

</div>
</div>

## Client configurations

A client connects over HTTP or over stdio.

Over HTTP, the client sends one JSON-RPC message in each `POST` and gets one JSON body back. There is no event stream and no session header. A `GET` on the endpoint returns `405`. reNgine refuses batched requests with `Batched requests are not supported.`

stdio is for an agent that runs on the same host as reNgine. The client starts a command. The command reads one JSON-RPC message per line on standard input and writes one response per line on standard output. The command is under **stdio** in **Agent settings**.

Run the command in the install directory. This is `/opt/rengine` if you installed as root, and `$HOME/rengine` if you did not. The account that runs the command must be able to use Docker and to read `.env`. The `-e RENGINE_MCP_TOKEN` option passes the key from the environment of the client into the `api` container.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Check the connection

A configured client makes these three calls. Each one checks a part of the connection.

1. The client sends `initialize` when it connects. The answer has the server name `rengine`, the server version and the protocol version. It also has the [server instructions](server-instructions.md). If the client asks for a protocol version that reNgine supports, reNgine answers with that version. For any other value, it answers with `2025-06-18`. <span class="rn-ref" data-tab="initialize" data-mark="init">Shown in the pane</span>
2. `tools/list` returns the tools that the capabilities of the key allow. Each tool has `name`, `title`, `description`, `inputSchema` and `annotations`. The list has no cursor, so every tool is in one answer. <span class="rn-ref" data-tab="tools/list" data-mark="list">Shown in the pane</span>
3. The server instructions tell the agent to call [`resolve_target`](../../reference/mcp-tools.md#resolve_target) first. A dimension is one kind of scan result, such as web assets or secrets. There are six dimensions. For each one, the tool reports if a scan covered it, how many rows it has, and which scan id to give to the other tools. <span class="rn-ref" data-tab="tools/call" data-mark="call">Shown in the pane</span>

The number of tools in `tools/list` depends on the access of the key.

| Access | Capabilities | Tools in `tools/list` |
|---|---|---|
| **Read** | read | 16 |
| **Plan** | read, plan | 17 |
| **Write** | read, plan, write | 21 |
| **Launch** | read, plan, write, launch | 26 |

Each tool also has hints. `readOnlyHint` is true for the read tools and for `plan_scan`, which works out a plan and runs nothing. `destructiveHint` is true only for `delete_target`.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>First calls</b><span>example.com</span></div>

/// tab | initialize
<div class="rn-pane-label"><span data-mark="init">request</span></div>

```json
{
  "jsonrpc": "2.0", "id": 1, "method": "initialize",
  "params": {
    "protocolVersion": "2025-06-18",
    "capabilities": {},
    "clientInfo": { "name": "example-agent", "version": "1.0.0" }
  }
}
```

<div class="rn-pane-label">result</div>

```json
{
  "protocolVersion": "2025-06-18",
  "capabilities": { "tools": { "listChanged": false } },
  "serverInfo": { "name": "rengine", "version": "3.0.0" },
  "instructions": "This is the MCP server for reNgine, …"
}
```
///

/// tab | tools/list
<div class="rn-pane-label"><span data-mark="list">request</span></div>

```json
{ "jsonrpc": "2.0", "id": 2, "method": "tools/list" }
```

<div class="rn-pane-label">result, the resolve_target entry</div>

```json
{
  "tools": [
    {
      "name": "resolve_target",
      "title": "Resolve target",
      "description": "For each of a target's result dimensions: …",
      "inputSchema": {
        "type": "object",
        "properties": {
          "target": { "type": "string", "title": "Target",
                      "description": "A domain, IP address, CIDR range, URL or ASN added as a target." }
        },
        "required": ["target"],
        "additionalProperties": false
      },
      "annotations": { "readOnlyHint": true, "destructiveHint": false }
    },
    …
  ]
}
```
///

/// tab | tools/call
<div class="rn-pane-label"><span data-mark="call">request</span></div>

```json
{
  "jsonrpc": "2.0", "id": 3, "method": "tools/call",
  "params": {
    "name": "resolve_target",
    "arguments": { "target": "example.com" }
  }
}
```

<div class="rn-pane-label">result · structuredContent</div>

```json
{
  "summary": "example.com: 5 of 6 dimensions scanned, 7 findings need review",
  "data": {
    "target": { "id": "3c0e…", "value": "example.com", "type": "domain", … },
    "surface": [
      { "dimension": "web_assets", "covered": true, "count": 42,
        "scan_id": "8a1f…", "is_latest_scan": true, … },
      { "dimension": "secrets", "covered": false, "count": null, … },
      …
    ],
    "risk": { "total": 19, "actionable": 7, "kev": 1, … }
  },
  "open_in_rengine": "https://asm.example.com/targets/3c0e…",
  "caveats": ["Not scanned: Secrets."]
}
```
///

</div>
</div>

## Endpoint by install mode { #find-your-endpoint }

reNgine builds the endpoint from the first entry of `CORS_ORIGINS`. The installer sets that entry to the public origin, which is the address people use to open reNgine.

| Install mode | Endpoint | TLS |
|---|---|---|
| Public domain | `https://<domain>/api/v1/mcp` | Let's Encrypt certificate |
| Server address | `https://<address>/api/v1/mcp`, or `https://<address>:<UI port>/api/v1/mcp` when the UI port is not `443` | Certificate from Caddy's internal authority. A client checks it against its trust store, so export the root certificate and add it there. See [Certificates](../../pentesters/private-network.md#certificates). |
| Own certificate | `https://<host>/api/v1/mcp`, or `https://<host>:<UI port>/api/v1/mcp` when the UI port is not `443` | The certificate given to the installer. A client checks it against its trust store, which needs the issuing CA when that CA is private. See [Own certificate](../../pentesters/install.md#own-certificate). |
| Local | `http://localhost:<UI port>/api/v1/mcp`. The UI port is `8080` by default. It also works over a tunnel from another machine. See [Reach a local install](../../pentesters/install.md#reach-a-local-install). | None |
| Published API port | `http://127.0.0.1:<API port>/api/v1/mcp`. It works on the host only. | None |

[Install reNgine](../../pentesters/install.md) explains the install modes.

## Protocol methods

| Method | Answer |
|---|---|
| `initialize` | `protocolVersion`, `capabilities` with `tools.listChanged` false, `serverInfo` and `instructions` |
| `notifications/initialized` | No response. HTTP returns `200` with `{}`. |
| `ping` | `{}` |
| `tools/list` | The tools the key can call |
| `tools/call` | A tool result, or a tool error with `isError: true`. A call that the key's capabilities or the account's features do not allow gets JSON-RPC error `-32002`. |
| Any other method | Error `-32601`, `Unknown method '<name>'.` The server ignores an unknown notification. |

The server has tools only. It has no prompts, resources or sampling, and it sends no notifications.

reNgine records a client name for each request. It uses `clientInfo.name` from `initialize`. For other HTTP requests, it uses the `User-Agent` header. Without either, it records the transport, `http` or `stdio`.

Every request that the server answers updates the **Last call** and the call count of the key. This includes `initialize`, `tools/list` and `ping`.

## Connection states

The connect sheet and the **Agents** table show the state of a connection.

| Where | State | Meaning |
|---|---|---|
| Connect sheet | **Server stopped. Calls are refused.** | The server is off. Select **Start server** to start it. |
| Connect sheet | **Waiting for the first call** | Nobody has used the key yet |
| Connect sheet | **Connected · {client} {version}** | The server has answered a request made with the key. **First call** shows the first tool and its summary. |
| **Agents** table | Coloured dot | The agent sent a request in the last minute |
| **Agents** table | Faded coloured dot | The last request was between one and five minutes ago |
| **Agents** table | Grey dot | The agent sent no request in the last five minutes |
| **Agents** table | **Key expired**, **Key revoked** | reNgine refuses the key |

Under the agent name, the row of a usable key shows the client name and version of its last request, or the key prefix when nobody has used the key.

## Connection errors { #if-your-agent-cannot-connect }

This table lists the messages for a failed connection and what to do for each. On both transports, each message comes as a JSON-RPC error with code `-32001`. Over HTTP, the error is inside a `200` response.

| Message | What to do |
|---|---|
| `The MCP server is stopped. Start it on the Agents page.` | Select **Start server** in the connect sheet or in **Agent settings**. |
| ``Send an MCP token as `Authorization: Bearer <token>`.`` | Send the header. The key starts with `rngmcp_` and has 55 characters. On stdio, set `RENGINE_MCP_TOKEN`. |
| `The token is not valid.` | Copy the key from the configuration again, or create a key. |
| `The token was revoked.` | Create a key. |
| `The token expired.` | Create a key. |
| `The token's issuer is not an active administrator.` | Create a key as an active administrator. |
| `The token's project was deleted.` | Select **Edit access** on the agent's row and choose another project or **Every project**. |

If one client address sends 20 rejected keys within 15 minutes, the HTTP endpoint answers each further rejected key with `429` and `Too many attempts. Try again in <n> seconds.` A valid key from that address still works. Calls that reNgine refuses because the server is stopped do not count toward this limit.

For the rate limit, capability errors and tool errors, see [Limits and errors](limits.md).

## Where to go next

- [Triage a target](recipe-triage.md): a first task for the agent, the findings of one target.
- [Limits and errors](limits.md): what a tool call returns and what each error means.
- [Claude Code skill](../files/skill.md): the rules for using the tools.
