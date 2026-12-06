---
title: WAF detection
description: Fingerprint web application firewalls in front of live web assets. The stage sends traffic to the target.
sources:
  - "stages/waf_detect/stage.py:18"
  - stages/waf_detect/
  - stages/registry.py
revised: 2026-12-06
generated: scripts/gen_stages.py
layout: reference
nav_order: 517
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `waf_detect` |
| Group | Web |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 6 of 8 |
| Depends on | [HTTP probe](http_probe.md) |
| Input | `http_assets` |
| Output | None |
| Adds results to | [Web assets](../query/web-assets.md) |
| Tools | `wafw00f` |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: HttpAsset.waf.

## Request rate

The stage bases its rate and threads on the `httpx` profile. The rate and the number of threads depend on the intensity of the run.

wafw00f sends up to 14 requests to each web asset. One wafw00f process checks up to 25 web assets, and no more than the rate divided by 14. The threads are the wafw00f processes that run at the same time. The stage checks up to 500 web assets, and each process can run for up to 600 s.

| Intensity | Rate per second | Threads |
|---|---|---|
| Normal | 150 | 6 |
| Aggressive | 400 | 12 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Detect WAFs | boolean | `true` |  | Fingerprint web application firewalls in front of live web assets. |

