---
title: HTTP API paths
description: The reNgine HTTP API has 481 operations on 413 paths in 63 tags. This page lists each operation and the access it needs.
sources:
  - api/app/main.py
  - api/app/api/v1/
  - api/app/api/deps.py
revised: 2026-12-06
generated: scripts/gen_api.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_api.py` and it reads `data/openapi.json` and `data/route-access.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

Scripts and other programs call reNgine over the HTTP API. An operation is one method on one path, such as `GET /api/v1/scans/{id}`. Every path is relative to the address of the reNgine interface.

The **Access** column shows what reNgine checks before it runs an operation. It can be a signed-in user, an administrator, a connector token, or nothing. [Authentication](../developers/api/authentication.md) describes how a script signs in. [Errors, limits and counts](../developers/api/errors.md) describes error responses and limits.

The MCP endpoint `POST /api/v1/mcp` is not in the OpenAPI document, so this page does not list it. A request to it carries an MCP key in the `Authorization` header. See [Connect your agent](../agents/mcp/connect.md).

The **Feature** column names the [feature](../pentesters/users.md#features) a standard user needs. Without it, the operation answers 403 with `{Feature} is not granted to this account.` An administrator holds every feature the instance mode offers. Some checks run inside the operation and are not in the column:

- `POST /api/v1/toolbox/run` also needs the features of the chosen tool.
- `POST /api/v1/scans/batch` needs **Target editing** when `target_values` names a target that does not exist yet.
- `PATCH /api/v1/targets/{target_id}` needs **Scanning** when it sets `new_checks`.
- `PUT /api/v1/targets/{target_id}/seeds` needs **Deletion** when `replace` is `true`.
- `POST /api/v1/tripwires` and `PATCH /api/v1/tripwires/{tripwire_id}` need **Scanning** when the tripwire has a **Focused scan** action and the save adds or changes one, changes the condition or the scope, or turns the tripwire on.

This table counts the operations for each kind of access.

| Access | Operations |
|---|---|
| Signed-in user | 373 |
| Administrator | 95 |
| Connector token | 7 |
| None | 6 |

## Tags

A tag is a group of operations for the same part of reNgine. Each tag section lists its operations with a summary and the access each one needs. A path that has its own page links to that page. The API has these tags.

[About](#tag-about), [access-keys](#tag-access-keys), [activity](#tag-activity), [ai](#tag-ai), [api-keys](#tag-api-keys), [ask](#tag-ask), [authentication](#tag-authentication), [bounty programs](#tag-bounty-programs), [bounty reports](#tag-bounty-reports), [cloud-storage](#tag-cloud-storage), [connectors](#tag-connectors), [cves](#tag-cves), [dashboard](#tag-dashboard), [Datasets](#tag-datasets), [domain-posture](#tag-domain-posture), [endpoints](#tag-endpoints), [events](#tag-events), [exports](#tag-exports), [Health](#tag-health), [http-assets](#tag-http-assets), [instance-settings](#tag-instance-settings), [interest](#tag-interest), [investigate](#tag-investigate), [ips](#tag-ips), [issue-trackers](#tag-issue-trackers), [lookalikes](#tag-lookalikes), [mcp](#tag-mcp), [media](#tag-media), [notes](#tag-notes), [notification-channels](#tag-notification-channels), [notifications](#tag-notifications), [onboarding](#tag-onboarding), [organizations](#tag-organizations), [out-of-band testing](#tag-out-of-band-testing), [ports](#tag-ports), [projects](#tag-projects), [proxies](#tag-proxies), [reference](#tag-reference), [remote-control](#tag-remote-control), [reports](#tag-reports), [scan-contexts](#tag-scan-contexts), [scan-engines](#tag-scan-engines), [scan-tags](#tag-scan-tags), [scans](#tag-scans), [schedules](#tag-schedules), [secrets](#tag-secrets), [software](#tag-software), [subdomains](#tag-subdomains), [surface](#tag-surface), [tags](#tag-tags), [targets](#tag-targets), [threat intelligence](#tag-threat-intelligence), [toolbox](#tag-toolbox), [tools/whois](#tag-tools-whois), [tripwires](#tag-tripwires), [two-factor](#tag-two-factor), [untagged](#tag-untagged), [users](#tag-users), [viewdns](#tag-viewdns), [vulnerabilities](#tag-vulnerabilities), [vulnerability templates](#tag-vulnerability-templates), [whats-new](#tag-whats-new), [wordlists](#tag-wordlists)

## About { #tag-about }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/about` | Read About | Signed-in user | None |

## access-keys { #tag-access-keys }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/access-keys` | List Own Keys | Signed-in user | None |
| `POST` | `/api/v1/access-keys` | Create Key | Signed-in user | API access |
| `DELETE` | `/api/v1/access-keys/{key_id}` | Revoke Own Key | Signed-in user | None |
| `GET` | `/api/v1/users/{user_id}/access-keys` | List User Keys | Administrator | None |
| `DELETE` | `/api/v1/users/{user_id}/access-keys/{key_id}` | Revoke User Key | Administrator | None |

## activity { #tag-activity }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/activity` | List Activity Logs | Signed-in user | None |

## ai { #tag-ai }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `DELETE` | `/api/v1/ai/cache` | Clear Ai Cache | Administrator | None |
| `GET` | `/api/v1/ai/calls` | Recent Calls | Signed-in user | None |
| `GET` | `/api/v1/ai/catalog` | Ai Catalog | Signed-in user | None |
| `GET` | `/api/v1/ai/connections` | List Connections | Signed-in user | None |
| `POST` | `/api/v1/ai/connections` | Create Connection | Administrator | None |
| `PATCH` | `/api/v1/ai/connections/{connection_id}` | Update Connection | Administrator | None |
| `DELETE` | `/api/v1/ai/connections/{connection_id}` | Delete Connection | Administrator | None |
| `POST` | `/api/v1/ai/connections/{connection_id}/test` | Test Connection | Administrator | None |
| `POST` | `/api/v1/ai/connections/{connection_id}/use` | Use Connection | Administrator | None |
| `POST` | `/api/v1/ai/models` | List Models | Administrator | None |
| `PATCH` | `/api/v1/ai/settings` | Update Ai | Administrator | None |
| `GET` | `/api/v1/ai/status` | Ai Status | Signed-in user | None |
| `POST` | `/api/v1/ai/test` | Test Ai | Administrator | None |

## api-keys { #tag-api-keys }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/api-keys` | List Api Keys | Administrator | None |
| `POST` | `/api/v1/api-keys` | Create Api Key | Administrator | None |
| `GET` | `/api/v1/api-keys/providers` | List Providers | Administrator | None |
| `PATCH` | `/api/v1/api-keys/{key_id}` | Update Api Key | Administrator | None |
| `DELETE` | `/api/v1/api-keys/{key_id}` | Delete Api Key | Administrator | None |
| `GET` | `/api/v1/api-keys/{key_id}/reveal` | Reveal Api Key | Administrator | None |
| `POST` | `/api/v1/api-keys/{key_id}/test` | Test Api Key | Administrator | None |

## ask { #tag-ask }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/ask/brief/software` | Brief Software | Signed-in user | None |
| `GET` | `/api/v1/ask/brief/web-asset` | Brief Asset | Signed-in user | None |
| `GET` | `/api/v1/ask/brief/{vulnerability_id}` | Brief | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/scans` | Estate Scans | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/starters` | Estate Starters | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/status` | Estate Status | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/threads` | Estate Threads | Signed-in user | None |
| `POST` | `/api/v1/ask/estate/threads` | Create Estate Thread | Signed-in user | AI |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}` | Get Estate Thread | Signed-in user | None |
| `DELETE` | `/api/v1/ask/estate/threads/{thread_id}` | Delete Estate Thread | Signed-in user | AI |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}/blocks` | Estate Blocks | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}/blocks/{block_id}` | Estate Block Page | Signed-in user | None |
| `PUT` | `/api/v1/ask/estate/threads/{thread_id}/blocks/{block_id}/query` | Edit Estate Block | Signed-in user | AI |
| `POST` | `/api/v1/ask/estate/threads/{thread_id}/messages` | Ask Estate | Signed-in user | AI |
| `GET` | `/api/v1/ask/threads` | List Threads | Signed-in user | None |
| `POST` | `/api/v1/ask/threads` | Create Thread | Signed-in user | AI |
| `DELETE` | `/api/v1/ask/threads` | Delete Threads | Signed-in user | AI |
| `GET` | `/api/v1/ask/threads/{thread_id}` | Get Thread | Signed-in user | None |
| `DELETE` | `/api/v1/ask/threads/{thread_id}` | Delete Thread | Signed-in user | AI |
| `POST` | `/api/v1/ask/threads/{thread_id}/messages` | Ask | Signed-in user | AI |

## authentication { #tag-authentication }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/change-password` | Change Password | Signed-in user | None |
| `POST` | `/api/v1/auth/change-username` | Change Username | Signed-in user | None |
| `POST` | `/api/v1/auth/login` | Login | None | None |
| `POST` | `/api/v1/auth/logout` | Logout | None | None |
| `GET` | `/api/v1/auth/me` | Get Current User Info | Signed-in user | None |
| `POST` | `/api/v1/auth/refresh` | Refresh Access Token | None | None |

