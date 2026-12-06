---
title: Session check
description: "Check the scan context's credentials before the scan runs. The stage sends traffic to the target."
sources:
  - "stages/session_check/stage.py:30"
  - stages/session_check/
  - stages/registry.py
revised: 2026-10-03
generated: scripts/gen_stages.py
layout: reference
nav_order: 104
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `session_check` |
| Group | Web |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 2 of 8 |
| Depends on | [Seed resolution](seed_resolution.md) |
| Input | None |
| Output | None |
| Adds results to | None |
| Tools | None |
| API keys | None |
| Target types | ASN, Domain, IP address, CIDR range, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Skipped |

What it stores in the database: Nothing. The verdict is the stage's own status and note.

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Check the session before scanning | boolean | `true` |  | Request the target once with the scan context's credentials and once without. Runs only when the context carries credentials. |

