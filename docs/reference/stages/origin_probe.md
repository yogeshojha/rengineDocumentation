---
title: Origin probe
description: Request each address by IP and record what it serves without a hostname. The stage sends traffic to the target.
sources:
  - "stages/origin_probe/stage.py:39"
  - stages/origin_probe/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 515
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `origin_probe` |
| Group | Services |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 6 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `ports` |
| Output | `vulnerabilities` |
| Adds results to | [Web assets](../query/web-assets.md), [Vulnerabilities](../query/vulnerabilities.md) |
| Tools | `httpx` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |
| Findings | Reported as findings of [Vulnerability scan](vulnerability_scan.md), severities <span class="rn-sev medium">medium</span>, <span class="rn-sev low">low</span> |

What it stores in the database: HttpAsset rows for addresses requested without a hostname. Origin exposure findings (scanner rengine).

## Request rate

The stage runs `httpx` with a timeout of 10 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 150 | 30 |
| Normal | 150 | 30 |
| Aggressive | 400 | 60 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Probe addresses directly | boolean | `true` |  | Request each address by IP and record what it serves without a hostname. |
| `max_addresses` (advanced) | Address budget | integer | `2048` | 1 to 65536 | Stop after this many addresses. |