## bounty programs { #tag-bounty-programs }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/bounty-programs` | List Programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/events` | List Events | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/events/seen` | Mark Events Seen | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/settings` | Read Settings | Signed-in user | Bounty Hub |
| `PUT` | `/api/v1/bounty-programs/settings` | Write Settings | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/status` | Get Status | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/sync` | Sync | Administrator | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/sync-feed` | Sync Feed | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/vocabulary` | Vocabulary | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches` | List Watches | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/stream` | Stream Status | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/validate-query` | Validate Query | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}` | Get Watch | Signed-in user | Bounty Hub |
| `PATCH` | `/api/v1/bounty-programs/watches/{watch_id}` | Update Watch | Signed-in user | Scanning, Target editing, Bounty Hub |
| `DELETE` | `/api/v1/bounty-programs/watches/{watch_id}` | Delete Watch | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/events` | List Watch Events | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/hosts` | List Watch Hosts | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/hosts/counts` | Watch Host Counts | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/{watch_id}/hosts/{host_id}/mute` | Mute Watch Host | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/{watch_id}/seen` | Mark Watch Seen | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/{platform}/{handle}` | Program Detail | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/import` | Import Program | Signed-in user | Target editing, Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/sync` | Sync Program | Administrator | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/watch` | Create Watch | Signed-in user | Scanning, Target editing, Bounty Hub |
| `GET` | `/api/v1/bounty-programs/{platform}/{handle}/watch/preview` | Watch Preview | Signed-in user | Bounty Hub |

## bounty reports { #tag-bounty-reports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/bounty-reports/{platform}` | List Reports | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/counts` | Counts | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/programs` | Programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/summary` | Summary | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-reports/{platform}/sync` | Sync | Signed-in user | Bounty Hub |

## cloud-storage { #tag-cloud-storage }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/cloud-storage` | Scan Cloud Storage | Signed-in user | None |
| `GET` | `/api/v1/cloud-storage/target/{target_id}` | Target Cloud Storage | Signed-in user | None |
| `PATCH` | `/api/v1/cloud-storage/triage` | Triage Cloud Storage | Signed-in user | Triage |

