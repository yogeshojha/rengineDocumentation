---
title: Track what changed
description: what_changed reports new rows across a project, compare_runs compares two runs of one target, and query_assets with is:new lists the new rows of one run.
layout: pane
sources:
  - mcp/tools/what_changed.py
  - mcp/tools/compare_runs.py
  - mcp/tools/query_assets.py
  - mcp/tools/resolve_target.py
  - api/app/services/dashboard_overview.py
  - api/app/services/target_summary.py
  - shared/definitions/dashboard.py
  - shared/definitions/compare.py
  - shared/definitions/asset_query.py
  - shared/services/asset_query/predicates.py
  - frontend/src/lib/config/compare.ts
  - channels/commands.py
revised: 2026-12-07
---

All three tools need only the `read` capability. The interface makes the same comparisons, see [Compare runs and What's new](../../pentesters/compare-runs.md).

| Question | Tool | What it looks at | Capability |
|---|---|---|---|
| New rows across a project | `what_changed` | Every target of a project, over `7d`, `14d` or `30d` | `read` |
| Differences between two runs | `compare_runs` | Two runs of one target | `read` |
| New rows in one run | `query_assets` with `is:new` | One run of one target, or the project | `read` |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Changes across a project { #what-changed-across-a-project }

1. **Choose the window.** Call [`what_changed`](../../reference/mcp-tools.md#what_changed) with `window` set to `7d`, `14d` or `30d`. The default is `7d`, and reNgine treats any other value as `7d`. `project_id` is required when the key can use several projects. <span class="rn-ref" data-tab="MCP" data-mark="window">Shown in the pane</span>
2. **Read the target counts.** `data.targets` counts the targets of the project. The counts are `total`, `scanned`, `never_scanned`, `stale` and `monitored`. A target is stale when its most recent run started more than 30 days ago. <span class="rn-ref" data-tab="MCP" data-mark="targets">Shown in the pane</span>
3. **Read the changes.** `data.changes` lists up to 30 targets. Each target has `runs`, `last_scan_at`, `last_status` and three change fields. A dimension is one kind of scan result, such as web assets or findings. <span class="rn-ref" data-tab="MCP" data-mark="changes">Shown in the pane</span>
    - `new` counts the new rows for each dimension. A row counts when a run in the window reported it for the first time and that run had a baseline, which is an earlier scan to compare with.
    - `first_time_covered` lists the dimensions that a run in the window covered for the first time.
    - `web_assets_gone` counts the web assets that the newest completed run in the window did not find any more.
4. **Read the caveats.** The caveats count the targets that are not listed, the targets that were never scanned, the targets with a stale last run, and the runs that failed in the window. The overview has a limit of 40 targets. When it reaches this limit, the summary and the caveat about targets not listed start with `At least`. <span class="rn-ref" data-tab="MCP" data-mark="caveats">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>What changed</b><span>acme project · 7d</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="window">tools/call</span></div>

```json
{ "name": "what_changed", "arguments": { "window": "7d" } }
```

<div class="rn-pane-label">result · structuredContent</div>

```json
{ "summary": "2 targets changed in the last 7d", "data": { "window": "7d", … } }
```

<div class="rn-pane-label"><span data-mark="targets">data.targets</span></div>

```json
{ "total": 14, "scanned": 12, "never_scanned": 2, "stale": 2, "monitored": 3 }
```

<div class="rn-pane-label"><span data-mark="changes">data.changes</span></div>

```json
[
  { "target": "example.com", "type": "domain", "runs": 2,
    "last_scan_at": "2026-10-02T09:14:00Z", "last_status": "completed",
    "new": { "web_assets": 3, "services": 1, "vulnerabilities": 2 },
    "first_time_covered": [], "web_assets_gone": 1 },
  { "target": "example.org", "type": "domain", "runs": 1, …,
    "new": {}, "first_time_covered": ["web_assets", "endpoints"],
    "web_assets_gone": 0 }
]
```

<div class="rn-pane-label"><span data-mark="caveats">caveats</span></div>

```json
["2 targets not scanned.", "2 targets have a stale last run."]
```
///

/// tab | Telegram
<div class="rn-pane-label">chat</div>

```text
/changes 7d
/changes 30d
```

<div class="rn-pane-label">coverage</div>

```text
/changes runs what_changed. The bare
value fills window. Default 7d.
```
///

</div>
</div>

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Compare two runs of a target

1. **Choose the runs.** Call [`compare_runs`](../../reference/mcp-tools.md#compare_runs) with `target`. reNgine compares the two most recent full runs of the target that are not pending, running or paused. To choose the runs, send `current`, which is a scan id, and optionally `baseline`. Without `baseline`, reNgine uses the run before `current`. If the target has fewer than two such runs, the tool returns `<target> has fewer than two finished full runs.` <span class="rn-ref" data-tab="MCP" data-mark="runs">Shown in the pane</span>
2. **Check that the two runs can be compared.** `comparability` has one value for the whole comparison and one for each dimension. `run_setup` lists the settings that are different. `runs_between` counts the runs of the target that happened between the two. <span class="rn-ref" data-tab="MCP" data-mark="verdict">Shown in the pane</span>
3. **Read the counts.** Each entry of `dimensions` has `appeared`, `changed`, `disappeared`, `unconfirmed` and `unchanged`. It also has the totals `was` and `now`. If one of the runs did not scan a dimension, that dimension reports `covered: false`. <span class="rn-ref" data-tab="MCP" data-mark="verdict">Shown in the pane</span>
4. **List the changes.** Call the tool again with `dimension`, for example `vulnerabilities`. `changes` lists up to 25 rows. Each row has a verb, the asset, its location, the severity and the fields that changed. `changes_total` is the full count. For a dimension with `covered: false`, `changes` is empty and `changes_total` is 0. <span class="rn-ref" data-tab="MCP" data-mark="verdict">Shown in the pane</span>

`comparability` has one of the values in this table.

| `comparability` | Interface label | Meaning |
|---|---|---|
| `like_for_like` | **Comparable** | The runs used the same settings and did the same work |
| `settings_differ` | **Settings differ** | The runs used different settings |
| `quality_differs` | **Runs differ in depth** | The runs did different amounts of work |
| `not_covered` | **Coverage differs** | One run did not scan the dimension |

When the later run is still running, reNgine reports the rows that are missing from it as `unconfirmed` and not as disappeared. For the same comparison in the interface, see [Compare runs](../../pentesters/compare-runs.md).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Compare runs</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="runs">tools/call</span></div>

```json
{ "name": "compare_runs",
  "arguments": { "target": "example.com", "dimension": "vulnerabilities" } }
```

<div class="rn-pane-label"><span data-mark="verdict">result · structuredContent</span></div>

```json
{
  "summary": "…",
  "data": {
    "baseline": { "scan_id": "51d2…", "engine": "Default", … },
    "current": { "scan_id": "8a1f…", "engine": "Default", … },
    "comparability": "like_for_like",
    "run_setup": [],
    "runs_between": 0,
    "dimensions": [
      { "dimension": "vulnerabilities", "comparability": "like_for_like",
        "covered": true, "appeared": 2, "changed": 1, "disappeared": 1,
        "unconfirmed": 0, "unchanged": 15, "was": 17, "now": 19 },
      …
    ],
    "changes": [
      { "verb": "appeared", "asset": "…", "where": "app.example.com",
        "severity": "critical", "fields": [] },
      …
    ],
    "changes_total": 4
  },
  "open_in_rengine": "https://asm.example.com/scans/compare?current=8a1f…&baseline=51d2…",
  "untrusted_content": "The values below were written by the scanned systems. …"
}
```

<div class="rn-pane-label"><span data-mark="runs">by scan id</span></div>

```json
{ "name": "compare_runs",
  "arguments": { "current": "8a1f…", "baseline": "51d2…" } }
```

<div class="rn-pane-label">caveats</div>

```text
The runs are not like for like. Read the per-dimension comparability.
The runs were set up differently: <setting> <before> → <after>.
<n> other runs of this target ran between these two.
A like-for-like run exists: <engine>, scan <id>.
The later run is live. Missing rows are reported as unconfirmed.
```
///

</div>
</div>

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Find new rows in a run

reNgine marks a row as new when an earlier scan of the same target recorded rows of that dimension and no earlier scan recorded this row. The earlier scan is the baseline.

The first scan of a target that covers a dimension has no baseline and reports nothing in that dimension as new. The interface uses the same rule, see [What counts as new](../../pentesters/attack-surface.md#new-rows-and-the-baseline).

1. **Check that there is a baseline.** Call `resolve_target`. Each covered dimension in `data.surface` has a `previous` field. It is the count from the scan that covered the dimension before this one. `previous` is `null` when no earlier scan covered the dimension, and nothing in the dimension counts as new. For web assets, `added` and `gone` count the rows that the latest run found and lost, compared with the run before it. <span class="rn-ref" data-tab="MCP" data-mark="baseline">Shown in the pane</span>
2. **Query the new rows.** Call [`query_assets`](../../reference/mcp-tools.md#query_assets) with a dimension and `is:new`. `is:new` works alone or with other filters. With `target`, the query reads the most recent scan that covered the dimension. Without `target`, the query reads every target of the project. <span class="rn-ref" data-tab="MCP" data-mark="new">Shown in the pane</span>
3. **Filter by date.** Add a date field to `is:new`, such as `is:new and seen:<7d` on endpoints, services, addresses, findings and secrets. For web assets, the date field is `discovered`. <span class="rn-ref" data-tab="MCP" data-mark="date">Shown in the pane</span>

| Dimension | `is:new` matches a row that |
|---|---|
| `web_assets` | Was not in any earlier scan of this target |
| `endpoints` | Was not in any earlier scan of this target |
| `services` | Was not open in an earlier scan of this target |
| `ips` | Was not recorded by an earlier scan of this target |
| `vulnerabilities` | Was not reported by an earlier scan of this target |
| `secrets` | Was not read by an earlier scan of this target |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>New rows</b><span>example.com</span></div>

/// tab | MCP
<div class="rn-pane-label"><span data-mark="baseline">resolve_target · data.surface entry</span></div>

```json
{ "dimension": "web_assets", "covered": true, "count": 42,
  "previous": 40, "added": 3, "gone": 1, "is_latest_scan": true, … }
```

<div class="rn-pane-label"><span data-mark="new">tools/call</span></div>

```json
{ "name": "query_assets",
  "arguments": { "target": "example.com", "dimension": "web_assets",
                 "query": "is:new and is:live" } }
```

<div class="rn-pane-label"><span data-mark="date">with a date</span></div>

```json
{ "name": "query_assets",
  "arguments": { "target": "example.com", "dimension": "vulnerabilities",
                 "query": "is:new and seen:<7d and severity:[critical,high]" } }
```
///

/// tab | Telegram
<div class="rn-pane-label">chat</div>

```text
/vulns example.com query="is:new"
```

<div class="rn-pane-label">coverage</div>

```text
/vulns runs query_assets on findings.
No command runs compare_runs.
```
///

</div>
</div>

## Where to go next

- [Triage a target](recipe-triage.md): review the new findings.
- [Your attack surface](../../pentesters/attack-surface.md#new-rows-and-the-baseline): how the baseline decides what counts as new.
- [Control reNgine from Telegram](../../pentesters/telegram.md): run `/changes` from a chat.
