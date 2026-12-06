---
title: Passive port discovery
description: Read ports indexed for each address by internet-wide scanners. The stage sends no traffic to the target.
sources:
  - "stages/passive_ports/stage.py:39"
  - stages/passive_ports/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 211
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `passive_ports` |
| Group | Services |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 3 of 8 |
| Depends on | [Host discovery](host_discovery.md), [Seed resolution](seed_resolution.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `addresses` |
| Output | `ports` |
| Adds results to | [Services](../query/services.md) |
| Tools | `naabu` |
| API keys | `shodan` (optional) |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: Port rows with source internetdb, and with source shodan (product, version, banner and CPE) when a Shodan key is stored.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Look up indexed ports | boolean | `true` |  | Read ports indexed for each address by internet-wide scanners. |

