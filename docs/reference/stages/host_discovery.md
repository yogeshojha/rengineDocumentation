---
title: Host discovery
description: Sweep a netblock for addresses that answer before port scanning. The stage sends traffic to the target.
sources:
  - "stages/host_discovery/stage.py:19"
  - stages/host_discovery/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 109
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `host_discovery` |
| Group | Addresses |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 2 of 8 |
| Depends on | [Seed resolution](seed_resolution.md) |
| Input | None |
| Output | `addresses` |
| Adds results to | [IP addresses](../query/ips.md) |
| Tools | `naabu` |
| API keys | None |
| Target types | ASN, CIDR range |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: IpAddress.is_alive.

## Request rate

The stage runs `naabu` with a timeout of 5 s and 1 retry. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 150 | 30 |
| Normal | 150 | 30 |
| Aggressive | 450 | 60 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Find responding addresses | boolean | `true` |  | Sweep a netblock for addresses that answer before port scanning. |

