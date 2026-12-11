---
title: Plan and launch a scan
description: plan_scan lists the stages a scan would run and sends no traffic. start_scan starts the scan and sends traffic, so an administrator has to allow the launch capability first.
layout: pane
sources:
  - mcp/tools/list_plans.py
  - mcp/tools/plan_scan.py
  - mcp/tools/start_scan.py
  - mcp/tools/scan_runs.py
  - mcp/tools/focused_rescan.py
  - mcp/capabilities.py
  - shared/models/scan_preview.py
  - shared/services/scan_resolve.py
  - shared/enums/scan.py
  - shared/definitions/rescan.py
  - frontend/src/lib/components/agents/settings-sheet.svelte
  - channels/commands.py
revised: 2026-12-07
---

Planning and launching are separate capabilities, which are permissions on an agent's key. With **Plan**, the agent gets the stages that would run, the rate settings and the estimated duration. Starting a scan needs **Launch**, which is off for the whole instance until an administrator allows it in [Agent settings](capabilities.md#instance-ceiling).

| Item | Value |
|---|---|
| Capabilities | `read` for the lists and the status. `plan` for `plan_scan`. `launch` for `start_scan`, `focused_rescan`, `pause_scan`, `resume_scan` and `cancel_scan`. |
| Ceiling | The ceiling is the instance-wide limit on what agents can do. `launch` is off at the ceiling by default. |
| Traffic | `start_scan` sends traffic to the target unless the intensity is passive. `focused_rescan` sends traffic to the listed assets. `plan_scan` contacts nothing. |
| Who started it | reNgine creates scans and rescans as the administrator who issued the key. The caveats include the name of the key. |
| Remote control | `/scan`, `/progress`, `/scans`, `/pause`, `/resume`, `/cancel` |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Plan the scan

