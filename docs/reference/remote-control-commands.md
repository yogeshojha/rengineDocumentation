---
title: Remote control commands
description: "Remote control has 25 Telegram commands. This page lists the arguments of each command, the capability it needs, and whether it asks for an authenticator code."
sources:
  - channels/commands.py
  - channels/dispatch.py
  - channels/stepup.py
  - mcp/tools/
  - toolbox/
revised: 2026-12-07
generated: scripts/gen_chat.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_chat.py` and it reads `data/chat-commands.json` and `data/chat-help.txt`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

Remote control runs reNgine commands from a Telegram chat. A command is a message to the bot, such as `/scan example.com`. An administrator must first pair the Telegram chat with a reNgine account. [Remote control over Telegram](../pentesters/telegram.md) describes the setup.

Most commands run an [MCP tool](mcp-tools.md) or a toolbox lookup. A capability is a permission given to the chat, and a command runs only when the chat has the capability it needs. A command that needs more than the read capability is marked **Second factor**. The bot asks for the authenticator code of the account before it runs that command. If the account has no authenticator set up, the chat can only run read commands.

The account paired with the chat also needs features. Every command except `/help`, `/start`, `/whoami` and `/unpair` needs the **Remote control** feature. Some commands need another feature as well, listed under **Features**. [Features](../pentesters/users.md#features) describes them.

The first argument is written as it is. Any other argument is written as `key=value`, as in `/scan example.com intensity=passive`.

## Help reply { #the-help-reply }

The bot replies to `/help` with this list.

```text
reNgine commands

Targets
/targets <contains> · List targets
/target <target> · Resolve target
/add <targets> · Add targets · confirm

Scans
/scan <target> · Start a scan · confirm
/scans · Running scans
/progress <scan> · Scan status
/pause <scan> · Pause a scan · confirm
/resume <scan> · Resume a scan · confirm
/cancel <scan> · Cancel a scan · confirm

Results
/vulns <target> · Findings
/changes <window> · What changed

Lookups
/apps <domain> · Mobile apps
/cve <cve> · CVE
/dns <domain> · DNS records · confirm
/http <target> · HTTP probe · confirm
/ip <ip> · IP address
/org <organization> · Domains by organization
/subs <domain> · Subdomain finder
/whois <query> · WHOIS

Chat
/help · Help
/start · Start
/project · Project
/projects · Projects
/whoami · Who am I
/unpair · Unpair

