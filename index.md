# reNgine 3.0

> reNgine is an open-source attack surface management (ASM) platform for reconnaissance and vulnerability scanning. You host it on your own server.

Applies to reNgine 3.0.0. Sources: `README.md`, `VERSION`, `frontend/src/lib/components/scans/results/query-bar/query-suggestions.svelte`, `frontend/src/lib/components/bounty-hub/watch-dialog.svelte`, `frontend/src/lib/components/bounty-hub/watch-host-row.svelte`, `frontend/src/lib/components/tripwires/tripwire-button.svelte`, `shared/definitions/notifications.py`, `shared/definitions/correlation.py`, `shared/definitions/threat_intel.py`, `shared/definitions/secrets.py`, `frontend/src/lib/config/ai-services.ts`, `channels/dispatch.py`, `mcp/tools/resolve_target.py`, `mcp/tools/query_assets.py`, `frontend/src/lib/components/modals/add-target-modal.svelte`, `frontend/src/lib/components/targets/list/prefs.svelte.ts`, `frontend/src/lib/components/ask/estate-composer.svelte`, `frontend/src/lib/components/ask/ask-page.svelte`, `shared/definitions/estate.py`, `shared/definitions/timeline.py`, `shared/definitions/investigate.py`, `frontend/src/lib/components/targets/target-detail/`, `frontend/src/lib/components/scans/results/vulnerabilities/investigate/investigate-tab.svelte`, `mcp/tools/what_changed.py`, `shared/definitions/new_checks.py`, `shared/definitions/ask.py`, `shared/definitions/tripwires.py`, `docs:data/stages.json`. Revised 2026-12-11.

reNgine is a self-hosted, open-source Attack Surface Management (ASM) platform. Give it a domain, IP, CIDR range, URL or ASN, and reNgine identifies the attack surface and vulnerabilities. With deep recon tool integration, AI and the Burp Suite connector, reNgine is a very powerful recon and attack suite for pentesters and organizations doing their asset monitoring.