1. **Give the agent access.** An administrator turns on **Allow Launch** under **Ceiling** in **Agent settings**. The administrator then selects **Edit access** on the agent's row and sets **Access** to **Launch**. If the agent only plans, **Plan** is enough. See [Control what an agent can do](capabilities.md).
2. **List the scan engines.** A scan engine is a saved list of stages with their settings and an intensity. Call [`list_engines`](../../reference/mcp-tools.md#list_engines). `contains` filters the list. Each engine has an `id`, `name`, `description`, `intensity` and the `stages` that its saved settings turn on. A stage that the engine does not name runs at its own default, so use `plan_scan` to see what a run does. reNgine returns up to 25 engines by default and 50 at most. <span class="rn-ref" data-tab="MCP" data-mark="engines">Shown in the pane</span>
3. **List the scan contexts.** A scan context has the scope, authentication, rate limits and proxy for a run. Call [`list_contexts`](../../reference/mcp-tools.md#list_contexts). Each context has an `id`, `name`, the authentication kind, the rate limit, exclusions, `only_these_hosts` and `through_proxy`. reNgine does not return credentials to the agent. <span class="rn-ref" data-tab="MCP" data-mark="contexts">Shown in the pane</span>
4. **Plan the scan.** Call [`plan_scan`](../../reference/mcp-tools.md#plan_scan) with the target and either `engine_id` or a list of `stages`. `intensity` is optional. The target does not need to exist yet. The result lists each phase with its stages. Each stage has a status, and a skipped stage has the reason it was skipped. The result also has a summary with the rate settings and the estimated duration, and a list of warnings. The caveat reads `Nothing ran.` <span class="rn-ref" data-tab="MCP" data-mark="plan">Shown in the pane</span>

The table lists each stage status in the plan and the reason that comes with it.

| Stage status | `reason` |
|---|---|
| `will_run` | None |
| `skipped_disabled` | `Disabled in engine.` or `Skipped at passive intensity.` |
| `skipped_not_applicable` | `Not applicable to <type> targets.` |
| `skipped_no_input` | `No earlier stage produces <kinds>.` |
| `skipped_needs_key` | `<stage> skipped. API key not configured.` |

`plan_scan` does not take a scan context.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Plan</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="engines">tools/call list_engines</span></div>

```json
{ "name": "list_engines", "arguments": {} }
```

```json
{
  "summary": "…",
  "data": [
    { "id": "0b7e…", "name": "Default", "intensity": "normal",
      "stages": ["subdomain_discovery", "http_probe", "vulnerability_scan", …], … }
  ],
  "open_in_rengine": "https://asm.example.com/automation/engines"
}
```

<div class="rn-pane-label"><span data-mark="contexts">tools/call list_contexts</span></div>

```json
{ "name": "list_contexts", "arguments": {} }
```

```json
{
  "data": [{ "id": "c41a…", "name": "staging login", "auth": "…",
             "rate_limit_per_second": 300, "through_proxy": false, … }],
  "open_in_rengine": "https://asm.example.com/automation/contexts",
  "caveats": ["Credentials are not returned."]
}
```

<div class="rn-pane-label"><span data-mark="plan">tools/call plan_scan · plan capability</span></div>

```json
{
  "name": "plan_scan",
  "arguments": {
    "target": "example.com",
    "stages": ["subdomain_discovery", "vulnerability_scan"],
    "intensity": "passive"
  }
}
```

```json
{
  "summary": "… stages would run against example.com using …",
  "data": {
    "phases": [{ "phase": "…", "stages": [
      { "stage": "subdomain_discovery", "label": "…",
        "status": "will_run", "reason": null }, …] }, …],
    "summary": { "rate_summary": "…", "estimated_duration_human": "…", … },
    "warnings": []
  },
  "caveats": ["Nothing ran."]
}
```
///

</div>
</div>

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Start and follow the scan

1. **Start the scan.** Call [`start_scan`](../../reference/mcp-tools.md#start_scan) with the target and either `engine_id` or `stages`. `intensity` and `context_id` are optional. When `intensity` is set, reNgine uses it instead of the engine's intensity. If the value is not a target in the project yet, reNgine adds it, but only when the key also has `write`. The result has `scan_id`, `status`, `engine`, `target_id` and `started_at`, and a link to the run. <span class="rn-ref" data-tab="MCP" data-mark="start">Shown in the pane</span>
2. **Read the traffic caveat.** The first caveat reads `Traffic is being sent to the target.`, or `Passive intensity. No traffic reaches the target.` <span class="rn-ref" data-tab="MCP" data-mark="start">Shown in the pane</span>
3. **Check the status.** Call [`scan_status`](../../reference/mcp-tools.md#scan_status) with `scan`. The result has the status and the stages that are done, running, failed and skipped. It also has `found_so_far`, a count for each dimension except software. The server does not send progress notifications, so the agent has to poll. With no arguments, `scan_status` lists the pending and running scans. When no scan is live, it lists the most recent runs. <span class="rn-ref" data-tab="MCP" data-mark="status">Shown in the pane</span>
4. **Pause, resume or cancel.** [`pause_scan`](../../reference/mcp-tools.md#pause_scan) pauses a running scan. [`resume_scan`](../../reference/mcp-tools.md#resume_scan) restarts a paused scan at its first unfinished stage. [`cancel_scan`](../../reference/mcp-tools.md#cancel_scan) stops a pending, running or paused scan. Each tool takes `scan` or `target`. reNgine keeps the results it has saved so far. <span class="rn-ref" data-tab="MCP" data-mark="control">Shown in the pane</span>
5. **Read the results.** When the status is `completed`, call `resolve_target` and `query_assets`. See [Triage a target](recipe-triage.md).

| Status | Meaning |
|---|---|
| `pending` | The scan is waiting in the queue |
| `running` | Stages are running |
| `paused` | `pause_scan` stopped the scan. On resume, the stages that were running start again from the beginning. |
| `completed` | The scan finished |
| `failed` | The scan finished with an error. The error is in `data.error`. |
| `cancelled` | `cancel_scan` stopped the scan |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Launch</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="start">tools/call start_scan · launch capability</span></div>

```json
{
  "name": "start_scan",
  "arguments": {
    "target": "example.com",
    "engine_id": "0b7e…",
    "intensity": "normal"
  }
}
```

```json
{
  "summary": "Scan started on example.com with Default",
  "data": { "scan_id": "8a1f…", "status": "pending", "engine": "Default",
            "target": "example.com", "target_id": "3c0e…", … },
  "open_in_rengine": "https://asm.example.com/scans/8a1f…",
  "caveats": ["Traffic is being sent to the target.",
              "scan_status follows the run. cancel_scan stops it.",
              "Started by claude-code."]
}
```

<div class="rn-pane-label"><span data-mark="status">tools/call scan_status</span></div>

```json
{ "name": "scan_status", "arguments": { "scan": "8a1f…" } }
```

```json
{
  "summary": "running: 4 of 11 stages done, running …",
  "data": {
    "status": "running", "elapsed_seconds": 412,
    "stages": { "done": […], "running": […] },
    "found_so_far": { "Web assets": 42, "IP addresses": 12, "Services": 0,
                      "Endpoints": 0, "Vulnerabilities": 0, "Secrets": 0 },
    "error": null, …
  },
  "caveats": ["The run has not finished. Counts are partial."]
}
```

<div class="rn-pane-label"><span data-mark="control">pause, resume, cancel</span></div>

```json
{ "name": "pause_scan",  "arguments": { "scan": "8a1f…" } }
{ "name": "resume_scan", "arguments": { "target": "example.com" } }
{ "name": "cancel_scan", "arguments": { "target": "example.com" } }
```
///

/// tab | Telegram
<div class="rn-pane-label">chat</div>

```text
/scan example.com intensity=passive
/scan example.com engine_id=0b7e…
/progress 8a1f…
/scans
/pause 8a1f…
/resume 8a1f…
/cancel 8a1f…
```

<div class="rn-pane-label">confirmation</div>

```text
/scan, /pause, /resume and /cancel are
confirmed with the account's
authenticator code.
```
///

</div>
</div>

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Rescan chosen assets

A focused rescan runs a few stages again on assets picked from completed scans. It does not run discovery on the target again.

1. **Pick the assets.** Call `query_assets` on the target and take the values from the rows. Use host names for web assets, endpoints, findings and secrets. Use IP addresses for services and addresses. reNgine treats an IP address as an address in every dimension. <span class="rn-ref" data-tab="MCP" data-mark="pick">Shown in the pane</span>
2. **Start the rescan.** Call [`focused_rescan`](../../reference/mcp-tools.md#focused_rescan) with the target, the `dimension` and up to 200 `assets`. `stages` is optional and takes up to 20 stages. Without it, the default stages of the dimension run. The parent is the most recent scan of the target that covered the dimension. <span class="rn-ref" data-tab="MCP" data-mark="rescan">Shown in the pane</span>
3. **Follow the new run.** The rescan is a separate run with its own `scan_id`. reNgine saves its results on the new run and leaves the parent as it is. Poll `scan_status` to follow it. <span class="rn-ref" data-tab="MCP" data-mark="rescan">Shown in the pane</span>

The table lists the stages that run for each dimension when `stages` is left out.

| Dimension | Default stages |
|---|---|
| `web_assets` | `http_probe` |
| `endpoints` | `http_probe`, `url_discovery` |
| `services` | `port_scan` |
| `ips` | `port_scan` |
| `vulnerabilities` | `http_probe`, `vulnerability_scan` |
| `secrets` | `http_probe`, `secret_mining` |

A rescan accepts these stages: `http_probe`, `port_scan`, `screenshot`, `secret_mining`, `url_discovery`, `vhost` and `vulnerability_scan`. Telegram has no command for `focused_rescan`. For a focused rescan in the interface, see [Focused rescans](../../pentesters/focused-rescans.md).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Focused rescan</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="pick">tools/call query_assets</span></div>

```json
{ "name": "query_assets",
  "arguments": { "target": "example.com", "dimension": "web_assets",
                 "query": "is:new and is:live" } }
```

<div class="rn-pane-label"><span data-mark="rescan">tools/call focused_rescan · launch capability</span></div>

```json
{
  "name": "focused_rescan",
  "arguments": {
    "target": "example.com",
    "dimension": "vulnerabilities",
    "assets": ["app.example.com", "api.example.com"]
  }
}
```

```json
{
  "summary": "Rescanning 2 web assets on example.com with …",
  "data": { "scan_id": "e93d…", "parent_scan_id": "8a1f…",
            "dimension": "vulnerabilities", "assets": 2,
            "stages": ["http_probe", "vulnerability_scan"],
            "status": "pending" },
  "open_in_rengine": "https://asm.example.com/scans/e93d…",
  "caveats": ["Traffic is being sent to these assets.",
              "Results are recorded on this run, not on the parent scan."]
}
```
///

</div>
</div>

## Intensity

`intensity` sets how much traffic a scan sends. The table lists each value with the text the interface shows for it.

| `intensity` | Interface text |
|---|---|
| `passive` | Findings come from public sources only. No request reaches the target. |
| `normal` | 150 requests a second per tool. 1,000 packets a second for the port scan. |
| `aggressive` | 400 requests a second per tool. 3,000 packets a second for the port scan, and higher concurrency. |

!!! note ""
    Three separate things have "passive" in their name. Passive intensity is a switch for the whole run. The Passive preset is a set of stages saved in a scan engine. A stage name such as `passive_ports` describes one stage. See [Scan engines and intensity](../../pentesters/scan-engines.md).

## Launch errors

| Message | Cause |
|---|---|
| `This token lacks the launch capability.` | JSON-RPC error `-32002`. The key does not have `launch`, or `launch` is off at the ceiling. |
| `Scan not started: <reason>.` | The arguments did not pass validation, and the reason is the first validation message. Or the scan service refused the launch, and the reason is its own message. |
| `Plan not valid: <reason>.` | The arguments of `plan_scan` did not pass validation. The reason is the first validation message. |
| `Plan not resolved: <reason>` | The scan service could not resolve the plan |
| `Rescan not started: <reason>.` | The arguments of `focused_rescan` did not pass validation, or the rescan service refused the rescan |

## Where to go next

- [Triage a target](recipe-triage.md): read the results when the status is `completed`.
- [Scan engines and intensity](../../pentesters/scan-engines.md): build the engines that `list_engines` returns.
- [Focused rescans](../../pentesters/focused-rescans.md): run the same focused rescan in the interface.