Send /help <command> for its arguments.
```

## All commands

This table lists every command. **Runs** shows the MCP tool or toolbox lookup that the command runs. <span class="rn-tag active">Active</span> means the command sends traffic to the target.

| Command | Group | Capability | Reach | Confirmation | Runs |
|---|---|---|---|---|---|
| [`/targets`](#targets) | Targets | read | <span class="rn-tag passive">Passive</span> |  | [`list_targets`](mcp-tools.md#list_targets) |
| [`/target`](#target) | Targets | read | <span class="rn-tag passive">Passive</span> |  | [`resolve_target`](mcp-tools.md#resolve_target) |
| [`/add`](#add) | Targets | write | <span class="rn-tag passive">Passive</span> | Second factor | [`add_target`](mcp-tools.md#add_target) |
| [`/scan`](#scan) | Scans | launch | <span class="rn-tag active">Active</span> | Second factor | [`start_scan`](mcp-tools.md#start_scan) |
| [`/scans`](#scans) | Scans | read | <span class="rn-tag passive">Passive</span> |  | [`scan_status`](mcp-tools.md#scan_status) |
| [`/progress`](#progress) | Scans | read | <span class="rn-tag passive">Passive</span> |  | [`scan_status`](mcp-tools.md#scan_status) |
| [`/pause`](#pause) | Scans | launch | <span class="rn-tag active">Active</span> | Second factor | [`pause_scan`](mcp-tools.md#pause_scan) |
| [`/resume`](#resume) | Scans | launch | <span class="rn-tag active">Active</span> | Second factor | [`resume_scan`](mcp-tools.md#resume_scan) |
| [`/cancel`](#cancel) | Scans | launch | <span class="rn-tag active">Active</span> | Second factor | [`cancel_scan`](mcp-tools.md#cancel_scan) |
| [`/vulns`](#vulns) | Results | read | <span class="rn-tag passive">Passive</span> |  | [`query_assets`](mcp-tools.md#query_assets) |
| [`/changes`](#changes) | Results | read | <span class="rn-tag passive">Passive</span> |  | [`what_changed`](mcp-tools.md#what_changed) |
| [`/apps`](#apps) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `mobile_apps` |
| [`/cve`](#cve) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `cve` |
| [`/dns`](#dns) | Lookups | launch | <span class="rn-tag active">Active</span> | Second factor | toolbox `dns` |
| [`/http`](#http) | Lookups | launch | <span class="rn-tag active">Active</span> | Second factor | toolbox `http` |
| [`/ip`](#ip) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `ip` |
| [`/org`](#org) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `org_domains` |
| [`/subs`](#subs) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `subdomains` |
| [`/whois`](#whois) | Lookups | read | <span class="rn-tag passive">Passive</span> |  | toolbox `whois` |
| [`/help`](#help) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |
| [`/start`](#start) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |
| [`/project`](#project) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |
| [`/projects`](#projects) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |
| [`/whoami`](#whoami) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |
| [`/unpair`](#unpair) | Chat | read | <span class="rn-tag passive">Passive</span> |  | Chat command |

## Targets { #group-targets }

### /targets { #targets }

The targets in scope, with project and type.

How to write it
:   `/targets <contains> [key=value]`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `contains` | `string` | No |  | Only targets whose value contains this text. |
| `limit` | `integer` | No | `50` |  |

The bot replies to `/help targets` with this text.

```text
/targets <contains> [key=value]
The targets in scope, with project and type.

Arguments
• contains (string): Only targets whose value contains this text.
• limit (integer, default 50)
```

### /target { #target }

For each of a target's result dimensions: whether it was scanned, what the most recent covering scan found, when, and the scan id other tools take. Call this first. covered=false means not scanned, not zero.

How to write it
:   `/target <target>`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `target` | `string` | Yes |  | A domain, IP address, CIDR range, URL or ASN added as a target. |

The bot replies to `/help target` with this text.

```text
/target <target>
For each of a target's result dimensions: whether it was scanned, what the most recent covering scan found, when, and the scan id other tools take. Call this first. covered=false means not scanned, not zero.

Arguments
• target (string, required): A domain, IP address, CIDR range, URL or ASN added as a target.
```

### /add { #add }

Add targets to a project. Records each target and queues WHOIS, DNS and routing enrichment. Runs no scan. An existing value is reused.

How to write it
:   `/add <targets> [key=value]`

Capability
:   `write`

Features
:   **Remote control**, **Target editing**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `targets` | `string[]` | Yes |  | The values to add, each a domain, IP address, CIDR range, URL or ASN. Existing values are reused. |
| `project_id` | `string` | No |  | Which project to add them to. Omit when the token is scoped to one. |
| `tags` | `string[]` | No |  | Tags applied to the targets this call creates. Existing targets keep theirs. |
| `organizations` | `string[]` | No |  | Organizations applied to the targets this call creates. |

The bot replies to `/help add` with this text.

```text
/add <targets> [key=value]
Add targets to a project. Records each target and queues WHOIS, DNS and routing enrichment. Runs no scan. An existing value is reused.

Arguments
• targets (string[], required): The values to add, each a domain, IP address, CIDR range, URL or ASN. Existing values are reused.
• project_id (string): Which project to add them to. Omit when the token is scoped to one.
• tags (string[]): Tags applied to the targets this call creates. Existing targets keep theirs.
• organizations (string[]): Organizations applied to the targets this call creates.

