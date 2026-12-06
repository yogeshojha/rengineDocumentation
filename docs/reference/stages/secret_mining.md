---
title: Response secret mining
description: "Credentials, tokens, keys and contacts read from stored responses. No request is sent. The stage sends no traffic to the target."
sources:
  - "stages/secret_mining/stage.py:17"
  - stages/secret_mining/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 731
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag passive">Passive</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `secret_mining` |
| Group | Analysis |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 8 of 8 |
| Depends on | [Endpoint verification](endpoint_probe.md), [HTTP probe](http_probe.md) |
| Input | `endpoints`, `http_assets` |
| Output | `secrets` |
| Adds results to | [Secrets](../query/secrets.md) |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | No |
| At passive intensity | Runs unchanged |

What it stores in the database: Secret rows read from stored responses.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Response secret mining | boolean | `true` |  | Credentials, tokens, keys and contacts read from stored responses. No request is sent. |

