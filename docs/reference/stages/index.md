---
title: Stages
description: "Stages are the steps of a scan. This page lists every stage, the order the stages run in, and whether each one sends traffic to the target."
sources:
  - stages/registry.py
  - stages/base.py
  - stages/config.py
  - stages/presets.py
  - shared/definitions/launch.py
revised: 2026-12-07
generated: scripts/gen_stages.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_stages.py` and it reads `data/stages.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

A stage is one job in a scan, such as subdomain discovery or a port scan. reNgine has 32 stages. A scan runs the stages that are turned on, in 8 steps. The stages in one step run at the same time. The next step starts when every stage in the step has ended. A stage always runs after the stages it depends on. Some stages are deferrable, which means they can wait. reNgine runs a deferrable stage in a later step when no other stage depends on it.

<span class="rn-tag passive">Passive</span> means a stage sends no traffic to the target. <span class="rn-tag active">Active</span> means it does.

This page also lists the intensity profiles, the presets for new scan engines, the port profiles, the built-in wordlists and the limits of focused rescans.

## Execution steps

This table shows the order in which reNgine runs the stages. The stages in one row run at the same time.

| Step | Stages |
|---|---|
| 1 | [Seed assets](asset_seed.md) <span class="rn-tag passive">Passive</span>, [Seed resolution](seed_resolution.md) <span class="rn-tag passive">Passive</span>, [Subdomain discovery](subdomain_discovery.md) <span class="rn-tag active">Active</span>, [Target enrichment](target_enrichment.md) <span class="rn-tag passive">Passive</span> |
| 2 | [Host discovery](host_discovery.md) <span class="rn-tag active">Active</span>, [Session check](session_check.md) <span class="rn-tag active">Active</span>, [Subdomain takeover](takeover.md) <span class="rn-tag passive">Passive</span>, [Zone transfer](zone_transfer.md) <span class="rn-tag passive">Passive</span> |
| 3 | [CDN and cloud attribution](cdn_check.md) <span class="rn-tag passive">Passive</span>, [Netblock sweep](netblock_sweep.md) <span class="rn-tag passive">Passive</span>, [Passive port discovery](passive_ports.md) <span class="rn-tag passive">Passive</span>, [Reverse DNS](reverse_dns.md) <span class="rn-tag passive">Passive</span> |
| 4 | [Port scan](port_scan.md) <span class="rn-tag active">Active</span>, [Virtual host discovery](vhost.md) <span class="rn-tag active">Active</span> |
| 5 | [HTTP probe](http_probe.md) <span class="rn-tag active">Active</span> |
| 6 | [Broken link hijacking](broken_links.md) <span class="rn-tag passive">Passive</span>, [Content discovery](content_discovery.md) <span class="rn-tag active">Active</span>, [Origin probe](origin_probe.md) <span class="rn-tag active">Active</span>, [Service fingerprint](service_fingerprint.md) <span class="rn-tag active">Active</span>, [URL discovery](url_discovery.md) <span class="rn-tag active">Active</span>, [WAF detection](waf_detect.md) <span class="rn-tag active">Active</span> |
| 7 | [AI detection](ai_detection.md) <span class="rn-tag active">Active</span>, [Cloud storage](cloud_storage.md) <span class="rn-tag active">Active</span>, [Domain posture](dns_posture.md) <span class="rn-tag active">Active</span>, [Endpoint verification](endpoint_probe.md) <span class="rn-tag active">Active</span>, [IP enrichment](ip_enrichment.md) <span class="rn-tag passive">Passive</span>, [Lookalike domains](lookalike_domains.md) <span class="rn-tag active">Active</span>, [Hostname ownership](name_ownership.md) <span class="rn-tag passive">Passive</span>, [Screenshots](screenshot.md) <span class="rn-tag active">Active</span>, [Vulnerability scan](vulnerability_scan.md) <span class="rn-tag active">Active</span> |
| 8 | [Fuzzing](dast_scan.md) <span class="rn-tag active">Active</span>, [Response secret mining](secret_mining.md) <span class="rn-tag passive">Passive</span> |