Confirmed with the account's authenticator code.
```

## Scans { #group-scans }

### /scan { #scan }

Start a scan against a target in this token's project. Sends traffic to the target. Returns a scan id and a link. The scan runs in the background. Poll scan_status for progress.

How to write it
:   `/scan <target> [key=value]`

Capability
:   `launch`

Features
:   **Remote control**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `target` | `string` | Yes |  | The target to scan. A value not yet in the project is added when the token holds the write capability. |
| `engine_id` | `string` | No |  | A saved scan engine. Omit for an ad hoc plan. |
| `stages` | `string[]` | No |  | Capability stages to enable when no engine is named. |
| `intensity` | `string` | No |  | One of: passive, normal, aggressive. |
| `context_id` | `string` | No |  | A saved scan context for auth, scope and rate. |
| `project_id` | `string` | No |  | Project to act in. Omit when the token is scoped to one. |

The bot replies to `/help scan` with this text.

```text
/scan <target> [key=value]
Start a scan against a target in this token's project. Sends traffic to the target. Returns a scan id and a link. The scan runs in the background. Poll scan_status for progress.

Arguments
• target (string, required): The target to scan. A value not yet in the project is added when the token holds the write capability.
• engine_id (string): A saved scan engine. Omit for an ad hoc plan.
• stages (string[]): Capability stages to enable when no engine is named.
• intensity (string): One of: passive, normal, aggressive.
• context_id (string): A saved scan context for auth, scope and rate.
• project_id (string): Project to act in. Omit when the token is scoped to one.

Confirmed with the account's authenticator code.
```

### /scans { #scans }

Scans running now.

How to write it
:   `/scans`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help scans` with this text.

```text
/scans
Scans running now.
```

### /progress { #progress }

Status of a scan: stages finished, running and failed, and counts found so far. Pass a scan id, a target for its most recent run, or neither for every running scan.

How to write it
:   `/progress <scan> [key=value]`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `scan` | `string` | No |  | A scan id, as returned by start_scan or focused_rescan. |
| `target` | `string` | No |  | A target, to report its most recent run. |
| `limit` | `integer` | No | `5` | How many runs to list when neither scan nor target is named. |

The bot replies to `/help progress` with this text.

```text
/progress <scan> [key=value]
Status of a scan: stages finished, running and failed, and counts found so far. Pass a scan id, a target for its most recent run, or neither for every running scan.

Arguments
• scan (string): A scan id, as returned by start_scan or focused_rescan.
• target (string): A target, to report its most recent run.
• limit (integer, default 5): How many runs to list when neither scan nor target is named.
```

### /pause { #pause }

Pause a running scan. Stages in flight stop and run again from the start when the scan resumes. Results written so far are kept.

How to write it
:   `/pause <scan> [key=value]`

Capability
:   `launch`

Features
:   **Remote control**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `scan` | `string` | No |  | The scan id to pause. |
| `target` | `string` | No |  | A target, to pause its running scan. |

The bot replies to `/help pause` with this text.

```text
/pause <scan> [key=value]
Pause a running scan. Stages in flight stop and run again from the start when the scan resumes. Results written so far are kept.

Arguments
• scan (string): The scan id to pause.
• target (string): A target, to pause its running scan.

Confirmed with the account's authenticator code.
```

### /resume { #resume }

Resume a paused scan. It restarts at its first unfinished stage. Stages that already succeeded are not run again.

How to write it
:   `/resume <scan> [key=value]`

Capability
:   `launch`

Features
:   **Remote control**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `scan` | `string` | No |  | The scan id to resume. |
| `target` | `string` | No |  | A target, to resume its paused run. |

The bot replies to `/help resume` with this text.

```text
/resume <scan> [key=value]
Resume a paused scan. It restarts at its first unfinished stage. Stages that already succeeded are not run again.

Arguments
• scan (string): The scan id to resume.
• target (string): A target, to resume its paused run.

Confirmed with the account's authenticator code.
```

### /cancel { #cancel }

Stop a running scan. Stages in flight are aborted. Results written so far are kept. Takes effect immediately.

How to write it
:   `/cancel <scan> [key=value]`

Capability
:   `launch`

Features
:   **Remote control**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `scan` | `string` | No |  | The scan id to stop. |
| `target` | `string` | No |  | A target, to stop whichever run of it is live. |

The bot replies to `/help cancel` with this text.

