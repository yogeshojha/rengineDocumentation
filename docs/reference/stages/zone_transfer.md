---
title: Zone transfer
description: Report a zone that handed over its whole contents during discovery. The stage sends no traffic to the target.
sources:
  - "stages/zone_transfer/stage.py:106"
  - stages/zone_transfer/
  - stages/registry.py
revised: 2026-12-06
generated: scripts/gen_stages.py
layout: reference
nav_order: 121
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `zone_transfer` |
| Group | Hosts |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 2 of 8 |
| Depends on | [Subdomain discovery](subdomain_discovery.md) |
| Input | `hosts` |
| Output | `vulnerabilities` |
| Adds results to | [Vulnerabilities](../query/vulnerabilities.md) |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |
| Findings | Reported as findings of [Vulnerability scan](vulnerability_scan.md), severities <span class="rn-sev high">high</span> |

What it stores in the database: One finding with template rengine-zone-transfer, severity high.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Report an open zone transfer | boolean | `true` |  | Record a finding when the zone handed over its contents during discovery. |