## All stages

This table lists every stage. It shows the key of the stage in the engine YAML, whether the stage sends traffic, and what it does at passive intensity.

| Stage | Key | Group | Role | Reach | Passive intensity | Default |
|---|---|---|---|---|---|---|
| [Seed assets](asset_seed.md) | `asset_seed` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | No |
| [Seed resolution](seed_resolution.md) | `seed_resolution` | Addresses | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Subdomain discovery](subdomain_discovery.md) | `subdomain_discovery` | Hosts | capability | <span class="rn-tag active">Active</span> | Runs in part | Yes |
| [Target enrichment](target_enrichment.md) | `target_enrichment` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Host discovery](host_discovery.md) | `host_discovery` | Addresses | capability | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Session check](session_check.md) | `session_check` | Web | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Subdomain takeover](takeover.md) | `takeover` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Zone transfer](zone_transfer.md) | `zone_transfer` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [CDN and cloud attribution](cdn_check.md) | `cdn_check` | Addresses | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Netblock sweep](netblock_sweep.md) | `netblock_sweep` | Hosts | capability | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Passive port discovery](passive_ports.md) | `passive_ports` | Services | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Reverse DNS](reverse_dns.md) | `reverse_dns` | Addresses | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Port scan](port_scan.md) | `port_scan` | Services | capability | <span class="rn-tag active">Active</span> | Skipped | No |
| [Virtual host discovery](vhost.md) | `vhost` | Hosts | capability | <span class="rn-tag active">Active</span> | Skipped | No |
| [HTTP probe](http_probe.md) | `http_probe` | Web | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Broken link hijacking](broken_links.md) | `broken_links` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Content discovery](content_discovery.md) | `content_discovery` | Endpoints | capability | <span class="rn-tag active">Active</span> | Skipped | No |
| [Origin probe](origin_probe.md) | `origin_probe` | Services | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Service fingerprint](service_fingerprint.md) | `service_fingerprint` | Services | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [URL discovery](url_discovery.md) | `url_discovery` | Endpoints | capability | <span class="rn-tag active">Active</span> | Runs in part | Yes |
| [WAF detection](waf_detect.md) | `waf_detect` | Web | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [AI detection](ai_detection.md) | `ai_detection` | Analysis | capability | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Cloud storage](cloud_storage.md) | `cloud_storage` | Analysis | capability | <span class="rn-tag active">Active</span> | Runs in part | No |
| [Domain posture](dns_posture.md) | `dns_posture` | Hosts | support | <span class="rn-tag active">Active</span> | Runs in part | Yes |
| [Endpoint verification](endpoint_probe.md) | `endpoint_probe` | Endpoints | support | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [IP enrichment](ip_enrichment.md) | `ip_enrichment` | Addresses | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Lookalike domains](lookalike_domains.md) | `lookalike_domains` | Analysis | capability | <span class="rn-tag active">Active</span> | Runs in part | Yes |
| [Hostname ownership](name_ownership.md) | `name_ownership` | Hosts | support | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |
| [Screenshots](screenshot.md) | `screenshot` | Web | capability | <span class="rn-tag active">Active</span> | Skipped | Yes |
| [Vulnerability scan](vulnerability_scan.md) | `vulnerability_scan` | Vulnerabilities | capability | <span class="rn-tag active">Active</span> | Skipped | No |
| [Fuzzing](dast_scan.md) | `dast_scan` | Vulnerabilities | capability | <span class="rn-tag active">Active</span> | Skipped | No |
| [Response secret mining](secret_mining.md) | `secret_mining` | Analysis | capability | <span class="rn-tag passive">Passive</span> | Runs unchanged | Yes |

**Role** shows how a stage becomes part of a run. You select a capability stage in a scan engine or a custom scan. reNgine runs a support stage when a stage you selected needs its output, or when its own input is available. reNgine adds an always-on stage as soon as any stage is selected. **Runs in part** means the stage runs but skips what sends traffic to the target. **Default** shows whether the stage is on in the catalog defaults.

