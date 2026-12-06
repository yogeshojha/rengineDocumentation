---
title: HTTP probe
description: "Probe every name and port for HTTP, technologies and titles. The stage sends traffic to the target."
sources:
  - "stages/http_probe/stage.py:146"
  - stages/http_probe/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 414
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span> <span class="rn-tag neutral">always on</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `http_probe` |
| Group | Web |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 5 of 8 |
| Depends on | [Port scan](port_scan.md), [Virtual host discovery](vhost.md) |
| Input | `addresses`, `hosts` |
| Output | `http_assets` |
| Adds results to | [Web assets](../query/web-assets.md), [Services](../query/services.md) |
| Tools | `httpx` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: HttpAsset rows. Port rows with source http_probe. HTTP fields copied onto Subdomain rows for a domain target. Subdomain rows for referenced hostnames.

## Request rate

The stage runs `httpx` with a timeout of 10 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 150 | 150 |
| Normal | 150 | 150 |
| Aggressive | 400 | 300 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Probe HTTP services | boolean | `true` |  | Probe every name and port for HTTP, technologies and titles. |

