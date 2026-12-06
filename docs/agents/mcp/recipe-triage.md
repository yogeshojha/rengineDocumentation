---
title: Triage a target
description: Five MCP calls check what a scan covered, list the findings to review, explain one finding and save a review decision. The calls send no traffic to the target.
layout: pane
sources:
  - mcp/tools/resolve_target.py
  - mcp/tools/surface_brief.py
  - mcp/tools/query_assets.py
  - mcp/tools/explain_finding.py
  - mcp/tools/record_triage.py
  - mcp/tools/group_assets.py
  - mcp/tools/cve_exposure.py
  - mcp/tools/_scope.py
  - mcp/server.py
  - mcp/dimensions.py
  - shared/definitions/asset_query.py
  - shared/definitions/evidence.py
  - shared/definitions/notes.py
  - shared/models/vulnerability.py
  - frontend/src/lib/config/vulnerabilities.ts
  - channels/commands.py
revised: 2026-11-09
---

The recipe reviews the findings of a finished scan. Every call reads or writes the reNgine database. The key needs `read` for the first four calls and `write` for the last one, see [Control what an agent can do](capabilities.md).

| Item | Value |
|---|---|
| Capabilities | `read` for steps 1 to 4. `write` for step 5. |
| Tools | `resolve_target`, `surface_brief`, `query_assets`, `explain_finding`, `record_triage` |
| Traffic | None. Every call reads or writes the reNgine database. |
| Remote control | `/target` does step 1 and `/vulns` does step 3 |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Triage the findings of one target