## Intensity

Intensity sets how much traffic reNgine sends to the target. This table shows the text that the interface has for each level.

| Intensity | Interface text |
|---|---|
| Passive | Findings come from public sources only. No request reaches the target. |
| Normal | 150 requests a second per tool. 1,000 packets a second for the port scan. |
| Aggressive | 400 requests a second per tool. 3,000 packets a second for the port scan, and higher concurrency. |
| Custom | Rates and concurrency set per tool. An empty value uses the preset. |

### Profiles

Each cell shows the rate per second and the number of threads a tool uses at that intensity. Passive and Normal share one transport profile. At Passive intensity, the stages that send traffic do not run.

| Tool | Passive | Normal | Aggressive | Timeout |
|---|---|---|---|---|
| `httpx` | 150 / 150 | 150 / 150 | 400 / 300 | 10 s |
| `naabu` | 1000 / 100 | 1000 / 100 | 3000 / 200 | 3 s |
| `nuclei` | 150 / 25 | 150 / 25 | 400 / 50 | 10 s |
| `katana` | 150 / 50 | 150 / 50 | 300 / 100 | 15 s |
| `ffuf` | 150 / 40 | 150 / 40 | 400 / 80 | 8 s |
| `julius` | 150 / 20 | 150 / 20 | 400 / 40 | 5 s |
| `dnsx` | not limited / 30 | not limited / 30 | not limited / 50 | 5 s |
| `banner` | not limited / 32 | not limited / 32 | not limited / 64 | 4 s |

A custom transport sets the rate and the number of threads of `httpx`, `naabu`, `nuclei`, `katana`, `ffuf` and `julius`. reNgine lowers a rate above 10,000 a second to 10,000, and a thread count above 1,000 to 1,000. A tool's timeout comes from its profile and the **Timeout multiplier** of the scan context, up to 3,600 seconds.

### Stages at passive intensity

This table shows what runs at Passive intensity.

| Behaviour | Stages |
|---|---|
| Skipped | [AI detection](ai_detection.md), [Content discovery](content_discovery.md), [Fuzzing](dast_scan.md), [Endpoint verification](endpoint_probe.md), [Host discovery](host_discovery.md), [HTTP probe](http_probe.md), [Origin probe](origin_probe.md), [Port scan](port_scan.md), [Screenshots](screenshot.md), [Service fingerprint](service_fingerprint.md), [Session check](session_check.md), [Virtual host discovery](vhost.md), [Vulnerability scan](vulnerability_scan.md), [WAF detection](waf_detect.md) |
| Run in part, skipping what sends traffic to the target | [Cloud storage](cloud_storage.md), [Domain posture](dns_posture.md), [Lookalike domains](lookalike_domains.md), [Subdomain discovery](subdomain_discovery.md), [URL discovery](url_discovery.md) |
| Run unchanged | [Seed assets](asset_seed.md), [Broken link hijacking](broken_links.md), [CDN and cloud attribution](cdn_check.md), [IP enrichment](ip_enrichment.md), [Hostname ownership](name_ownership.md), [Netblock sweep](netblock_sweep.md), [Passive port discovery](passive_ports.md), [Reverse DNS](reverse_dns.md), [Response secret mining](secret_mining.md), [Seed resolution](seed_resolution.md), [Subdomain takeover](takeover.md), [Target enrichment](target_enrichment.md), [Zone transfer](zone_transfer.md) |

## Presets

A preset is a fixed selection of stages. A new scan engine starts from a preset and can then be changed. The preset is picked in the new engine dialog. The Passive Recon preset is a selection of stages together with passive intensity. Passive intensity itself is a separate switch that is set for each run.

