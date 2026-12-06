---
title: Virtual host discovery
description: "Find virtual hosts that DNS does not resolve, by varying the Host header. The stage sends traffic to the target."
sources:
  - "stages/vhost/stage.py:37"
  - stages/vhost/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 313
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `vhost` |
| Group | Hosts |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 4 of 8 |
| Depends on | [Reverse DNS](reverse_dns.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `hosts` |
| Output | `hosts` |
| Adds results to | [Web assets](../query/web-assets.md) |
| Tools | `ffuf` |
| API keys | None |
| Target types | Domain |
| On by default | No |
| In the Default engine | No |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: Subdomain rows for virtual hosts that answered.

## Request rate

The stage runs `ffuf` with a timeout of 8 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 150 | 40 |
| Normal | 150 | 40 |
| Aggressive | 400 | 80 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Virtual host bruteforce | boolean | `false` |  | Find virtual hosts that DNS does not resolve, by varying the Host header. |
| `wordlist` | Wordlist | string | `common-vhosts` | At most 64 characters | List of host names to try. Custom lists are uploaded in the Arsenal. |

