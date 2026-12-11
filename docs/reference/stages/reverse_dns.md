---
title: Reverse DNS
description: Resolve PTR records for every discovered IP. The stage sends no traffic to the target.
sources:
  - "stages/reverse_dns/stage.py:21"
  - stages/reverse_dns/
  - stages/registry.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
nav_order: 206
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `reverse_dns` |
| Group | Addresses |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 3 of 8 |
| Depends on | [Host discovery](host_discovery.md), [Seed resolution](seed_resolution.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `addresses` |
| Output | `hosts` |
| Adds results to | [IP addresses](../query/ips.md) |
| Tools | `dnsx` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: IpAddress.ptr_hostnames.

## Request rate

The stage runs `dnsx` with a timeout of 5 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | Not limited | 30 |
| Normal | Not limited | 30 |
| Aggressive | Not limited | 50 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Reverse DNS | boolean | `true` |  | Resolve PTR records for every discovered IP. |

