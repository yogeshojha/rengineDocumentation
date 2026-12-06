---
title: Cloud storage
description: Find storage buckets named after the target and report which are open. The stage sends traffic to the target.
sources:
  - "stages/cloud_storage/stage.py:61"
  - stages/cloud_storage/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 607
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">capability</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `cloud_storage` |
| Group | Analysis |
| Role | Capability. You select it in a scan engine or a custom scan |
| Step | 7 of 8 |
| Depends on | [HTTP probe](http_probe.md), [Seed resolution](seed_resolution.md), [Subdomain discovery](subdomain_discovery.md) |
| Input | `endpoints`, `hosts`, `http_assets` |
| Output | None |
| Adds results to | None |
| Tools | None |
| API keys | None |
| Target types | Domain, URL |
| On by default | No |
| In the Default engine | No |
| Sends traffic to the target | Yes |
| At passive intensity | Runs, but skips what sends traffic to the target |

What it stores in the database: CloudBucket rows for the target (cloud_buckets table), with the provider, the URL and the access each bucket allows. Not a surface dimension.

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
| `enabled` | Cloud storage | boolean | `false` |  | Find storage buckets named after the target and report which are open. |
| `guess` | Guess bucket names | boolean | `true` |  | Try the target's name joined with common words, not only names the scan found. |
| `words` (advanced) | Words | array | `backup`, `backups`, `assets`, `static`, `media`, `files`, `uploads`, `images`, `data`, `public`, `private`, `dev`, and 8 more | At most 50 items | Words joined to the name: example-backup, example-assets. |

