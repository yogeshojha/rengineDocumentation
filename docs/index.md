---
template: home.html
title: reNgine 3.0
description: reNgine is an open-source attack surface management (ASM) platform for reconnaissance and vulnerability scanning. You host it on your own server.
sources:
- README.md
- VERSION
- frontend/src/lib/components/scans/results/query-bar/query-suggestions.svelte
- frontend/src/lib/components/bounty-hub/watch-dialog.svelte
- frontend/src/lib/components/bounty-hub/watch-host-row.svelte
- frontend/src/lib/components/tripwires/tripwire-button.svelte
- shared/definitions/notifications.py
- shared/definitions/correlation.py
- shared/definitions/threat_intel.py
- shared/definitions/secrets.py
- frontend/src/lib/config/ai-services.ts
- channels/dispatch.py
- mcp/tools/resolve_target.py
- mcp/tools/query_assets.py
- frontend/src/lib/components/modals/add-target-modal.svelte
- frontend/src/lib/components/targets/list/prefs.svelte.ts
- frontend/src/lib/components/ask/estate-composer.svelte
- frontend/src/lib/components/ask/ask-page.svelte
- shared/definitions/estate.py
- shared/definitions/timeline.py
- shared/definitions/investigate.py
- frontend/src/lib/components/targets/target-detail/
- frontend/src/lib/components/scans/results/vulnerabilities/investigate/investigate-tab.svelte
- mcp/tools/what_changed.py
- shared/definitions/new_checks.py
- shared/definitions/ask.py
- shared/definitions/tripwires.py
- docs:data/stages.json
revised: '2026-12-11'
hide:
- navigation
- toc
audiences:
- title: Pentesters
  text: Install reNgine, run scans and read the results
  surface: Interface
  link: pentesters/index.md
- title: Developers
  text: Architecture, the HTTP API and extension guides
  surface: HTTP API
  link: developers/index.md
- title: Agents
  text: The MCP server and files for AI agents
  surface: MCP
  link: agents/index.md
burp_link: pentesters/burp-suite.md
install_link: pentesters/install.md
install: curl -fsSL https://github.com/yogeshojha/rengine/releases/latest/download/install.sh -o install.sh && sudo bash install.sh
trailer_url: https://www.youtube.com/watch?v=8l2zLbxgTm0
hero_title: Open-source attack surface management
joins_title: Correlation
joins:
- key: origin
  title: Origin IP detection
  text: The origin probe stage looks for IP addresses that serve a CDN-protected host directly, and reports them as **Origin reachable outside the CDN**.
  link: reference/stages/origin_probe.md
  label: Origin probe
- key: evidence
  title: Evidence levels
  text: Every finding is marked Observed, Cross-checked or Proven, depending on how much evidence backs it. A software CVE is Inferred or Cross-checked.
  link: pentesters/exploit-intelligence.md#the-evidence-ladder
  label: Evidence levels
- key: software
  title: Software CVEs
  text: Detected software versions are checked against a local copy of the NVD, along with EPSS scores and the CISA KEV list.
  link: pentesters/exploit-intelligence.md#software-cve-inference
  label: Exploit intelligence
- key: replay
  title: Duplicate hosts
  text: When several hostnames serve the same application, reNgine scans one of them and replays each finding on the rest.
  link: pentesters/scan-surface.md
  label: How the vulnerability scan picks its targets
- key: leaks
  title: Infostealer logins
  text: Pulls infostealer data for the target domain from Hudson Rock and shows which hostnames have leaked logins.
  link: pentesters/infostealers.md
  label: Infostealer infections
burp_title: Burp Suite integration
burp_intro: The reNgine extension works with Burp Suite Community and Professional. Press **b** on any finding and its request opens in Repeater.
burp_back_text: Requests from Burp that no scan found show up in the **Missed by scans** tab on the Connectors page. To save a request as a finding, right-click it in Burp and select **Report to reNgine**.
burp_text: Send findings, web assets or endpoints to Repeater, Intruder, Organizer or the Site map.
tg_title: Telegram bot
tg_intro: Pair a private Telegram chat with your reNgine account to start scans and check results from your phone.
tg_link: pentesters/telegram.md
tg_points:
- title: Scans
  text: Start, pause and stop scans.
- title: Results
  text: Read findings by severity and see what's new over the last 7, 14 or 30 days.
- title: Lookups
  text: Look up a CVE, a domain or an IP address.
- title: Access
  text: Private chats only. An administrator approves each chat and decides what it can do. **Launch** is off by default.
- title: Notifications
  text: Scan notifications can come through the same bot.