## connectors { #tag-connectors }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/connectors` | List Connectors | Signed-in user | None |
| `POST` | `/api/v1/connectors` | Create Connector | Administrator | None |
| `GET` | `/api/v1/connectors/actions` | Collect Actions | Connector token | None |
| `GET` | `/api/v1/connectors/catalog` | Catalog | Signed-in user | None |
| `GET` | `/api/v1/connectors/client/{kind}` | Download Client | Signed-in user | None |
| `POST` | `/api/v1/connectors/findings` | Report Finding | Connector token | None |
| `GET` | `/api/v1/connectors/host` | Host Facts | Connector token | None |
| `POST` | `/api/v1/connectors/ingest` | Ingest | Connector token | None |
| `GET` | `/api/v1/connectors/notices` | Collect Notices | Connector token | None |
| `GET` | `/api/v1/connectors/scope` | Target Scope | Connector token | None |
| `GET` | `/api/v1/connectors/targets` | Picker Targets | Connector token | None |
| `PATCH` | `/api/v1/connectors/{connector_id}` | Update Connector | Administrator | None |
| `DELETE` | `/api/v1/connectors/{connector_id}` | Delete Connector | Administrator | None |
| `GET` | `/api/v1/connectors/{connector_id}/candidates` | Candidates | Signed-in user | None |
| `POST` | `/api/v1/connectors/{connector_id}/candidates/state` | Set Candidate State | Signed-in user | Triage |
| `GET` | `/api/v1/connectors/{connector_id}/discovered` | Discovered | Signed-in user | None |
| `POST` | `/api/v1/connectors/{connector_id}/discovered/add` | Add Discovered Target | Signed-in user | Target editing |
| `POST` | `/api/v1/connectors/{connector_id}/discovered/dismiss` | Dismiss Discovered | Signed-in user | Triage |
| `POST` | `/api/v1/connectors/{connector_id}/handoff` | Handoff To Proxy | Signed-in user | Burp Suite |
| `POST` | `/api/v1/connectors/{connector_id}/rotate` | Rotate Token | Administrator | None |
| `POST` | `/api/v1/connectors/{connector_id}/scan` | Scan Queue | Signed-in user | Scanning |

## cves { #tag-cves }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/cves` | List Cves | Signed-in user | None |
| `GET` | `/api/v1/cves/{cve}` | Cve Exposure | Signed-in user | None |

## dashboard { #tag-dashboard }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/dashboard/activity` | Dashboard Activity | Signed-in user | None |
| `GET` | `/api/v1/dashboard/discovery` | Dashboard Discovery | Signed-in user | None |
| `GET` | `/api/v1/dashboard/overview` | Dashboard Overview | Signed-in user | None |
| `GET` | `/api/v1/dashboard/programs` | Dashboard Programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/dashboard/readiness` | Dashboard Readiness | Signed-in user | None |
| `GET` | `/api/v1/dashboard/surface-risk` | Dashboard Surface Risk | Signed-in user | None |
| `GET` | `/api/v1/dashboard/window` | Dashboard Window | Signed-in user | None |

## Datasets { #tag-datasets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/datasets` | List Datasets | Signed-in user | None |
| `POST` | `/api/v1/datasets/{kind}/sync` | Sync Dataset | Administrator | None |

## domain-posture { #tag-domain-posture }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/domain-posture` | Domain Posture | Signed-in user | None |
| `GET` | `/api/v1/domain-posture/project` | Project Domain Posture | Signed-in user | None |
| `GET` | `/api/v1/domain-posture/target/{target_id}` | Target Domain Posture | Signed-in user | None |

## endpoints { #tag-endpoints }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/endpoints/coverage` | Endpoint Coverage | Signed-in user | None |
| `GET` | `/api/v1/endpoints/facets` | Facet values and counts for endpoints | Signed-in user | None |
| `POST` | `/api/v1/endpoints/gone` | Endpoints absent from a scan that earlier runs found | Signed-in user | None |
| `GET` | `/api/v1/endpoints/host` | Endpoint Host Brief | Signed-in user | None |
| `POST` | [`/api/v1/endpoints/search`](../developers/api/search-endpoints.md) | Search endpoints | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/counts` | Endpoint counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/groups` | Endpoints grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/leads` | Endpoint Leads | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/tabs` | Endpoint Tabs | Signed-in user | None |
| `GET` | `/api/v1/endpoints/structure` | Endpoint Structure | Signed-in user | None |
| `GET` | `/api/v1/endpoints/summary` | Endpoint counts by class and source | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree` | Endpoints as a directory tree | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree/hosts` | Endpoint Tree Hosts | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree/leaves` | Endpoint Tree Leaves | Signed-in user | None |
| `POST` | `/api/v1/endpoints/verify` | Endpoint Verify Branch | Signed-in user | Scanning |
| `GET` | `/api/v1/endpoints/{endpoint_id}` | One endpoint with its response | Signed-in user | None |

## events { #tag-events }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/events/stream` | Event Stream | Signed-in user | None |

## exports { #tag-exports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/exports` | Exports of a project | Signed-in user | Reporting |
| `POST` | [`/api/v1/exports`](../developers/api/export.md) | Start an export | Signed-in user | Reporting |
| `GET` | `/api/v1/exports/{export_id}` | One export and its status | Signed-in user | Reporting |
| `DELETE` | `/api/v1/exports/{export_id}` | Delete Export | Signed-in user | Reporting |
| `GET` | `/api/v1/exports/{export_id}/download` | Download an export file | Signed-in user | Reporting |
| `POST` | `/api/v1/exports/{export_id}/rerun` | Rerun Export | Signed-in user | Reporting |

## Health { #tag-health }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/health/health` | Health Check | None | None |
| `GET` | `/api/v1/health/queues` | Queue Health | Administrator | None |

## http-assets { #tag-http-assets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/http-assets/{asset_id}` | One web asset response with its headers and body | Signed-in user | None |

## instance-settings { #tag-instance-settings }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/instance-settings` | Get Instance Settings | Signed-in user | None |
| `PATCH` | `/api/v1/instance-settings` | Update Instance Settings | Administrator | None |