1. **Check what was scanned.** Call [`resolve_target`](../../reference/mcp-tools.md#resolve_target) with the target value. `data.surface` lists six dimensions with `covered`, `count` and `scan_id`. `data.risk` has `total`, `actionable`, `kev`, `suppressed` and `by_severity`. `covered: false` means no scan checked that dimension, which is different from a count of 0. The next steps need `vulnerabilities` to be covered. <span class="rn-ref" data-tab="MCP" data-mark="resolve">Shown in the pane</span>
2. **Get the leads.** Call [`surface_brief`](../../reference/mcp-tools.md#surface_brief) with `dimension: "vulnerabilities"`. It returns up to 60 leads. A lead is a ready-made query with the number of rows it matches in the most recent scan that covered the dimension. reNgine leaves out leads that match nothing unless `include_empty` is true. <span class="rn-ref" data-tab="MCP" data-mark="brief">Shown in the pane</span>
3. **List the findings.** Call [`query_assets`](../../reference/mcp-tools.md#query_assets) with `dimension: "vulnerabilities"` and a lead from step 2, or a query from the table below. Each row has `fingerprint`, `template_id`, `template_name`, `severity`, `host`, `cve_ids`, `is_kev`, `state` and other columns. `total` is the number of rows that `open_in_rengine` opens. A call returns up to 40 rows. Use `offset` to get the next rows. <span class="rn-ref" data-tab="MCP" data-mark="query">Shown in the pane</span>
4. **Explain one finding.** Call [`explain_finding`](../../reference/mcp-tools.md#explain_finding) with the target and a `fingerprint`, `template_id`, `template_name` or CVE from step 3. The result has what the check tests for, the impact and the remediation. It also has the CVE, CWE, CVSS, EPSS and KEV signals, up to 25 locations, the evidence, and the current review state with its reason. The result includes findings that a reviewer has set aside. <span class="rn-ref" data-tab="MCP" data-mark="explain">Shown in the pane</span>
5. **Record the decision.** If the key has `write`, call [`record_triage`](../../reference/mcp-tools.md#record_triage) with the `fingerprint`, a `state` and a `reason`. reNgine saves the decision for that fingerprint and applies it to every later scan of the target. reNgine saves the reason as a note on the finding. <span class="rn-ref" data-tab="MCP" data-mark="triage">Shown in the pane</span>

Ask the agent to give each count with its `open_in_rengine` link. The rows and the explanation include text that the scanned systems wrote. reNgine flags this text as `untrusted_content`, and the agent should treat it as data.

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Triage</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="resolve">1 · tools/call resolve_target</span></div>

```json
{ "name": "resolve_target", "arguments": { "target": "example.com" } }
```

```json
{
  "summary": "example.com: 6 of 6 dimensions scanned, 7 findings need review",
  "data": {
    "surface": [{ "dimension": "vulnerabilities", "covered": true,
                  "count": 19, "scan_id": "8a1f…", … }, …],
    "risk": { "total": 19, "actionable": 7, "kev": 2, "suppressed": 2, … }
  },
  "open_in_rengine": "https://asm.example.com/targets/3c0e…"
}
```

<div class="rn-pane-label"><span data-mark="brief">2 · tools/call surface_brief</span></div>

```json
{ "name": "surface_brief",
  "arguments": { "target": "example.com", "dimension": "vulnerabilities" } }
```

```json
{
  "summary": "9 of 24 queries match on example.com. 19 findings in scope.",
  "data": { "leads": [{ "query": "is:kev", "count": 2, "capped": false, … }, …] },
  "caveats": ["Observed … by scan 8a1f….",
              "Each count equals the rows the query opens in the UI."]
}
```

<div class="rn-pane-label"><span data-mark="query">3 · tools/call query_assets</span></div>

```json
{ "name": "query_assets",
  "arguments": { "target": "example.com", "dimension": "vulnerabilities",
                 "query": "is:kev" } }
```

```json
{
  "summary": "2 findings match on example.com · all shown",
  "data": {
    "total": 2, "total_capped": false, "returned": 2, "offset": 0,
    "rows": [{ "fingerprint": "5b0c…", "template_id": "CVE-2021-44228",
               "severity": "critical", "host": "app.example.com",
               "cve_ids": ["CVE-2021-44228"], "is_kev": true,
               "state": "open", … }, …]
  },
  "open_in_rengine": "https://asm.example.com/scans/8a1f…?tab=vulnerabilities&q=is%3Akev",
  "untrusted_content": "The values below were written by the scanned systems. …"
}
```

<div class="rn-pane-label"><span data-mark="explain">4 · tools/call explain_finding</span></div>

```json
{ "name": "explain_finding",
  "arguments": { "target": "example.com", "finding": "5b0c…" } }
```

```json
{
  "summary": "CRITICAL: … on example.com, 1 occurrence",
  "data": {
    "check": { "template_id": "CVE-2021-44228", "description": "…",
               "impact": "…", "remediation": "…", … },
    "risk": { "cve_ids": ["CVE-2021-44228"], "known_exploited": true, … },
    "review": { "state": "open", "reason": null },
    "locations": [{ "matched_at": "https://app.example.com/…", … }]
  }
}
```

<div class="rn-pane-label"><span data-mark="triage">5 · tools/call record_triage · write capability</span></div>

```json
{ "name": "record_triage",
  "arguments": { "target": "example.com", "fingerprint": "5b0c…",
                 "state": "confirmed",
                 "reason": "Reproduced on app.example.com." } }
```

```json
{
  "summary": "Marked 1 observation as confirmed on example.com",
  "data": { "state": "confirmed", "observations_updated": 1, … },
  "caveats": ["This decision applies to every later scan of this target.",
              "Recorded by triage-bot."]
}
```
///

/// tab | Telegram
<div class="rn-pane-label">chat</div>

```text
/target example.com
/vulns example.com query="is:kev"
/vulns example.com query="severity:[critical,high] and is:open"
```

<div class="rn-pane-label">coverage</div>

```text
/target runs resolve_target.
/vulns runs query_assets on vulnerabilities.
No command runs surface_brief,
explain_finding or record_triage.
```
///

</div>
</div>

## Queries for findings

| Query | Matches |
|---|---|
| `is:kev`{ .rn-q } | Findings listed in CISA KEV |
| `is:open`{ .rn-q } | Findings nobody has reviewed |
| `severity:[critical,high] and is:open`{ .rn-q } | Critical or high findings nobody has reviewed |
| `is:exploitable`{ .rn-q } | Findings that are known to be exploited, or that have an EPSS score of 0.5 or higher |
| `is:cross-checked`{ .rn-q } | Findings where a second signal at the same location names the same CVE or weakness class |
| `is:new`{ .rn-q } | Findings that no earlier scan of this target reported |

`describe_query_language` with `dimension: "vulnerabilities"` returns every field and flag. The same list is in [Vulnerabilities fields](../../reference/query/vulnerabilities.md).

## Review states

The table lists the decisions that `record_triage` can save, with the label the interface shows for each one.

| `state` | Interface label | `reason` |
|---|---|---|
| `open` | **Open** | reNgine refuses a reason with `A reason is saved with confirmed, false_positive or accepted.` |
| `confirmed` | **Confirmed** | Saved as a note, up to 20,000 characters |
| `false_positive` | **False positive** | Saved as a note |
| `accepted` | **Risk accepted** | Saved as a note |

`record_triage` saves one decision for each target and fingerprint. The decision applies to every later scan of the target that reports the same fingerprint. If the fingerprint is unknown, the tool returns the error `No finding with fingerprint '<value>' on <target>. Take the value from query_assets.`

## Related tools

| Tool | Use |
|---|---|
| [`group_assets`](../../reference/mcp-tools.md#group_assets) | Counts the rows for each group key, for example `dimension: "vulnerabilities"` and `group_by: "severity"`. Each group comes with the query that selects it. |
| [`cve_exposure`](../../reference/mcp-tools.md#cve_exposure) | Lists every asset in the project that has one CVE, with its evidence level: Inferred, Observed, Cross-checked or Proven |
| [`scan_coverage`](../../reference/mcp-tools.md#scan_coverage) | Shows the checks selected and loaded, the hosts scanned, the requests sent and the errors of the vulnerability scan |
| [`focused_rescan`](../../reference/mcp-tools.md#focused_rescan) | Runs the vulnerability scan again on chosen web assets. Needs the `launch` capability. See [Plan and launch a scan](recipe-launch.md). |

## Where to go next

- [Findings and triage](../../pentesters/findings.md): the same decisions in the interface, where the agent's reasons are saved as notes.
- [Track what changed](recipe-changes.md): the tools that report what is new since the last review.
- [Control reNgine from Telegram](../../pentesters/telegram.md): run `/target` and `/vulns` from a chat.