```text
/cancel <scan> [key=value]
Stop a running scan. Stages in flight are aborted. Results written so far are kept. Takes effect immediately.

Arguments
• scan (string): The scan id to stop.
• target (string): A target, to stop whichever run of it is live.

Confirmed with the account's authenticator code.
```

## Results { #group-results }

### /vulns { #vulns }

Findings on a target or across the selected project.

How to write it
:   `/vulns <target> [key=value]`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

Fixed arguments
:   `dimension` = `vulnerabilities`

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `target` | `string` | No |  | The target to search within. Omit to search every target in the project. |
| `query` | `string` | No |  | A query, for example `is:live and not is:cdn`, `severity:critical or is:kev`, `port:22 and is:sensitive`. describe_query_language lists the fields per dimension. Omit to return everything in scope. |
| `limit` | `integer` | No | `20` | Rows to return. |
| `offset` | `integer` | No | `0` | Rows to skip. |
| `project_id` | `string` | No |  | Project to search. Omit when the token is scoped to one. |

The bot replies to `/help vulns` with this text.

```text
/vulns <target> [key=value]
Findings on a target or across the selected project.

Arguments
• target (string): The target to search within. Omit to search every target in the project.
• query (string): A query, for example `is:live and not is:cdn`, `severity:critical or is:kev`, `port:22 and is:sensitive`. describe_query_language lists the fields per dimension. Omit to return everything in scope.
• limit (integer, default 20): Rows to return.
• offset (integer, default 0): Rows to skip.
• project_id (string): Project to search. Omit when the token is scoped to one.
```

### /changes { #changes }

New web assets, services, endpoints, addresses and findings per target over a window, plus targets not scanned or stale. Counts items first reported in the window against an earlier baseline. A target's first scan reports nothing as new.

How to write it
:   `/changes <window> [key=value]`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `window` | `string` | No | `7d` | How far back to look. One of: 7d, 14d, 30d. |
| `project_id` | `string` | No |  | Project to report on. Omit when the token is scoped to one. |

The bot replies to `/help changes` with this text.

```text
/changes <window> [key=value]
New web assets, services, endpoints, addresses and findings per target over a window, plus targets not scanned or stale. Counts items first reported in the window against an earlier baseline. A target's first scan reports nothing as new.

Arguments
• window (string, default 7d): How far back to look. One of: 7d, 14d, 30d.
• project_id (string): Project to report on. Omit when the token is scoped to one.
```

## Lookups { #group-lookups }

### /apps { #apps }

iOS and Android apps a domain declares.

How to write it
:   `/apps <domain>`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `domain` | `string` | Yes |  | example.com. |

The bot replies to `/help apps` with this text.

```text
/apps <domain>
iOS and Android apps a domain declares.

Arguments
• domain (string, required): example.com
```

### /cve { #cve }

Exploitation likelihood, known exploited status and published exploits.

How to write it
:   `/cve <cve>`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `cve` | `string` | Yes |  | CVE-2021-44228. |

The bot replies to `/help cve` with this text.

```text
/cve <cve>
Exploitation likelihood, known exploited status and published exploits.

Arguments
• cve (string, required): CVE-2021-44228
```

### /dns { #dns }

Address, mail, nameserver, text and CAA records published for a domain.

How to write it
:   `/dns <domain>`

Capability
:   `launch`

Features
:   **Remote control**, **Toolbox**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `domain` | `string` | Yes |  | example.com. |

The bot replies to `/help dns` with this text.

```text
/dns <domain>
Address, mail, nameserver, text and CAA records published for a domain.

Arguments
• domain (string, required): example.com

Confirmed with the account's authenticator code.
```

### /http { #http }

Status, title, server, technologies, certificate and CDN for a host.

How to write it
:   `/http <target> [key=value]`

Capability
:   `launch`

Features
:   **Remote control**, **Toolbox**, **Scanning**

Sends traffic to the target
:   <span class="rn-tag active">Active</span> Yes