## interest { #tag-interest }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/interest/catalog` | Get Catalog | Signed-in user | None |
| `POST` | `/api/v1/interest/dismiss` | Dismiss | Signed-in user | Triage |
| `POST` | `/api/v1/interest/dismiss/bulk` | Dismiss Many | Signed-in user | Triage |
| `GET` | `/api/v1/interest/dismissals` | List Dismissals | Signed-in user | None |
| `DELETE` | `/api/v1/interest/dismissals/{dismissal_id}` | Restore Dismissal | Signed-in user | Triage |
| `POST` | `/api/v1/interest/project` | Project Interest | Signed-in user | None |
| `GET` | `/api/v1/interest/rules` | List Rules | Signed-in user | None |
| `POST` | `/api/v1/interest/rules` | Create Rule | Signed-in user | Triage |
| `POST` | `/api/v1/interest/rules/preview` | Preview Rule | Signed-in user | None |
| `PATCH` | `/api/v1/interest/rules/{rule_id}` | Update Rule | Signed-in user | Triage |
| `DELETE` | `/api/v1/interest/rules/{rule_id}` | Delete Rule | Signed-in user | Triage |
| `POST` | `/api/v1/interest/scan/{scan_id}` | Scan Interest | Signed-in user | None |
| `POST` | `/api/v1/interest/scan/{scan_id}/judge` | Judge Scan | Signed-in user | AI |
| `POST` | `/api/v1/interest/scan/{scan_id}/suggestions` | Rule Suggestions | Signed-in user | AI |

## investigate { #tag-investigate }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/investigate/approve` | Approve | Signed-in user | AI, Scanning |
| `GET` | `/api/v1/investigate/brief` | Brief | Signed-in user | AI |
| `POST` | `/api/v1/investigate/decline` | Decline | Signed-in user | AI |
| `POST` | `/api/v1/investigate/run` | Run | Signed-in user | AI |

## ips { #tag-ips }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/ips/facets` | Facet values and counts for IP addresses | Signed-in user | None |
| `POST` | [`/api/v1/ips/search`](../developers/api/search-ips.md) | Search IP addresses | Signed-in user | None |
| `POST` | `/api/v1/ips/search/counts` | IP address counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/ips/search/groups` | IP addresses grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/ips/search/leads` | Suggested IP address queries with counts | Signed-in user | None |
| `POST` | `/api/v1/ips/search/tabs` | Ip Search Tabs | Signed-in user | None |

## issue-trackers { #tag-issue-trackers }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/issue-trackers` | List Trackers | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers` | Create Tracker | Administrator | None |
| `GET` | `/api/v1/issue-trackers/issues` | List Issues | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers/issues` | File Issues | Signed-in user | Issue filing |
| `POST` | `/api/v1/issue-trackers/issues/plan` | Plan Issues | Signed-in user | Issue filing |
| `DELETE` | `/api/v1/issue-trackers/issues/{issue_id}` | Unlink Issue | Signed-in user | Issue filing |
| `POST` | `/api/v1/issue-trackers/issues/{issue_id}/refresh` | Refresh Issue | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers/issues/{issue_id}/retry` | Retry Issue | Signed-in user | Issue filing |
| `GET` | `/api/v1/issue-trackers/routes` | List Routes | Signed-in user | None |
| `PUT` | `/api/v1/issue-trackers/routes` | Set Route | Administrator | None |
| `DELETE` | `/api/v1/issue-trackers/routes/{route_id}` | Delete Route | Administrator | None |
| `POST` | `/api/v1/issue-trackers/test` | Test Tracker Config | Administrator | None |
| `PATCH` | `/api/v1/issue-trackers/{tracker_id}` | Update Tracker | Administrator | None |
| `DELETE` | `/api/v1/issue-trackers/{tracker_id}` | Delete Tracker | Administrator | None |
| `GET` | `/api/v1/issue-trackers/{tracker_id}/destinations` | Tracker Destinations | Administrator | None |
| `GET` | `/api/v1/issue-trackers/{tracker_id}/issue-types` | Tracker Issue Types | Administrator | None |
| `POST` | `/api/v1/issue-trackers/{tracker_id}/test` | Test Tracker | Administrator | None |

## lookalikes { #tag-lookalikes }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/lookalikes` | Scan Lookalikes | Signed-in user | None |
| `GET` | `/api/v1/lookalikes/target/{target_id}` | Target Lookalikes | Signed-in user | None |
| `PATCH` | `/api/v1/lookalikes/triage` | Triage Lookalikes | Signed-in user | Triage |

## mcp { #tag-mcp }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/mcp/calls` | Mcp Calls | Administrator | None |
| `PATCH` | `/api/v1/mcp/settings` | Update Mcp | Administrator | None |
| `GET` | `/api/v1/mcp/status` | Mcp Status | Signed-in user | None |
| `GET` | `/api/v1/mcp/tokens` | Mcp Tokens | Administrator | None |
| `POST` | `/api/v1/mcp/tokens` | Create Mcp Token | Administrator | None |
| `PATCH` | `/api/v1/mcp/tokens/{token_id}` | Update Mcp Token | Administrator | None |
| `DELETE` | `/api/v1/mcp/tokens/{token_id}` | Delete Mcp Token | Administrator | None |
| `POST` | `/api/v1/mcp/tokens/{token_id}/revoke` | Revoke Mcp Token | Administrator | None |
| `GET` | `/api/v1/mcp/tools` | Mcp Tools | Signed-in user | None |

## media { #tag-media }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/media/screenshot` | Get Screenshot | Signed-in user | None |

## notes { #tag-notes }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notes` | Notes of a project | Signed-in user | None |
| `POST` | `/api/v1/notes` | Add a note | Signed-in user | Triage |
| `GET` | `/api/v1/notes/facets` | Note Facets | Signed-in user | None |
| `GET` | `/api/v1/notes/tags` | Note tags and their counts | Signed-in user | None |
| `GET` | `/api/v1/notes/{note_id}` | One note | Signed-in user | None |
| `PATCH` | `/api/v1/notes/{note_id}` | Edit a note | Signed-in user | Triage |
| `DELETE` | `/api/v1/notes/{note_id}` | Delete a note | Signed-in user | Triage |

