---
title: CDN and cloud attribution
description: "Identify which addresses are fronted by a CDN, WAF or cloud provider. The stage sends no traffic to the target."
sources:
  - "stages/cdn_check/stage.py:21"
  - stages/cdn_check/
  - stages/registry.py
revised: 2026-12-06
generated: scripts/gen_stages.py
layout: reference
nav_order: 210
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `cdn_check` |
| Group | Addresses |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 3 of 8 |
| Depends on | [Host discovery](host_discovery.md), [Seed resolution](seed_resolution.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `addresses` |
| Output | None |
| Adds results to | [IP addresses](../query/ips.md) |
| Tools | `cdncheck` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: IpAddress rows for every known address, with cdn_type, cdn_name and is_cdn.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Attribute CDN and cloud providers | boolean | `true` |  | Identify which addresses are fronted by a CDN, WAF or cloud provider. |

