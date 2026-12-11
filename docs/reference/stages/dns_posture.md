---
title: Domain posture
description: "SPF, DMARC, DKIM, MTA-STS, DNSSEC and CAA read from each zone. The stage sends traffic to the target."
sources:
  - "stages/dns_posture/stage.py:58"
  - stages/dns_posture/
  - stages/registry.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
nav_order: 619
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

<span class="rn-tag active">Active</span> <span class="rn-tag neutral">support</span>

A stage is one step of a scan. This page lists when this stage runs, what it needs from earlier stages, what it adds to the results and its options. [Stages](index.md) lists all stages and the order they run in.

| Property | Value |
|---|---|
| Key in the engine YAML | `dns_posture` |
| Group | Hosts |
| Role | Support. reNgine runs it when a stage you selected needs its output, or when its own input is available |
| Step | 7 of 8 |
| Depends on | [Subdomain discovery](subdomain_discovery.md) |
| Input | `hosts` |
| Output | None |
| Adds results to | None |
| Tools | `dnsx` |
| API keys | None |
| Target types | Domain, URL |
| On by default | Yes |
| In the Default engine | Yes |
| Sends traffic to the target | Yes |
| At passive intensity | Runs, but skips what sends traffic to the target |

What it stores in the database: domain_posture rows, one per zone, copied onto the host rows of the zone. Not a surface dimension.

What changes at passive intensity: The MTA-STS policy file is not fetched (fetch_policy is False). DNS lookups run.

## Request rate

The stage runs `dnsx` with a timeout of 5 s. The rate and the number of threads depend on the intensity of the run.

| Intensity | Rate per second | Threads |
|---|---|---|
| Passive | Not limited | 30 |
| Normal | Not limited | 30 |
| Aggressive | Not limited | 50 |

## Options

These options are set for each stage, in the engine editor, in the engine YAML, or in the stage settings of a custom scan.

| Option | Label | Type | Default | Values | Description |
|---|---|---|---|---|---|
| `enabled` | Domain posture | boolean | `true` |  | SPF, DMARC, DKIM, MTA-STS, DNSSEC and CAA read from each zone. |
| `dkim_selectors` (advanced) | DKIM selectors probed | array | `default`, `google`, `selector1`, `selector2`, `k1`, `k2`, `s1`, `s2`, `dkim`, `mail`, `smtp`, `mandrill`, and 8 more | At most 60 items | Selector names queried under _domainkey. |

