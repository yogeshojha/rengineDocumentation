---
title: IP enrichment
description: "Resolve ASN, network operator and country for every IP address the scan found. The stage sends no traffic to the target."
sources:
  - "stages/ip_enrichment/stage.py:50"
  - stages/ip_enrichment/
  - stages/registry.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
nav_order: 627
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">support</span> <span class="rn-tag neutral">always on</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `ip_enrichment` |
| Group | Addresses |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 7 of 8 |
| Depends on | [Origin probe](origin_probe.md), [Passive port discovery](passive_ports.md), [Reverse DNS](reverse_dns.md), [Service fingerprint](service_fingerprint.md) |
| Input | None |
| Output | None |
| Adds results to | [IP addresses](../query/ips.md) |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: IpAddress rows for every address the scan found, with ASN, operator and country.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Enrich IPs | boolean | `true` |  | Resolve ASN, network operator and country for every IP address. |