## notification-channels { #tag-notification-channels }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notification-channels` | List Channels | Administrator | None |
| `POST` | `/api/v1/notification-channels` | Create Channel | Administrator | None |
| `POST` | `/api/v1/notification-channels/test` | Test Channel Config | Administrator | None |
| `PATCH` | `/api/v1/notification-channels/{id}` | Update Channel | Administrator | None |
| `DELETE` | `/api/v1/notification-channels/{id}` | Delete Channel | Administrator | None |
| `POST` | `/api/v1/notification-channels/{id}/test` | Test Channel | Administrator | None |

## notifications { #tag-notifications }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notifications` | List Notifications | Signed-in user | None |
| `DELETE` | `/api/v1/notifications` | Clear All Notifications | Signed-in user | None |
| `POST` | `/api/v1/notifications/read-all` | Mark All Notifications As Read | Signed-in user | None |
| `GET` | `/api/v1/notifications/stats` | Get Notification Stats | Signed-in user | None |
| `DELETE` | `/api/v1/notifications/{notification_id}` | Delete Notification | Signed-in user | None |
| `PATCH` | `/api/v1/notifications/{notification_id}/read` | Mark Notification As Read | Signed-in user | None |

## onboarding { #tag-onboarding }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/onboarding/ai` | Get Ai Step | Administrator | None |
| `PUT` | `/api/v1/onboarding/ai` | Save Ai Step | Administrator | None |
| `POST` | `/api/v1/onboarding/complete` | Complete Onboarding | Administrator | None |
| `PATCH` | `/api/v1/onboarding/progress` | Update Progress | Administrator | None |
| `GET` | `/api/v1/onboarding/status` | Get Status | Signed-in user | None |

## organizations { #tag-organizations }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/organizations` | Organizations of a project | Signed-in user | None |
| `POST` | `/api/v1/organizations` | Create Organization | Signed-in user | Target editing |
| `PATCH` | `/api/v1/organizations/{organization_id}` | Update Organization | Signed-in user | Target editing |
| `DELETE` | `/api/v1/organizations/{organization_id}` | Delete Organization | Signed-in user | Deletion |

## out-of-band testing { #tag-out-of-band-testing }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/oast` | Read Oast | Signed-in user | None |
| `PATCH` | `/api/v1/oast` | Update Oast | Administrator | None |
| `POST` | `/api/v1/oast/reset` | Reset Oast | Administrator | None |
| `POST` | `/api/v1/oast/test` | Test Oast | Administrator | None |

## ports { #tag-ports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/ports/ai` | Service Ai | Signed-in user | None |
| `GET` | `/api/v1/ports/exposure` | Exposed services by class | Signed-in user | None |
| `GET` | `/api/v1/ports/facets` | Facet values and counts for services | Signed-in user | None |
| `GET` | `/api/v1/ports/origins` | Origin addresses reachable behind a CDN | Signed-in user | None |
| `POST` | [`/api/v1/ports/search`](../developers/api/search-services.md) | Search services | Signed-in user | None |
| `POST` | `/api/v1/ports/search/counts` | Service counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/ports/search/groups` | Services grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/ports/search/leads` | Service Leads | Signed-in user | None |
| `POST` | `/api/v1/ports/search/tabs` | Service Tabs | Signed-in user | None |
| `POST` | `/api/v1/ports/timeline` | Services across recent runs | Signed-in user | None |

## projects { #tag-projects }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/projects` | Projects this account opens | Signed-in user | None |
| `POST` | `/api/v1/projects` | Create a project | Signed-in user | None |

## proxies { #tag-proxies }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/proxies` | List Proxies | Administrator | None |
| `POST` | `/api/v1/proxies` | Create Proxy | Administrator | None |
| `PATCH` | `/api/v1/proxies/{id}` | Update Proxy | Administrator | None |
| `DELETE` | `/api/v1/proxies/{id}` | Delete Proxy | Administrator | None |
| `POST` | `/api/v1/proxies/{id}/set-default` | Set Default Proxy | Administrator | None |
| `POST` | `/api/v1/proxies/{id}/test` | Test Proxy | Administrator | None |

## reference { #tag-reference }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/reference` | Api Reference | Signed-in user | None |

## remote-control { #tag-remote-control }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/remote-control/channels/{channel}/calls` | List Calls | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/chats` | List Chats | Administrator | None |
| `PATCH` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}` | Update Chat | Administrator | None |
| `DELETE` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}` | Delete Chat | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}/revoke` | Revoke Chat | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/commands` | List Commands | Signed-in user | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/connect` | Connect Channel | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/disconnect` | Disconnect Channel | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/pending` | Pending Pairings | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/pending/{code}/approve` | Approve Pairing | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/pending/{code}/block` | Block Pairing | Administrator | None |
| `PATCH` | `/api/v1/remote-control/channels/{channel}/settings` | Update Channel | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/status` | Channel Status | Signed-in user | None |

