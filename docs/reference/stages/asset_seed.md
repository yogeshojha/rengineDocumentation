---
title: Seed assets
description: Start a run from stored assets and assets chosen in an earlier run. The stage sends no traffic to the target.
sources:
  - "stages/asset_seed/stage.py:36"
  - stages/asset_seed/
  - stages/registry.py
revised: 2026-12-06
generated: scripts/gen_stages.py
layout: reference
nav_order: 0
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `asset_seed` |
| Group | Hosts |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 1 of 8 |
| Depends on | None |
| Input | None |
| Output | `addresses`, `hosts` |
| Adds results to | [Web assets](../query/web-assets.md), [IP addresses](../query/ips.md), [Endpoints](../query/endpoints.md), [Services](../query/services.md) |
| Tools | `dnsx` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | No |
| In the Default engine | No |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: Subdomain rows for seeded hosts, IpAddress rows (source seed), Endpoint rows for URL seeds (source import or proxy), Port rows (source seed) for URL seeds on a non-default port.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Seed chosen assets | boolean | `false` |  | Start this run from assets picked in an earlier scan. |

