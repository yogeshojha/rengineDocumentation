---
title: Content discovery
description: Guess common paths and files on every web asset. The stage sends traffic to the target.
sources:
  - "stages/content_discovery/stage.py:41"
  - stages/content_discovery/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 524
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `content_discovery` |
| Group | Endpoints |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 6 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `http_assets` |
| Output | `endpoints` |
| Adds results to | [Endpoints](../query/endpoints.md) |
| Tools | `ffuf` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | No |
| In the Default engine | No |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: Endpoint rows with source fuzz.

## Request rate

The stage runs `ffuf` with a timeout of 8 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | 50 | 40 |
| Normal | 50 | 40 |
| Aggressive | 133 | 80 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Guess paths and files | boolean | `false` |  | Request wordlist paths on every web asset. One request per word per web asset. |
| `wordlist` | Wordlist | string | `common-content` | At most 64 characters | List to guess from. Custom lists are uploaded in the Arsenal. |
| `wordlist_limit` | Words to try | integer | `1000` | 50 to 200000 | Words tried per web asset, from the top of the list. |
| `max_minutes` | Time budget (min) | integer | `20` | 1 to 480 | Stop after this many minutes. Web assets cut short are reported. |
| `max_hosts` (advanced) | Web assets to guess against | integer | `25` | 1 to 1000 | Web assets that answered are picked first. |