## reports { #tag-reports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/reports` | List Reports | Signed-in user | None |
| `POST` | `/api/v1/reports` | Create Report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/catalog` | Report Catalog | Signed-in user | None |
| `GET` | `/api/v1/reports/defaults` | Report Defaults | Signed-in user | None |
| `PUT` | `/api/v1/reports/defaults` | Set Report Defaults | Administrator | None |
| `POST` | `/api/v1/reports/estimate` | Estimate Report | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/fonts` | Upload Font | Administrator | None |
| `DELETE` | `/api/v1/reports/fonts/{slug}` | Delete Font | Administrator | None |
| `GET` | `/api/v1/reports/templates` | List Templates | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/templates` | Create Template | Signed-in user | Reporting |
| `PATCH` | `/api/v1/reports/templates/{template_id}` | Update Template | Signed-in user | Reporting |
| `DELETE` | `/api/v1/reports/templates/{template_id}` | Delete Template | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/themes` | Upload Theme | Administrator | None |
| `DELETE` | `/api/v1/reports/themes/{slug}` | Delete Theme | Administrator | None |
| `GET` | `/api/v1/reports/themes/{slug}/source` | Theme Source | Signed-in user | None |
| `GET` | `/api/v1/reports/{report_id}` | Get Report | Signed-in user | None |
| `DELETE` | `/api/v1/reports/{report_id}` | Delete Report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/{report_id}/download` | Download Report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/{report_id}/preview` | Preview Report | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/{report_id}/retry` | Retry Report | Signed-in user | Reporting |

## scan-contexts { #tag-scan-contexts }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/contexts` | List Contexts | Signed-in user | None |
| `POST` | `/api/v1/contexts` | Create Context | Signed-in user | Scan setup |
| `GET` | `/api/v1/contexts/{id}` | Get Context | Signed-in user | None |
| `PATCH` | `/api/v1/contexts/{id}` | Update Context | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/contexts/{id}` | Delete Context | Signed-in user | Scan setup |
| `POST` | `/api/v1/contexts/{id}/duplicate` | Duplicate Context | Signed-in user | Scan setup |

## scan-engines { #tag-scan-engines }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/engines` | List Engines | Signed-in user | None |
| `POST` | `/api/v1/engines` | Create Engine | Signed-in user | Scan setup |
| `GET` | `/api/v1/engines/catalog` | Engine Catalog | Signed-in user | None |
| `POST` | `/api/v1/engines/import` | Import Engine | Signed-in user | Scan setup |
| `POST` | `/api/v1/engines/preview` | Preview Engine Stages | Signed-in user | None |
| `GET` | `/api/v1/engines/{id}` | Get Engine | Signed-in user | None |
| `PATCH` | `/api/v1/engines/{id}` | Update Engine | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/engines/{id}` | Delete Engine | Signed-in user | Scan setup |
| `POST` | `/api/v1/engines/{id}/duplicate` | Duplicate Engine | Signed-in user | Scan setup |
| `GET` | `/api/v1/engines/{id}/export` | Export Engine | Signed-in user | None |

## scan-tags { #tag-scan-tags }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/scan-tags` | List Scan Tags | Signed-in user | None |
| `POST` | `/api/v1/scan-tags/assign` | Assign Scan Tags | Signed-in user | Target editing |

## scans { #tag-scans }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/scans` | Scans of a project | Signed-in user | None |
| `POST` | [`/api/v1/scans/batch`](../developers/api/start-scan.md) | Start scans | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/cancel-all` | Cancel All Scans | Signed-in user | Scanning |
| `GET` | [`/api/v1/scans/compare`](../developers/api/compare-runs.md) | Compare two runs of a target | Signed-in user | None |
| `GET` | `/api/v1/scans/compare/diff` | Two runs compared as a text diff | Signed-in user | None |
| `GET` | `/api/v1/scans/compare/rows` | Changed rows of one dimension between two runs | Signed-in user | None |
| `GET` | `/api/v1/scans/daily` | Daily Runs | Signed-in user | None |
| `GET` | `/api/v1/scans/latest` | Latest scan of each target | Signed-in user | None |
| `POST` | `/api/v1/scans/preview` | Preview Scan | Signed-in user | None |
| `POST` | `/api/v1/scans/rescan` | Rescan Assets | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/rescan/preview` | Rescan Preview | Signed-in user | None |
| `GET` | `/api/v1/scans/rescan/schema` | Rescan Vocabulary | Signed-in user | None |
| `GET` | `/api/v1/scans/stats` | Scan counts by status | Signed-in user | None |
| `GET` | `/api/v1/scans/trends` | Finding Trends | Signed-in user | None |
| `GET` | [`/api/v1/scans/{id}`](../developers/api/get-scan.md) | One scan | Signed-in user | None |
| `DELETE` | `/api/v1/scans/{id}` | Delete a scan and its results | Signed-in user | Deletion |
| `GET` | `/api/v1/scans/{id}/activities` | Stages of a scan and their status | Signed-in user | None |
| `POST` | `/api/v1/scans/{id}/cancel` | Cancel a scan | Signed-in user | Scanning |
| `GET` | `/api/v1/scans/{id}/commands` | List Scan Commands | Signed-in user | None |
| `GET` | `/api/v1/scans/{id}/commands/{command_id}` | Get Scan Command | Signed-in user | None |
| `GET` | `/api/v1/scans/{id}/comparable` | Runs a scan can be compared with | Signed-in user | None |
| `POST` | `/api/v1/scans/{id}/pause` | Pause a scan | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/{id}/resume` | Resume a paused scan | Signed-in user | Scanning |
| `GET` | `/api/v1/scans/{scan_id}/rechecks` | Scan Rechecks | Signed-in user | None |

## schedules { #tag-schedules }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/schedules` | List Schedules | Signed-in user | None |
| `POST` | `/api/v1/schedules` | Create Schedule | Signed-in user | Scan setup |
| `PATCH` | `/api/v1/schedules/{id}` | Update Schedule | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/schedules/{id}` | Delete Schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/pause` | Pause Schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/resume` | Resume Schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/run-now` | Run Schedule Now | Signed-in user | Scanning |

## secrets { #tag-secrets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/secrets/coverage` | Secret Coverage | Signed-in user | None |
| `GET` | `/api/v1/secrets/facets` | Secret Facets | Signed-in user | None |
| `POST` | [`/api/v1/secrets/search`](../developers/api/search-secrets.md) | Search Secrets | Signed-in user | None |
| `POST` | `/api/v1/secrets/search/counts` | Secret Search Counts | Signed-in user | None |
| `POST` | `/api/v1/secrets/search/groups` | Secret Groups | Signed-in user | None |
| `GET` | `/api/v1/secrets/{secret_id}` | Get Secret | Signed-in user | None |

## software { #tag-software }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/software/coverage` | Software Coverage | Signed-in user | None |
| `GET` | `/api/v1/software/facets` | Software Facets | Signed-in user | None |
| `POST` | [`/api/v1/software/search`](../developers/api/search-software.md) | Search software CVEs inferred from versions | Signed-in user | None |
| `POST` | `/api/v1/software/search/counts` | Software CVE counts for several queries | Signed-in user | None |

