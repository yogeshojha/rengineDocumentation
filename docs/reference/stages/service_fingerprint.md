---
title: Service fingerprint
description: Identify the software behind every non-web port from its service banner. The stage sends traffic to the target.
sources:
  - "stages/service_fingerprint/stage.py:27"
  - stages/service_fingerprint/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 516
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `service_fingerprint` |
| Group | Services |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 6 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `ports` |
| Output | None |
| Adds results to | [Services](../query/services.md) |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: Port service_name, product, version, banner and tls (source banner).

## Request rate

The stage runs `banner` with a timeout of 4 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | Not limited | 32 |
| Normal | Not limited | 32 |
| Aggressive | Not limited | 64 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Fingerprint services | boolean | `true` |  | Identify the software behind every non-web port from its service banner. |
| `max_services` (advanced) | Service budget | integer | `2000` | 1 to 50000 | Stop after this many ports. |