reNgine 3.0.0 Sirius. License: [GNU GPL v3](https://github.com/yogeshojha/rengine/blob/master/LICENSE).

- [Pentesters](https://rengine.wiki/pentesters.md): Install reNgine, run scans and read the results
- [Developers](https://rengine.wiki/developers.md): Architecture, the HTTP API and extension guides
- [Agents](https://rengine.wiki/agents.md): The MCP server and files for AI agents
- [MCP server](https://rengine.wiki/agents/mcp/connect.md): Connect Claude, Cursor or any other MCP client.
- [Telegram](https://rengine.wiki/pentesters/telegram.md): List targets and control scans from a chat.
- [Issue trackers](https://rengine.wiki/pentesters/issue-trackers.md): Jira, GitHub and GitLab.
- [Query language](https://rengine.wiki/pentesters/query.md): One syntax for every results table.
- [All features](https://rengine.wiki/pentesters/capabilities.md): The full feature list.

## Ask

Ask anything about your scans, vulnerabilities and more. reNgine replies with actionable insights. You need an AI provider to use Ask.

[Ask](https://rengine.wiki/pentesters/ask.md)

## Reports

Generate a report for a scan or a target and export it as PDF, HTML, Markdown or JSON.

[Reports and exports](https://rengine.wiki/pentesters/reports.md)

## Correlation

- [Origin IP detection](https://rengine.wiki/reference/stages/origin_probe.md): The origin probe stage looks for IP addresses that serve a CDN-protected host directly, and reports them as **Origin reachable outside the CDN**.
- [Evidence levels](https://rengine.wiki/pentesters/exploit-intelligence.md#the-evidence-ladder): Every finding is marked Observed, Cross-checked or Proven, depending on how much evidence backs it. A software CVE is Inferred or Cross-checked.
- [Software CVEs](https://rengine.wiki/pentesters/exploit-intelligence.md#software-cve-inference): Detected software versions are checked against a local copy of the NVD, along with EPSS scores and the CISA KEV list.
- [Duplicate hosts](https://rengine.wiki/pentesters/scan-surface.md): When several hostnames serve the same application, reNgine scans one of them and replays each finding on the rest.
- [Infostealer logins](https://rengine.wiki/pentesters/infostealers.md): Pulls infostealer data for the target domain from Hudson Rock and shows which hostnames have leaked logins.

## Burp Suite integration

The reNgine extension works with Burp Suite Community and Professional. Press **b** on any finding and its request opens in Repeater.

Send findings, web assets or endpoints to Repeater, Intruder, Organizer or the Site map.

Requests from Burp that no scan found show up in the **Missed by scans** tab on the Connectors page. To save a request as a finding, right-click it in Burp and select **Report to reNgine**.

[Burp Suite connector guide](https://rengine.wiki/pentesters/burp-suite.md)

## Telegram bot

Pair a private Telegram chat with your reNgine account to start scans and check results from your phone.

- **Scans** Start, pause and stop scans.
- **Results** Read findings by severity and see what's new over the last 7, 14 or 30 days.
- **Lookups** Look up a CVE, a domain or an IP address.
- **Access** Private chats only. An administrator approves each chat and decides what it can do. **Launch** is off by default.
- **Notifications** Scan notifications can come through the same bot.

[Control reNgine from Telegram](https://rengine.wiki/pentesters/telegram.md)

## Compare scans

- [Compare runs](https://rengine.wiki/pentesters/compare-runs.md): See what appeared, changed and disappeared between two runs of a target, sorted by risk.
- [Screenshots](https://rengine.wiki/pentesters/compare-runs.md): Compare screenshots of a web asset across runs, in **Wipe**, **Side by side** or **Diff** mode.

## Verification

- [What ran](https://rengine.wiki/pentesters/scan-surface.md): The **What ran** button on the Vulnerabilities tab lists every check group, with its status and how many checks, targets and requests it used.
- [Finding sheet](https://rengine.wiki/pentesters/exploit-intelligence.md#the-evidence-ladder): Shows the evidence level, the exploitation rank, the EPSS score and the web assets affected.
- [Investigate](https://rengine.wiki/pentesters/investigate.md): An optional AI agent reads a finding's saved request and response and gives a verdict. It won't send a request until someone selects **Approve**.

## New in 3.0

- [AI detection](https://rengine.wiki/pentesters/ai-detection.md): Finds 64 AI products and MCP servers running on web assets.
- [Hostname ownership](https://rengine.wiki/reference/stages/name_ownership.md): Flags hostnames that serve content from another domain, or point to a server that has no site for them.
- [Broken link hijacking](https://rengine.wiki/pentesters/broken-links.md): Finds scripts, frames, stylesheets, images and links loaded from domains nobody has registered.
- [Infostealer infections](https://rengine.wiki/pentesters/infostealers.md): Counts infected computers with saved logins for the target domain.
- [Secret mining](https://rengine.wiki/pentesters/secret-mining.md): 44 detectors look through saved responses for API keys, tokens and passwords.
- [Lookalike domains](https://rengine.wiki/pentesters/lookalike-domains.md): Lists registered domains that look like the target domain, with a page similarity score.
- [Exposures](https://rengine.wiki/pentesters/exposures.md): Scores web assets like admin panels and staging hosts from 0 to 100.
- [Cloud storage](https://rengine.wiki/pentesters/cloud-storage.md): Finds buckets on six cloud providers that the target references or that carry its name, and checks if they can be listed or read.

## Monitoring

- [Program watches](https://rengine.wiki/pentesters/program-watches.md): Watches certificate transparency logs for a bug bounty program's scope and notifies you about each new in-scope host.
- [Tripwires](https://rengine.wiki/pentesters/tripwires.md): A saved condition that reNgine checks after or during a scan, or daily for leaked logins. It sends a notification or starts a scan when a result matches.
- [New checks](https://rengine.wiki/pentesters/focused-rescans.md#monitor-against-new-checks): With **Monitor against new checks** on, reNgine looks for new nuclei templates once a day and tests the target's web assets with those only.

## Did you know

- [Find an organization's domains](https://rengine.wiki/pentesters/toolbox.md): The Toolbox can find an organization's domains from its name, one of its domains or a registrant email.

## Install

```bash
curl -fsSL https://github.com/yogeshojha/rengine/releases/latest/download/install.sh -o install.sh && sudo bash install.sh
```

[Install reNgine](https://rengine.wiki/pentesters/install.md)