## subdomains { #tag-subdomains }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/subdomains/correlation` | Subdomain Correlation | Signed-in user | None |
| `GET` | `/api/v1/subdomains/correlation-graph` | Subdomain Correlation Graph | Signed-in user | None |
| `GET` | `/api/v1/subdomains/facets` | Facet values and counts for web assets | Signed-in user | None |
| `GET` | `/api/v1/subdomains/hosting` | Subdomain Hosting | Signed-in user | None |
| `GET` | `/api/v1/subdomains/hygiene` | Web hygiene check results | Signed-in user | None |
| `GET` | `/api/v1/subdomains/insights` | Subdomain Insights | Signed-in user | None |
| `GET` | `/api/v1/subdomains/posture` | Domain posture check results | Signed-in user | None |
| `POST` | [`/api/v1/subdomains/search`](../developers/api/search-web-assets.md) | Search web assets | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/counts` | Web asset counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/groups` | Web assets grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/leads` | Subdomain Search Leads | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/renders` | Subdomain Search Renders | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/tabs` | Subdomain Search Tabs | Signed-in user | None |
| `GET` | `/api/v1/subdomains/tech` | Technologies and their web asset counts | Signed-in user | None |
| `POST` | `/api/v1/subdomains/timeline` | Web assets across recent runs | Signed-in user | None |
| `POST` | `/api/v1/subdomains/timeline/renders` | Subdomain Render Timeline | Signed-in user | None |

## surface { #tag-surface }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/surface/delete` | Delete Rows | Signed-in user | Deletion |
| `GET` | `/api/v1/surface/overview` | Surface Overview | Signed-in user | None |
| `GET` | `/api/v1/surface/schemas` | Surface Schemas | Signed-in user | None |

## tags { #tag-tags }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/tags` | Tags of a project | Signed-in user | None |
| `POST` | `/api/v1/tags` | Create Tag | Signed-in user | Target editing |
| `PATCH` | `/api/v1/tags/{tag_id}` | Update Tag | Signed-in user | Target editing |
| `DELETE` | `/api/v1/tags/{tag_id}` | Delete Tag | Signed-in user | Deletion |

## targets { #tag-targets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/targets` | Targets of a project | Signed-in user | None |
| `POST` | [`/api/v1/targets`](../developers/api/create-target.md) | Add a target | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/bulk` | Add targets | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/counts` | Get Target Counts | Signed-in user | None |
| `POST` | `/api/v1/targets/enrich/bulk` | Bulk Enrich Targets | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/estate` | Get Project Estate | Signed-in user | None |
| `PATCH` | `/api/v1/targets/estate/triage` | Triage Estate | Signed-in user | Triage |
| `GET` | `/api/v1/targets/ids` | List Matching Target Ids | Signed-in user | None |
| `POST` | `/api/v1/targets/import/csv` | Import Targets Csv | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/import/json` | Import Targets Json | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/organizations/bulk` | Bulk Add Organizations | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/search` | Search Targets By Value | Signed-in user | None |
| `GET` | `/api/v1/targets/stats` | Get Target Stats | Signed-in user | None |
| `POST` | `/api/v1/targets/tags/bulk` | Add tags to targets | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/validate` | Validate Target Endpoint | Signed-in user | None |
| `POST` | `/api/v1/targets/validate/batch` | Validate Target Batch | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}` | One target | Signed-in user | None |
| `PATCH` | `/api/v1/targets/{target_id}` | Update a target | Signed-in user | Target editing |
| `DELETE` | `/api/v1/targets/{target_id}` | Remove a target and its scans | Signed-in user | Deletion |
| `POST` | `/api/v1/targets/{target_id}/assets` | Search Target Assets | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/bgp` | Get Target Bgp | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/bgp/refresh` | Refresh Target Bgp | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/detail` | One target with its WHOIS, DNS and BGP records | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/dns` | Get Target Dns | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/dns/refresh` | Refresh Target Dns | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/estate` | Get Target Estate | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/infostealer` | Get Target Infostealer | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/infostealer/refresh` | Refresh Target Infostealer | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/programs` | Get Target Programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/targets/{target_id}/relations` | Get Target Relations | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/seeds` | List Target Seeds | Signed-in user | None |
| `PUT` | `/api/v1/targets/{target_id}/seeds` | Write Target Seeds | Signed-in user | Target editing |
| `DELETE` | `/api/v1/targets/{target_id}/seeds/{seed_id}` | Delete Target Seed | Signed-in user | Deletion |
| `GET` | `/api/v1/targets/{target_id}/summary` | Counts and coverage of a target by dimension | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/whois/refresh` | Refresh Target Whois | Signed-in user | Target editing |

## threat intelligence { #tag-threat-intelligence }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `PUT` | `/api/v1/threat-intel/auto-sync` | Set Auto Sync | Administrator | None |
| `GET` | `/api/v1/threat-intel/changes` | Changes | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/finding/{vulnerability_id}` | Finding | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/signal/{kind}` | Signal Findings | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/status` | Status | Signed-in user | None |
| `POST` | `/api/v1/threat-intel/sync` | Sync | Administrator | None |

## toolbox { #tag-toolbox }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/toolbox/catalog` | Toolbox Catalog | Signed-in user | None |
| `POST` | `/api/v1/toolbox/run` | Run Tool | Signed-in user | Toolbox |
| `GET` | `/api/v1/toolbox/runs` | Toolbox Runs | Signed-in user | None |
| `DELETE` | `/api/v1/toolbox/runs` | Clear Toolbox Runs | Signed-in user | None |
| `GET` | `/api/v1/toolbox/runs/{run_id}` | Toolbox Run | Signed-in user | None |

## tools/whois { #tag-tools-whois }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/tools/whois/correlations/nameserver` | Find by nameserver | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/correlations/network` | Find by network | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/correlations/registrant` | Find by registrant | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/correlations/registrar` | Find by registrar | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/correlations/target/{target_id}` | Target correlations | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/correlations/targets` | Correlations for several targets | Signed-in user | None |
| `GET` | `/api/v1/tools/whois/records/{record_id}` | Get WHOIS record | Signed-in user | None |
| `POST` | `/api/v1/tools/whois/records/{record_id}/refresh` | Refresh WHOIS record | Signed-in user | Toolbox |

