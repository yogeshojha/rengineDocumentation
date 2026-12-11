---
title: Netblock sweep
description: Find hosts by resolving reverse DNS across the network ranges the organisation announces. The stage sends no traffic to the target.
sources:
  - "stages/netblock_sweep/stage.py:61"
  - stages/netblock_sweep/
  - stages/registry.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
nav_order: 205
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `netblock_sweep` |
| Group | Hosts |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 3 of 8 |
| Depends on | [Host discovery](host_discovery.md), [Seed resolution](seed_resolution.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `addresses` |
| Output | `hosts` |
| Adds results to | [Web assets](../query/web-assets.md) |
| Tools | `dnsx` |
| API keys | None |
| Target types | Domain |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: Subdomain rows with source netblock for PTR names under the target.

## Request rate

The stage runs `dnsx` with a timeout of 5 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | Not limited | 50 |
| Normal | Not limited | 50 |
| Aggressive | Not limited | 83 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Netblock sweep | boolean | `true` |  | Resolve reverse DNS across the network ranges the organisation announces. |
| `max_sweep` (advanced) | Address budget | integer | `8192` | 256 to 65536 | Addresses resolved at most. A larger range is reported as partial. |