trust_title: Verification
trust:
- key: plan
  title: What ran
  text: The **What ran** button on the Vulnerabilities tab lists every check group, with its status and how many checks, targets and requests it used.
  link: pentesters/scan-surface.md
  label: How the vulnerability scan picks its targets
- key: levels
  title: Finding sheet
  text: Shows the evidence level, the exploitation rank, the EPSS score and the web assets affected.
  link: pentesters/exploit-intelligence.md#the-evidence-ladder
  label: Evidence levels
- key: investigate
  title: Investigate
  text: An optional AI agent reads a finding's saved request and response and gives a verdict. It won't send a request until someone selects **Approve**.
  link: pentesters/investigate.md
  label: Investigate a finding
detections_title: New in 3.0
detections:
- key: ai
  title: AI detection
  text: Finds 64 AI products and MCP servers running on web assets.
  link: pentesters/ai-detection.md
  label: AI detection
- key: ownership
  title: Hostname ownership
  text: Flags hostnames that serve content from another domain, or point to a server that has no site for them.
  link: reference/stages/name_ownership.md
  label: Hostname ownership
- key: links
  title: Broken link hijacking
  text: Finds scripts, frames, stylesheets, images and links loaded from domains nobody has registered.
  link: pentesters/broken-links.md
  label: Broken link hijacking
- key: stealer
  title: Infostealer infections
  text: Counts infected computers with saved logins for the target domain.
  link: pentesters/infostealers.md
  label: Infostealer infections
- key: secrets
  title: Secret mining
  text: 44 detectors look through saved responses for API keys, tokens and passwords.
  link: pentesters/secret-mining.md
  label: Secret mining
- key: lookalike
  title: Lookalike domains
  text: Lists registered domains that look like the target domain, with a page similarity score.
  link: pentesters/lookalike-domains.md
  label: Lookalike domains
- key: exposures
  title: Exposures
  text: Scores web assets like admin panels and staging hosts from 0 to 100.
  link: pentesters/exposures.md
  label: Exposures
- key: buckets
  title: Cloud storage
  text: Finds buckets on six cloud providers that the target references or that carry its name, and checks if they can be listed or read.
  link: pentesters/cloud-storage.md
  label: Cloud storage
between_title: Monitoring
between:
- key: watch
  title: Program watches
  text: Watches certificate transparency logs for a bug bounty program's scope and notifies you about each new in-scope host.
  link: pentesters/program-watches.md
  label: Program watches
- key: tripwire
  title: Tripwires
  text: A saved condition that reNgine checks after or during a scan, or daily for leaked logins. It sends a notification or starts a scan when a result matches.
  link: pentesters/tripwires.md
  label: Tripwires
- key: newchecks
  title: New checks
  text: With **Monitor against new checks** on, reNgine looks for new nuclei templates once a day and tests the target's web assets with those only.
  link: pentesters/focused-rescans.md#monitor-against-new-checks
  label: Focused rescans
strip:
- title: MCP server
  text: Connect Claude, Cursor or any other MCP client.
  link: agents/mcp/connect.md
- title: Telegram
  text: List targets and control scans from a chat.
  link: pentesters/telegram.md
- title: Issue trackers
  text: Jira, GitHub and GitLab.
  link: pentesters/issue-trackers.md
- title: Query language
  text: One syntax for every results table.
  link: pentesters/query.md
- title: All features
  text: The full feature list.
  link: pentesters/capabilities.md
hero_text: reNgine is a self-hosted, open-source Attack Surface Management (ASM) platform. Give it a domain, IP, CIDR range, URL or ASN, and reNgine identifies the attack surface and vulnerabilities. With deep recon tool integration, AI and the Burp Suite connector, reNgine is a very powerful recon and attack suite for pentesters and organizations doing their asset monitoring.
ask_title: Ask
ask_text: Ask anything about your scans, vulnerabilities and more. reNgine replies with actionable insights. You need an AI provider to use Ask.
ask_link: pentesters/ask.md
reports_title: Reports
reports_text: Generate a report for a scan or a target and export it as PDF, HTML, Markdown or JSON.
reports_link: pentesters/reports.md
changes_title: Compare scans
changes:
- key: compare
  title: Compare runs
  label: Compare runs
  link: pentesters/compare-runs.md
  text: See what appeared, changed and disappeared between two runs of a target, sorted by risk.
- key: visual
  title: Screenshots
  label: What's new
  link: pentesters/compare-runs.md
  text: Compare screenshots of a web asset across runs, in **Wipe**, **Side by side** or **Diff** mode.
dyk_title: Did you know
dyk:
- key: org
  title: Find an organization's domains
  label: The Toolbox
  link: pentesters/toolbox.md
  text: The Toolbox can find an organization's domains from its name, one of its domains or a registrant email.
---
