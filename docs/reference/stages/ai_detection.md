---
title: AI detection
description: "Identify model servers, AI gateways, AI applications and MCP servers on every web asset. The stage sends traffic to the target."
sources:
  - "stages/ai_detection/stage.py:61"
  - stages/ai_detection/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 622
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `ai_detection` |
| Group | Analysis |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 7 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `http_assets` |
| Output | None |
| Adds results to | [Web assets](../query/web-assets.md) |
| Tools | `julius` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: AI service verdicts on HttpAsset rows, folded onto host rows.

## Request rate

The stage runs `julius` with a timeout of 5 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 150 | 20 |
| Normal | 150 | 20 |
| Aggressive | 400 | 40 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | AI detection | boolean | `true` |  | Identify model servers, AI gateways, AI applications and MCP servers on every web asset. About 55 requests per web asset. |
| `mcp_paths` | MCP paths | boolean | `true` |  | Send an MCP handshake to /mcp and /api/mcp on every web asset. |
| `max_minutes` | Time budget (min) | integer | `30` | 1 to 480 | Stop starting batches after this many minutes. Web assets not reached are reported. |
| `max_assets` (advanced) | Web asset budget | integer | `5000` | 1 to 100000 | Stop after this many web assets. Non-standard ports are probed first. |

