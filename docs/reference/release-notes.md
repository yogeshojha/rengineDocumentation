---
title: Release notes 3.0.0
description: reNgine 3.0.0, codename Sirius, is a new code base with a new data model. This page lists what it contains and what changes for a 2.x instance.
sources:
  - VERSION
  - README.md
  - docker-compose.prod.yml
  - .github/workflows/build.yml
  - install.sh
  - deploy/rengine
  - api/app/main.py
  - api/app/core/validation_errors.py
  - shared/definitions/features.py
  - api/app/api/v1/access_keys.py
  - .github/SECURITY.md
  - shared/definitions/tripwires.py
  - CHANGELOG.md
revised: 2026-12-09
---

Each item links to its page. Earlier releases are listed in [`CHANGELOG.md`](https://github.com/yogeshojha/rengine/blob/master/CHANGELOG.md) on GitHub. [About the project](about.md) has the licence and the support channels.

## Release candidate

3.0.0-rc.2 is the second release candidate of 3.0.0. It is installed by its tag, `install.sh --tag v3.0.0-rc.2`. See [Install reNgine](../pentesters/install.md). An rc.1 install moves to it with `sudo rengine update v3.0.0-rc.2`. The update check does not offer a release candidate.

These are fixed since 3.0.0-rc.1:

- On a host with less than 12 GB of memory, an update of a source install with `--build` stops the workers before it builds. See [Update a source install](../pentesters/update.md#source-installs).
- An update with `--build` clears the build cache that no image shares. See [Build from source](../pentesters/install.md#build-from-source).
- The scan summary counts an administrative or database port only when a scan reached it. See [Notifications](../pentesters/notifications.md#the-run-summary).
- The Passive Recon preset reads public archives in URL discovery. See [Scan engines and intensity](../pentesters/scan-engines.md).
- Public archives get a 180-second request timeout, and an archive that does not answer is named on the source's coverage row.

These are the known issues of 3.0.0-rc.2:

| Issue | Workaround |
|---|---|
| On Ubuntu 26.04, `sudo rengine update` with its output piped to another command, such as `tee`, stops at **Saving a database snapshot** and does not continue. | Run `sudo rengine update` without a pipe. |
| Reverse DNS can read a run's addresses before they are recorded and store no PTR names. A comparison of two runs then lists those addresses as changed. | None. The next release fixes it. |

## Upgrading from 2.x

reNgine 3.0 is a complete rewrite, built from scratch. It is not backwards compatible with 2.x: a 2.x database, scan engine, API client or configuration does not work with 3.0. A move to 3.0 is a new instance from [the installer](../pentesters/install.md), with the targets added again.

reNgine 2.x and earlier get no further fixes or security updates. Security fixes go to 3.0.x. See [Report a vulnerability](../developers/security-reporting.md).

## Platform

This table shows what reNgine 3.0.0 runs on:

| Part | 3.0.0 |
|---|---|
| API | FastAPI on Python 3.13 |
| Interface | Svelte 5 and SvelteKit 2 on Node.js 22 |
| Workers | Celery: worker-scans, worker-control, worker-default and worker-beat |
| Database | PostgreSQL 16 |
| Queues and cache | Two Redis 8 instances |
| Proxy | Caddy 2, which serves the interface and the API from one origin |
| Images | `yogeshojha/rengine-api`, `-worker` and `-frontend` on Docker Hub and the GitHub Container Registry, for amd64 and arm64 |

[How reNgine works](../developers/architecture.md) describes how the parts fit together. [Pinned tool versions](tool-versions.md) lists the version of each tool.

## Install and run

- An installer, `install.sh`, with four exposure modes: `--domain`, `--ip`, `--local`, and an own certificate with `--tls-cert` and `--tls-key`. It sets the size of the instance from the memory of the host. See [Install reNgine](../pentesters/install.md).
- The `rengine` command, which manages an instance, with {{ counts.cli_commands }} commands: start, stop, restart, status, logs, scale, update, backup, restore, reset-password, tls show, tls set, tls check, uninstall and version. See [rengine CLI](cli.md).
- Backup archives protected with a passphrase, a database snapshot before each update, and rollback to a tagged release. See [Back up and restore](../pentesters/backup.md) and [Update and roll back](../pentesters/update.md).
- A Toolbox for one-off lookups: WHOIS, DNS, IP address, HTTP probe, subdomains, CVE and domains by organization. See [The Toolbox](../pentesters/toolbox.md).
- Two instance modes, bug bounty and corporate. See [Bug bounty and corporate modes](../pentesters/instance-modes.md).
- Two privilege levels, user and administrator, and two-factor authentication. See [Users and two-factor authentication](../pentesters/users.md).
- Per-user project access and features. An administrator sets the projects each standard user opens and the features it can use, such as Scanning, AI or Bounty Hub. See [Project access](../pentesters/users.md#project-access) and [Features](../pentesters/users.md#features).
- Access keys for the API, created on the profile with the current password. See [Access keys](../pentesters/access-keys.md).
- An **About reNgine** dialog with the release and every pinned tool version, in a form to paste into a bug report. See [Report an issue](../pentesters/troubleshooting.md#report-an-issue).
- A daily update check. Administrators see **Update available** in the sidebar, with the notes of every newer release and the update command. See [Update notice](../pentesters/update.md#update-notice).

## Scanning

- {{ counts.stages }} stages in {{ counts.steps }} execution steps. See [Stages](stages/index.md).
- Scan engines written in YAML, the built-in Default engine and four presets. See [Scan engines and intensity](../pentesters/scan-engines.md).
- Passive, Normal and Aggressive intensity. See [Scan engines and intensity](../pentesters/scan-engines.md).
- A scan surface planner for the vulnerability scan. It sorts the inputs, groups web assets into origins, runs checks in tiers within a time budget, and confirms findings on equivalent web assets by replay. See [How the vulnerability scan picks its targets](../pentesters/scan-surface.md).
- Fuzzing with nuclei and dalfox behind a reflection probe, and out-of-band checks through a self-hosted or public interactsh server. See [Fuzzing and callbacks](../pentesters/fuzzing.md).
- Scan contexts for scope, authentication, rate limits and a proxy. See [Scan contexts](../pentesters/scan-contexts.md).
- One-off, interval, daily and cron schedules. See [Schedule scans](../pentesters/schedules.md).
- A limit on how many scans run at the same time, with a queue in launch order. Also tags on runs, and separate workers for scan stages, scan control and background jobs. See [Run a scan](../pentesters/run-a-scan.md).
- API keys for 23 providers, including the 16 keyed subfinder sources, Netlas, and Shodan banners without a port scan. See [API keys](../pentesters/api-keys.md).
- Arsenal for checks, wordlists and threat intelligence feeds. Also data retention windows for scan history, screenshots and stored responses. See [Arsenal](../pentesters/arsenal.md) and [Settings](../pentesters/settings.md).
- Pause, resume and cancel for running scans, focused rescans of chosen assets, and daily runs that test targets against new checks. See [Focused rescans](../pentesters/focused-rescans.md).
- The source IP of each run. reNgine checks it at the start and the end of the scan, through the scan's proxy. See [Match the scan to the target's logs](../pentesters/run-a-scan.md#source-ip).

## Results

- Seven dimensions: web assets, endpoints, services, IP addresses, vulnerabilities, software and secrets. See [Your attack surface](../pentesters/attack-surface.md).
- One query language over every dimension, with {{ counts.query_fields }} fields and {{ counts.query_flags }} flags. See [Search the attack surface](../pentesters/query.md).
- Timeline views on web assets, screenshots, services and findings across the last 10, 25 or 50 runs. See [Timeline](../pentesters/timeline.md).
- Findings grouped by check, with review states that stay from one run to the next. See [Findings and triage](../pentesters/findings.md).
- EPSS, CISA KEV and NVD data, software CVE inference and evidence levels. See [Exploit intelligence](../pentesters/exploit-intelligence.md).
- Investigate: an AI agent that verifies a finding, proposes a replay that a person approves, and saves a verdict that is searchable with `verification:` and `is:verified`. See [Investigate a finding](../pentesters/investigate.md).
- Ask: questions in plain words about a finding, a web asset or the whole attack surface, answered as counted rows. See [Ask across your attack surface](../pentesters/ask.md).
- Candidate targets from redirects, certificates, relations and infostealer logins. Also target relations by certificate, registrant, network and nameserver. See [Candidate targets](../pentesters/candidate-targets.md).
- Correlation across targets, exposures and saved rules. See [Correlation](../pentesters/correlation.md) and [Exposures](../pentesters/exposures.md).
- Comparison of two runs of a target, and What's new across a project. See [Compare runs and What's new](../pentesters/compare-runs.md).
- Notes on targets, scans and assets. See [Notes](../pentesters/notes.md).
- Bulk selection, triage and export on every result table, with exports run as jobs. See [Reports and exports](../pentesters/reports.md).
- A screenshot gallery that groups pages that look alike. See [Your attack surface](../pentesters/attack-surface.md).
- Reports and exports. See [Reports and exports](../pentesters/reports.md).

## Detections

- Secret mining in stored responses. See [Secret mining](../pentesters/secret-mining.md).
- Lookalike domains. See [Lookalike domains](../pentesters/lookalike-domains.md).
- Tripwires: saved conditions that send a notification or start a scan when a result of a run matches. A **Daily** tripwire checks once a day and fires when an infostealer lookup adds leaked logins. See [Tripwires](../pentesters/tripwires.md).
- AI detection on web assets and services. See [AI detection](../pentesters/ai-detection.md).
- Broken link hijacking. See [Broken link hijacking](../pentesters/broken-links.md).
- Exposed cloud storage buckets that a target references or that are named after it. See [Cloud storage buckets](../pentesters/cloud-storage.md).
- Infostealer infections on domain targets from Hudson Rock. See [Infostealer infections](../pentesters/infostealers.md).
- Subdomain takeover, zone transfer, name ownership, origin probe, web hygiene and domain posture checks. See [Stages](stages/index.md).

## Integrations

- The Burp Suite connector. It sends findings to Burp and imports the traffic browsed through Burp as endpoints. See [Burp Suite](../pentesters/burp-suite.md).
- The MCP server with {{ counts.mcp_tools }} tools. Agents query the attack surface and, when the instance allows it, start scans. See [Connect your agent](../agents/mcp/connect.md).
- Remote control over Telegram with {{ counts.chat_commands }} commands that start scans and read results from a chat. See [Control reNgine from Telegram](../pentesters/telegram.md).
- Notifications on Slack, Discord, Telegram, Microsoft Teams, email, a webhook or an Apprise URL, and issue filing into Jira, GitHub and GitLab. See [Notifications](../pentesters/notifications.md) and [Issue trackers](../pentesters/issue-trackers.md).
- AI providers: Anthropic, OpenAI, Google and OpenAI-compatible servers, with one usage ledger. See [AI providers](../pentesters/ai-providers.md).
- Bounty Hub with HackerOne and Intigriti sync, the public program feed for Bugcrowd, Intigriti and YesWeHack, HackerOne reports and earnings, and program watches. See [Bounty Hub](../pentesters/bounty-hub.md) and [Program watches](../pentesters/program-watches.md).
- The HTTP API with {{ counts.api_paths }} paths. See [HTTP API paths](http-api.md).

## API changes

Each release lists what changed in the HTTP API under this heading. 3.0.0 is the first release of this API, so this entry describes the API as it is and not a change.

| Item | 3.0.0 |
|---|---|
| Version | One version, `/api/v1`, described by an OpenAPI 3.1 document with `info.version` `3.0.0`. See [Get started with the API](../developers/api/index.md#versioning). |
| Validation list | Every 422 response has `detail` as a list of `loc`, `msg` and `type`. This is the same whether the request model refused the request or the operation refused a value after parsing. The items have no `input` field. Some messages name the refused value, such as `Unknown time zone {tz}.` See [Validation errors](../developers/api/errors.md#validation-errors). |

## Where to go next

- [Install reNgine](../pentesters/install.md): the installer for a new 3.0 instance.
- [Update and roll back](../pentesters/update.md): moving an existing 3.0 instance to a newer release.
- [What reNgine can do](../pentesters/capabilities.md): every feature with a link to its guide.
