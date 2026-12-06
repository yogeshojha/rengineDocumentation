---
title: Broken link hijacking
description: Report embedded resources loaded from a domain that can now be registered. The stage sends no traffic to the target.
sources:
  - "stages/broken_links/stage.py:15"
  - stages/broken_links/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 523
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `broken_links` |
| Group | Hosts |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 6 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `http_assets` |
| Output | `vulnerabilities` |
| Adds results to | [Vulnerabilities](../query/vulnerabilities.md) |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |
| Findings | Reported as findings of [Vulnerability scan](vulnerability_scan.md), severities <span class="rn-sev high">high</span>, <span class="rn-sev medium">medium</span>, <span class="rn-sev low">low</span> |

What it stores in the database: Findings for embedded resources on a registrable domain.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Check broken links | boolean | `true` |  | Report embedded scripts, frames and stylesheets loaded from a domain that no longer exists and can be registered. |