## tripwires { #tag-tripwires }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/tripwires` | List Tripwires | Signed-in user | None |
| `POST` | `/api/v1/tripwires` | Create Tripwire | Signed-in user | Tripwire editing |
| `POST` | `/api/v1/tripwires/backtest` | Backtest Tripwire | Signed-in user | None |
| `GET` | `/api/v1/tripwires/catalog` | Tripwire Catalog | Signed-in user | None |
| `POST` | `/api/v1/tripwires/daily/preview` | Preview Daily Tripwire | Signed-in user | None |
| `POST` | `/api/v1/tripwires/preview` | Preview Tripwire | Signed-in user | None |
| `GET` | `/api/v1/tripwires/runs/{run_id}` | Get Run | Signed-in user | None |
| `PATCH` | `/api/v1/tripwires/{tripwire_id}` | Update Tripwire | Signed-in user | Tripwire editing |
| `DELETE` | `/api/v1/tripwires/{tripwire_id}` | Delete Tripwire | Signed-in user | Tripwire editing |
| `GET` | `/api/v1/tripwires/{tripwire_id}/runs` | List Runs | Signed-in user | None |
| `GET` | `/api/v1/tripwires/{tripwire_id}/runs/counts` | Run Counts | Signed-in user | None |

## two-factor { #tag-two-factor }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/2fa/disable` | Disable 2Fa | Signed-in user | None |
| `POST` | `/api/v1/auth/2fa/login` | Login 2Fa | None | None |
| `POST` | `/api/v1/auth/2fa/setup` | Setup 2Fa | Signed-in user | None |
| `GET` | `/api/v1/auth/2fa/status` | Status 2Fa | Signed-in user | None |
| `POST` | `/api/v1/auth/2fa/verify` | Verify 2Fa | Signed-in user | None |

## untagged { #tag-untagged }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/` | Root | None | None |

## users { #tag-users }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/users` | List Users | Administrator | None |
| `POST` | `/api/v1/users` | Create User | Administrator | None |
| `PATCH` | `/api/v1/users/{user_id}` | Update User | Administrator | None |
| `DELETE` | `/api/v1/users/{user_id}` | Delete User | Administrator | None |
| `PUT` | `/api/v1/users/{user_id}/projects` | Set User Projects | Administrator | None |
| `GET` | `/api/v1/users/{user_id}/summary` | Get User Summary | Signed-in user | None |

## viewdns { #tag-viewdns }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/tools/viewdns/cached-counts` | Cached Counts | Signed-in user | None |
| `GET` | `/api/v1/tools/viewdns/reverse-ip/{host}` | Reverse Ip | Signed-in user | Toolbox for a live lookup (`cached_only` false) |
| `GET` | `/api/v1/tools/viewdns/reverse-ns/{nameserver}` | Reverse Ns | Signed-in user | Toolbox for a live lookup (`cached_only` false) |
| `GET` | `/api/v1/tools/viewdns/reverse-whois` | Reverse Whois | Signed-in user | Toolbox for a live lookup (`cached_only` false) |

## vulnerabilities { #tag-vulnerabilities }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/vulnerabilities/coverage` | Vulnerability scan coverage by tier | Signed-in user | None |
| `GET` | `/api/v1/vulnerabilities/facets` | Facet values and counts for findings | Signed-in user | None |
| `GET` | `/api/v1/vulnerabilities/overview` | Finding counts by severity | Signed-in user | None |
| `POST` | [`/api/v1/vulnerabilities/search`](../developers/api/search-vulnerabilities.md) | Search findings | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/counts` | Finding counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/groups` | Findings grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/issues` | Findings grouped into issues by check | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/leads` | Vulnerability Leads | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/tabs` | Vulnerability Tabs | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/timeline` | Finding Timeline | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/triage/bulk` | Set the triage state of several findings | Signed-in user | Triage |
| `PATCH` | `/api/v1/vulnerabilities/triage/{fingerprint}` | Set the triage state of a finding | Signed-in user | Triage |
| `GET` | `/api/v1/vulnerabilities/{vulnerability_id}` | One finding with its request and response | Signed-in user | None |

## vulnerability templates { #tag-vulnerability-templates }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/vuln-templates/search` | Search Templates | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/seen` | Templates Seen | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/selection` | Preview Selection | Signed-in user | None |
| `GET` | `/api/v1/vuln-templates/stats` | Library Stats | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/sync` | Sync Library | Administrator | None |
| `POST` | `/api/v1/vuln-templates/upload` | Upload Templates | Administrator | None |
| `PATCH` | `/api/v1/vuln-templates/{template_id}` | Update Template | Administrator | None |
| `DELETE` | `/api/v1/vuln-templates/{template_id}` | Delete Template | Administrator | None |
| `GET` | `/api/v1/vuln-templates/{template_id}/source` | Read Source | Signed-in user | None |
| `PUT` | `/api/v1/vuln-templates/{template_id}/source` | Write Source | Administrator | None |

## whats-new { #tag-whats-new }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/whats-new` | Whats New | Signed-in user | None |
| `POST` | `/api/v1/whats-new/seen` | Whats New Seen | Signed-in user | None |
| `GET` | `/api/v1/whats-new/unseen` | Whats New Unseen | Signed-in user | None |
| `GET` | `/api/v1/whats-new/visual` | Whats New Visual | Signed-in user | None |

## wordlists { #tag-wordlists }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/wordlists` | List Wordlists | Signed-in user | None |
| `POST` | `/api/v1/wordlists` | Upload Wordlists | Administrator | None |
| `DELETE` | `/api/v1/wordlists/{wordlist_id}` | Delete Wordlist | Administrator | None |
| `GET` | `/api/v1/wordlists/{wordlist_id}/preview` | Preview Wordlist | Signed-in user | None |

