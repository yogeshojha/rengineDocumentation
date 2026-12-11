# Release notes 3.0.0

> reNgine 3.0.0, codename Sirius, is a new code base with a new data model. This page lists what it contains and what changes for a 2.x instance.

Applies to reNgine 3.0.0. Sources: `VERSION`, `README.md`, `docker-compose.prod.yml`, `.github/workflows/build.yml`, `install.sh`, `deploy/rengine`, `api/app/main.py`, `api/app/core/validation_errors.py`, `shared/definitions/features.py`, `api/app/api/v1/access_keys.py`, `.github/SECURITY.md`, `shared/definitions/tripwires.py`, `CHANGELOG.md`. Revised 2026-12-11.

Each item links to its page. Earlier releases are listed in [`CHANGELOG.md`](https://github.com/yogeshojha/rengine/blob/master/CHANGELOG.md) on GitHub. [About the project](https://rengine.wiki/reference/about.md) has the licence and the support channels.

[![reNgine 3.0 trailer](https://rengine.wiki/assets/images/trailer.jpg)](https://www.youtube.com/watch?v=8l2zLbxgTm0)

## Upgrading from 2.x

reNgine 3.0 is a complete rewrite, built from scratch. It is not backwards compatible with 2.x: a 2.x database, scan engine, API client or configuration does not work with 3.0. A move to 3.0 is a new instance from [the installer](https://rengine.wiki/pentesters/install.md), with the targets added again.

reNgine 2.x and earlier get no further fixes or security updates. Security fixes go to 3.0.x. See [Report a vulnerability](https://rengine.wiki/developers/security-reporting.md).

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

[How reNgine works](https://rengine.wiki/developers/architecture.md) describes how the parts fit together. [Pinned tool versions](https://rengine.wiki/reference/tool-versions.md) lists the version of each tool.

## Install and run

- An installer, `install.sh`, with four exposure modes: `--domain`, `--ip`, `--local`, and an own certificate with `--tls-cert` and `--tls-key`. It sets the size of the instance from the memory of the host. See [Install reNgine](https://rengine.wiki/pentesters/install.md).
- The `rengine` command, which manages an instance, with 15 commands: start, stop, restart, status, logs, scale, update, backup, restore, reset-password, tls show, tls set, tls check, uninstall and version. See [rengine CLI](https://rengine.wiki/reference/cli.md).
- Backup archives protected with a passphrase, a database snapshot before each update, and rollback to a tagged release. See [Back up and restore](https://rengine.wiki/pentesters/backup.md) and [Update and roll back](https://rengine.wiki/pentesters/update.md).
- A Toolbox for one-off lookups: WHOIS, DNS, IP address, HTTP probe, subdomains, CVE and domains by organization. See [The Toolbox](https://rengine.wiki/pentesters/toolbox.md).
- Two instance modes, bug bounty and corporate. See [Bug bounty and corporate modes](https://rengine.wiki/pentesters/instance-modes.md).
- Two privilege levels, user and administrator, and two-factor authentication. See [Users and two-factor authentication](https://rengine.wiki/pentesters/users.md).
- Per-user project access and features. An administrator sets the projects each standard user opens and the features it can use, such as Scanning, AI or Bounty Hub. See [Project access](https://rengine.wiki/pentesters/users.md#project-access) and [Features](https://rengine.wiki/pentesters/users.md#features).
- Access keys for the API, created on the profile with the current password. See [Access keys](https://rengine.wiki/pentesters/access-keys.md).
- An **About reNgine** dialog with the release and every pinned tool version, in a form to paste into a bug report. See [Report an issue](https://rengine.wiki/pentesters/troubleshooting.md#report-an-issue).
- A daily update check. Administrators see **Update available** in the sidebar, with the notes of every newer release and the update command. See [Update notice](https://rengine.wiki/pentesters/update.md#update-notice).

## Scanning

- 32 stages in 8 execution steps. See [Stages](https://rengine.wiki/reference/stages.md).
- Scan engines written in YAML, the built-in Default engine and four presets. See [Scan engines and intensity](https://rengine.wiki/pentesters/scan-engines.md).
- Passive, Normal and Aggressive intensity. See [Scan engines and intensity](https://rengine.wiki/pentesters/scan-engines.md).
- A scan surface planner for the vulnerability scan. It sorts the inputs, groups web assets into origins, runs checks in tiers within a time budget, and confirms findings on equivalent web assets by replay. See [How the vulnerability scan picks its targets](https://rengine.wiki/pentesters/scan-surface.md).
- Fuzzing with nuclei and dalfox behind a reflection probe, and out-of-band checks through a self-hosted or public interactsh server. See [Fuzzing and callbacks](https://rengine.wiki/pentesters/fuzzing.md).
- Scan contexts for scope, authentication, rate limits and a proxy. See [Scan contexts](https://rengine.wiki/pentesters/scan-contexts.md).
- One-off, interval, daily and cron schedules. See [Schedule scans](https://rengine.wiki/pentesters/schedules.md).
- A limit on how many scans run at the same time, with a queue in launch order. Also tags on runs, and separate workers for scan stages, scan control and background jobs. See [Run a scan](https://rengine.wiki/pentesters/run-a-scan.md).
- API keys for 23 providers, including the 16 keyed subfinder sources, Netlas, and Shodan banners without a port scan. See [API keys](https://rengine.wiki/pentesters/api-keys.md).
- Arsenal for checks, wordlists and threat intelligence feeds. Also data retention windows for scan history, screenshots and stored responses. See [Arsenal](https://rengine.wiki/pentesters/arsenal.md) and [Settings](https://rengine.wiki/pentesters/settings.md).
- Pause, resume and cancel for running scans, focused rescans of chosen assets, and daily runs that test targets against new checks. See [Focused rescans](https://rengine.wiki/pentesters/focused-rescans.md).
- The source IP of each run. reNgine checks it at the start and the end of the scan, through the scan's proxy. See [Match the scan to the target's logs](https://rengine.wiki/pentesters/run-a-scan.md#source-ip).

## Results

- Seven dimensions: web assets, endpoints, services, IP addresses, vulnerabilities, software and secrets. See [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md).
- One query language over every dimension, with 181 fields and 104 flags. See [Search the attack surface](https://rengine.wiki/pentesters/query.md).
- Timeline views on web assets, screenshots, services and findings across the last 10, 25 or 50 runs. See [Timeline](https://rengine.wiki/pentesters/timeline.md).
- Findings grouped by check, with review states that stay from one run to the next. See [Findings and triage](https://rengine.wiki/pentesters/findings.md).
- EPSS, CISA KEV and NVD data, software CVE inference and evidence levels. See [Exploit intelligence](https://rengine.wiki/pentesters/exploit-intelligence.md).
- Investigate: an AI agent that verifies a finding, proposes a replay that a person approves, and saves a verdict that is searchable with `verification:` and `is:verified`. See [Investigate a finding](https://rengine.wiki/pentesters/investigate.md).
- Ask: questions in plain words about a finding, a web asset or the whole attack surface, answered as counted rows. See [Ask across your attack surface](https://rengine.wiki/pentesters/ask.md).
- Candidate targets from redirects, certificates, relations and infostealer logins. Also target relations by certificate, registrant, network and nameserver. See [Candidate targets](https://rengine.wiki/pentesters/candidate-targets.md).
- Correlation across targets, exposures and saved rules. See [Correlation](https://rengine.wiki/pentesters/correlation.md) and [Exposures](https://rengine.wiki/pentesters/exposures.md).
- Comparison of two runs of a target, and What's new across a project. See [Compare runs and What's new](https://rengine.wiki/pentesters/compare-runs.md).
- Notes on targets, scans and assets. See [Notes](https://rengine.wiki/pentesters/notes.md).
- Bulk selection, triage and export on every result table, with exports run as jobs. See [Reports and exports](https://rengine.wiki/pentesters/reports.md).
- A screenshot gallery that groups pages that look alike. See [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md).
- Reports and exports. See [Reports and exports](https://rengine.wiki/pentesters/reports.md).

## Detections

- Secret mining in stored responses. See [Secret mining](https://rengine.wiki/pentesters/secret-mining.md).
- Lookalike domains. See [Lookalike domains](https://rengine.wiki/pentesters/lookalike-domains.md).
- Tripwires: saved conditions that send a notification or start a scan when a result of a run matches. A **Daily** tripwire checks once a day and fires when an infostealer lookup adds leaked logins. See [Tripwires](https://rengine.wiki/pentesters/tripwires.md).
- AI detection on web assets and services. See [AI detection](https://rengine.wiki/pentesters/ai-detection.md).
- Broken link hijacking. See [Broken link hijacking](https://rengine.wiki/pentesters/broken-links.md).
- Exposed cloud storage buckets that a target references or that are named after it. See [Cloud storage buckets](https://rengine.wiki/pentesters/cloud-storage.md).
- Infostealer infections on domain targets from Hudson Rock. See [Infostealer infections](https://rengine.wiki/pentesters/infostealers.md).
- Subdomain takeover, zone transfer, name ownership, origin probe, web hygiene and domain posture checks. See [Stages](https://rengine.wiki/reference/stages.md).

## Integrations

- The Burp Suite connector. It sends findings to Burp and imports the traffic browsed through Burp as endpoints. See [Burp Suite](https://rengine.wiki/pentesters/burp-suite.md).
- The MCP server with 26 tools. Agents query the attack surface and, when the instance allows it, start scans. See [Connect your agent](https://rengine.wiki/agents/mcp/connect.md).
- Remote control over Telegram with 24 commands that start scans and read results from a chat. See [Control reNgine from Telegram](https://rengine.wiki/pentesters/telegram.md).
- Notifications on Slack, Discord, Telegram, Microsoft Teams, email, a webhook or an Apprise URL, and issue filing into Jira, GitHub and GitLab. See [Notifications](https://rengine.wiki/pentesters/notifications.md) and [Issue trackers](https://rengine.wiki/pentesters/issue-trackers.md).
- AI providers: Anthropic, OpenAI, Google and OpenAI-compatible servers, with one usage ledger. See [AI providers](https://rengine.wiki/pentesters/ai-providers.md).
- Bounty Hub with HackerOne and Intigriti sync, the public program feed for Bugcrowd, Intigriti and YesWeHack, HackerOne reports and earnings, and program watches. See [Bounty Hub](https://rengine.wiki/pentesters/bounty-hub.md) and [Program watches](https://rengine.wiki/pentesters/program-watches.md).
- The HTTP API with 413 paths. See [HTTP API paths](https://rengine.wiki/reference/http-api.md).

## API changes

Each release lists what changed in the HTTP API under this heading. 3.0.0 is the first release of this API, so this entry describes the API as it is and not a change.

| Item | 3.0.0 |
|---|---|
| Version | One version, `/api/v1`, described by an OpenAPI 3.1 document with `info.version` `3.0.0`. See [Get started with the API](https://rengine.wiki/developers/api.md#versioning). |
| Validation list | Every 422 response has `detail` as a list of `loc`, `msg` and `type`. This is the same whether the request model refused the request or the operation refused a value after parsing. The items have no `input` field. Some messages name the refused value, such as `Unknown time zone {tz}.` See [Validation errors](https://rengine.wiki/developers/api/errors.md#validation-errors). |

## Where to go next

- [Install reNgine](https://rengine.wiki/pentesters/install.md): the installer for a new 3.0 instance.
- [Update and roll back](https://rengine.wiki/pentesters/update.md): moving an existing 3.0 instance to a newer release.
- [What reNgine can do](https://rengine.wiki/pentesters/capabilities.md): every feature with a link to its guide.