Confirmation
:   Asks for the authenticator code of the account before it runs

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `target` | `string` | Yes |  | example.com · https://example.com/login · 93.184.216.34. |
| `follow_redirects` | `boolean` | No | `true` | Report the final response in the redirect chain. |
| `screenshot` | `boolean` | No | `true` | Render the page in a headless browser. |

The bot replies to `/help http` with this text.

```text
/http <target> [key=value]
Status, title, server, technologies, certificate and CDN for a host.

Arguments
• target (string, required): example.com · https://example.com/login · 93.184.216.34
• follow_redirects (boolean, default true): Report the final response in the redirect chain.
• screenshot (boolean, default true): Render the page in a headless browser.

Confirmed with the account's authenticator code.
```

### /ip { #ip }

Network, operator, country and reverse DNS for an address, with its scan history.

How to write it
:   `/ip <ip>`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `ip` | `string` | Yes |  | 8.8.8.8 · 2606:4700::1111. |

The bot replies to `/help ip` with this text.

```text
/ip <ip>
Network, operator, country and reverse DNS for an address, with its scan history.

Arguments
• ip (string, required): 8.8.8.8 · 2606:4700::1111
```

### /org { #org }

Domains and networks registered to an organization, from certificate transparency, reverse WHOIS and the routing registry.

How to write it
:   `/org <organization>`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `organization` | `string` | Yes |  | Cloudflare, Inc. · github.com · hostmaster@example.com. |

The bot replies to `/help org` with this text.

```text
/org <organization>
Domains and networks registered to an organization, from certificate transparency, reverse WHOIS and the routing registry.

Arguments
• organization (string, required): Cloudflare, Inc. · github.com · hostmaster@example.com
```

### /subs { #subs }

Hostnames for a domain from passive sources.

How to write it
:   `/subs <domain> [key=value]`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `domain` | `string` | Yes |  | example.com. |
| `sources` | `string[]` | No | `['certificates', 'subfinder', 'assetfinder']` |  |

The bot replies to `/help subs` with this text.

```text
/subs <domain> [key=value]
Hostnames for a domain from passive sources.

Arguments
• domain (string, required): example.com
• sources (string[], default ['certificates', 'subfinder', 'assetfinder'])
```

### /whois { #whois }

Registration and allocation records for a domain, address block or autonomous system.

How to write it
:   `/whois <query>`

Capability
:   `read`

Features
:   **Remote control**, **Toolbox**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The command takes these arguments.

| Argument | Type | Required | Default | Description |
|---|---|---|---|---|
| `query` | `string` | Yes |  | example.com · 8.8.8.8 · 1.1.1.0/24 · AS13335. |

The bot replies to `/help whois` with this text.

```text
/whois <query>
Registration and allocation records for a domain, address block or autonomous system.

Arguments
• query (string, required): example.com · 8.8.8.8 · 1.1.1.0/24 · AS13335
```

## Chat { #group-chat }

### /help { #help }

The command list, or the usage of one command.

How to write it
:   `/help [command]`

Capability
:   `read`

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help help` with this text.

```text
/help
The command list, or the usage of one command.
```

### /start { #start }

Pair this chat, or show its status once paired.

How to write it
:   `/start`

Capability
:   `read`

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help start` with this text.

```text
/start
Pair this chat, or show its status once paired.
```

### /project { #project }

Show or switch the selected project.

How to write it
:   `/project`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help project` with this text.

```text
/project
Show or switch the selected project.
```

### /projects { #projects }

The projects this account can select.

How to write it
:   `/projects`

Capability
:   `read`

Features
:   **Remote control**

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help projects` with this text.

```text
/projects
The projects this account can select.
```

### /whoami { #whoami }

This chat's account, project and capabilities.

How to write it
:   `/whoami`

Capability
:   `read`

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help whoami` with this text.

```text
/whoami
This chat's account, project and capabilities.
```

### /unpair { #unpair }

Remove this chat's access.

How to write it
:   `/unpair`

Capability
:   `read`

Sends traffic to the target
:   <span class="rn-tag passive">Passive</span> No

The bot replies to `/help unpair` with this text.

```text
/unpair
Remove this chat's access.
```

