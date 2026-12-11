---
title: Seed resolution
description: "Expand an IP, netblock, ASN or URL seed into individual addresses. The stage sends no traffic to the target."
sources:
  - "stages/seed_resolution/stage.py:23"
  - stages/seed_resolution/
  - stages/registry.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
nav_order: 2
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `seed_resolution` |
| Group | Addresses |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 1 of 8 |
| Depends on | None |
| Input | None |
| Output | `addresses` |
| Adds results to | [IP addresses](../query/ips.md) |
| Tools | `dnsx` |
| API keys | None |
| Target types | ASN, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: IpAddress rows with source seed, cidr_expansion or asn_expansion.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Seed resolution | boolean | `true` |  | Expand an IP, netblock, ASN or URL seed into individual addresses. |
| `asn_scan_mode` | ASN / CIDR expansion | string | `smart` | `smart`, `full` | Smart samples large netblocks. Full enumerates every host. |