| Preset | Key | Description | Intensity | Changes from the catalog defaults |
|---|---|---|---|---|
| Standard Recon | `standard` | Every stage at its default settings. | Normal | Catalog defaults |
| Passive Recon | `passive` | Only stages that send no traffic to the target. | Passive | `-session_check`, `+cloud_storage`, `-host_discovery`, `-origin_probe`, `-service_fingerprint`, `-waf_detect`, `-screenshot`, `-ai_detection`, `-endpoint_probe`, `url_discovery.providers=response_mining,archive` |
| Full Sweep | `full` | Every stage and every discovery source enabled. | Normal | `+cloud_storage`, `+port_scan`, `+vhost`, `+content_discovery`, `+vulnerability_scan`, `vulnerability_scan.surface=full`, `+dast_scan`, `subdomain_discovery.zone_transfer=True`, `subdomain_discovery.bruteforce=True`, `subdomain_discovery.permutations=True`, `url_discovery.providers=response_mining,sitemap,crawl,archive,js,api_spec` |
| Blank | `blank` | Always-on stages only. | Normal | `-lookalike_domains`, `-seed_resolution`, `-target_enrichment`, `-session_check`, `-netblock_sweep`, `-reverse_dns`, `-subdomain_discovery`, `-host_discovery`, `-cdn_check`, `-passive_ports`, `-origin_probe`, `-service_fingerprint`, `-waf_detect`, `-screenshot`, `-dns_posture`, `-takeover`, `-zone_transfer`, `-ai_detection`, `-broken_links`, `-url_discovery`, `-endpoint_probe`, `-name_ownership`, `-secret_mining` |

## Port profiles

A port profile is the set of ports that [Port scan](port_scan.md) checks. The `profile` option of the stage sets it.

| Profile | Key | Ports | Description |
|---|---|---|---|
| Web ports | `web` | 119 | Ports that commonly serve HTTP. |
| Web and sensitive | `exposure` | 161 | Web ports plus remote-access and database ports. The default. |
| Top 100 | `top-100` | 100 | The 100 most common ports. |
| Top 1000 | `top-1000` | 1,000 | The 1,000 most common ports. |
| All ports | `full` | 65,535 | Every port from 1 to 65535. |
| Custom | `custom` |  | The list or range set on the stage. |

## Wordlists

reNgine comes with these wordlists. [Subdomain discovery](subdomain_discovery.md), [Virtual host discovery](vhost.md) and [Content discovery](content_discovery.md) use the wordlist of their kind by default. Custom wordlists are uploaded in Arsenal.

| Wordlist | Key | Kind | Words | Description |
|---|---|---|---|---|
| Common subdomains | `common-subdomains` | subdomain | 4,860 | Names ranked by frequency in public DNS data. A word budget reads from the top. |
| Common virtual hosts | `common-vhosts` | vhost | 103 | Short list of virtual host names. |
| Common paths and files | `common-content` | content | 6,000 | Paths ranked by frequency on real sites, directories first. A word budget reads from the top. |

A custom wordlist can be up to 8 MB, with words of up to 63 characters.

## Focused rescans

A focused rescan runs the stages you choose again, on assets you pick from completed scans. It does not discover the target again. This table shows its limits.

| Property | Value |
|---|---|
| Stages a rescan can run | [HTTP probe](http_probe.md), [Port scan](port_scan.md), [Screenshots](screenshot.md), [Response secret mining](secret_mining.md), [URL discovery](url_discovery.md), [Virtual host discovery](vhost.md), [Vulnerability scan](vulnerability_scan.md) |
| Assets per rescan | 5,000 |
| Runs per rescan | 25 |
| Checks per rescan | 50 |

A rescan started from a dimension uses the host or the address of each row as the starting point, called the seed. It selects these stages by default.

| Dimension | Seed | Default stages |
|---|---|---|
| Web assets | host | [HTTP probe](http_probe.md) |
| Endpoints | host | [HTTP probe](http_probe.md), [URL discovery](url_discovery.md) |
| Services | address | [Port scan](port_scan.md) |
| IP addresses | address | [Port scan](port_scan.md) |
| Vulnerabilities | host | [HTTP probe](http_probe.md), [Vulnerability scan](vulnerability_scan.md) |
| Secrets | host | [HTTP probe](http_probe.md), [Response secret mining](secret_mining.md) |

