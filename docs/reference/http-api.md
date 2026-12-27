---
title: HTTP API paths
description: The reNgine HTTP API has 482 operations on 414 paths in 63 tags. This page lists each operation and the access it needs.
sources:
  - api/app/main.py
  - api/app/api/v1/
  - api/app/api/deps.py
revised: 2026-12-07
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
| Signed-in user | 374 |
| Administrator | 95 |
| Connector token | 7 |
| None | 6 |

## Tags

A tag is a group of operations for the same part of reNgine. Each tag section lists its operations with a summary and the access each one needs. A path that has its own page links to that page. The API has these tags.

[about](#tag-about), [access-keys](#tag-access-keys), [activity](#tag-activity), [ai](#tag-ai), [api-keys](#tag-api-keys), [ask](#tag-ask), [authentication](#tag-authentication), [bounty-programs](#tag-bounty-programs), [bounty-reports](#tag-bounty-reports), [cloud-storage](#tag-cloud-storage), [connectors](#tag-connectors), [cves](#tag-cves), [dashboard](#tag-dashboard), [datasets](#tag-datasets), [domain-posture](#tag-domain-posture), [endpoints](#tag-endpoints), [events](#tag-events), [exports](#tag-exports), [health](#tag-health), [http-assets](#tag-http-assets), [instance-settings](#tag-instance-settings), [interest](#tag-interest), [investigate](#tag-investigate), [ips](#tag-ips), [issue-trackers](#tag-issue-trackers), [lookalikes](#tag-lookalikes), [mcp](#tag-mcp), [media](#tag-media), [notes](#tag-notes), [notification-channels](#tag-notification-channels), [notifications](#tag-notifications), [onboarding](#tag-onboarding), [organizations](#tag-organizations), [out-of-band-testing](#tag-out-of-band-testing), [ports](#tag-ports), [projects](#tag-projects), [proxies](#tag-proxies), [reference](#tag-reference), [remote-control](#tag-remote-control), [reports](#tag-reports), [scan-contexts](#tag-scan-contexts), [scan-engines](#tag-scan-engines), [scan-tags](#tag-scan-tags), [scans](#tag-scans), [schedules](#tag-schedules), [secrets](#tag-secrets), [software](#tag-software), [subdomains](#tag-subdomains), [surface](#tag-surface), [tags](#tag-tags), [targets](#tag-targets), [threat-intelligence](#tag-threat-intelligence), [toolbox](#tag-toolbox), [tripwires](#tag-tripwires), [two-factor](#tag-two-factor), [untagged](#tag-untagged), [users](#tag-users), [viewdns](#tag-viewdns), [vulnerabilities](#tag-vulnerabilities), [vulnerability-templates](#tag-vulnerability-templates), [whats-new](#tag-whats-new), [whois](#tag-whois), [wordlists](#tag-wordlists)

## about { #tag-about }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/about` | Read about | Signed-in user | None |

## access-keys { #tag-access-keys }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/access-keys` | List own keys | Signed-in user | None |
| `POST` | `/api/v1/access-keys` | Create key | Signed-in user | API access |
| `DELETE` | `/api/v1/access-keys/{key_id}` | Revoke own key | Signed-in user | None |
| `GET` | `/api/v1/users/{user_id}/access-keys` | List user keys | Administrator | None |
| `DELETE` | `/api/v1/users/{user_id}/access-keys/{key_id}` | Revoke user key | Administrator | None |

## activity { #tag-activity }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/activity` | List activity logs | Signed-in user | None |

## ai { #tag-ai }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `DELETE` | `/api/v1/ai/cache` | Clear AI cache | Administrator | None |
| `GET` | `/api/v1/ai/calls` | Recent calls | Signed-in user | None |
| `GET` | `/api/v1/ai/catalog` | AI catalog | Signed-in user | None |
| `GET` | `/api/v1/ai/connections` | List connections | Signed-in user | None |
| `POST` | `/api/v1/ai/connections` | Create connection | Administrator | None |
| `PATCH` | `/api/v1/ai/connections/{connection_id}` | Update connection | Administrator | None |
| `DELETE` | `/api/v1/ai/connections/{connection_id}` | Delete connection | Administrator | None |
| `POST` | `/api/v1/ai/connections/{connection_id}/test` | Test connection | Administrator | None |
| `POST` | `/api/v1/ai/connections/{connection_id}/use` | Use connection | Administrator | None |
| `POST` | `/api/v1/ai/models` | List models | Administrator | None |
| `PATCH` | `/api/v1/ai/settings` | Update AI | Administrator | None |
| `GET` | `/api/v1/ai/status` | AI status | Signed-in user | None |
| `POST` | `/api/v1/ai/test` | Test AI | Administrator | None |

## api-keys { #tag-api-keys }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/api-keys` | List API keys | Administrator | None |
| `POST` | `/api/v1/api-keys` | Create API key | Administrator | None |
| `GET` | `/api/v1/api-keys/providers` | List providers | Administrator | None |
| `PATCH` | `/api/v1/api-keys/{key_id}` | Update API key | Administrator | None |
| `DELETE` | `/api/v1/api-keys/{key_id}` | Delete API key | Administrator | None |
| `GET` | `/api/v1/api-keys/{key_id}/reveal` | Reveal API key | Administrator | None |
| `POST` | `/api/v1/api-keys/{key_id}/test` | Test API key | Administrator | None |

## ask { #tag-ask }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/ask/brief/software` | Brief software | Signed-in user | None |
| `GET` | `/api/v1/ask/brief/web-asset` | Brief asset | Signed-in user | None |
| `GET` | `/api/v1/ask/brief/{vulnerability_id}` | Brief | Signed-in user | None |
| `POST` | `/api/v1/ask/engine-details` | Suggest engine details | Signed-in user | AI, Scan setup |
| `GET` | `/api/v1/ask/estate/scans` | Estate scans | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/starters` | Estate starters | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/status` | Estate status | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/threads` | Estate threads | Signed-in user | None |
| `POST` | `/api/v1/ask/estate/threads` | Create estate thread | Signed-in user | AI |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}` | Get estate thread | Signed-in user | None |
| `DELETE` | `/api/v1/ask/estate/threads/{thread_id}` | Delete estate thread | Signed-in user | AI |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}/blocks` | Estate blocks | Signed-in user | None |
| `GET` | `/api/v1/ask/estate/threads/{thread_id}/blocks/{block_id}` | Estate block page | Signed-in user | None |
| `PUT` | `/api/v1/ask/estate/threads/{thread_id}/blocks/{block_id}/query` | Edit estate block | Signed-in user | AI |
| `POST` | `/api/v1/ask/estate/threads/{thread_id}/messages` | Ask estate | Signed-in user | AI |
| `GET` | `/api/v1/ask/threads` | List threads | Signed-in user | None |
| `POST` | `/api/v1/ask/threads` | Create thread | Signed-in user | AI |
| `DELETE` | `/api/v1/ask/threads` | Delete threads | Signed-in user | AI |
| `GET` | `/api/v1/ask/threads/{thread_id}` | Get thread | Signed-in user | None |
| `DELETE` | `/api/v1/ask/threads/{thread_id}` | Delete thread | Signed-in user | AI |
| `POST` | `/api/v1/ask/threads/{thread_id}/messages` | Ask | Signed-in user | AI |

## authentication { #tag-authentication }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/change-password` | Change password | Signed-in user | None |
| `POST` | `/api/v1/auth/change-username` | Change username | Signed-in user | None |
| `POST` | `/api/v1/auth/login` | Log in | None | None |
| `POST` | `/api/v1/auth/logout` | Log out | None | None |
| `GET` | `/api/v1/auth/me` | Get current user info | Signed-in user | None |
| `POST` | `/api/v1/auth/refresh` | Refresh access token | None | None |

## bounty-programs { #tag-bounty-programs }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/bounty-programs` | List programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/events` | List events | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/events/seen` | Mark events seen | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/settings` | Read settings | Signed-in user | Bounty Hub |
| `PUT` | `/api/v1/bounty-programs/settings` | Write settings | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/status` | Get status | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/sync` | Sync | Administrator | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/sync-feed` | Sync feed | Administrator | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/vocabulary` | Vocabulary | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches` | List watches | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/stream` | Stream status | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/validate-query` | Validate query | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}` | Get watch | Signed-in user | Bounty Hub |
| `PATCH` | `/api/v1/bounty-programs/watches/{watch_id}` | Update watch | Signed-in user | Scanning, Target editing, Bounty Hub |
| `DELETE` | `/api/v1/bounty-programs/watches/{watch_id}` | Delete watch | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/events` | List watch events | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/hosts` | List watch hosts | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/watches/{watch_id}/hosts/counts` | Watch host counts | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/{watch_id}/hosts/{host_id}/mute` | Mute watch host | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/watches/{watch_id}/seen` | Mark watch seen | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-programs/{platform}/{handle}` | Program detail | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/import` | Import program | Signed-in user | Target editing, Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/sync` | Sync program | Administrator | Bounty Hub |
| `POST` | `/api/v1/bounty-programs/{platform}/{handle}/watch` | Create watch | Signed-in user | Scanning, Target editing, Bounty Hub |
| `GET` | `/api/v1/bounty-programs/{platform}/{handle}/watch/preview` | Watch preview | Signed-in user | Bounty Hub |

## bounty-reports { #tag-bounty-reports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/bounty-reports/{platform}` | List reports | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/counts` | Counts | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/programs` | Programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/bounty-reports/{platform}/summary` | Summary | Signed-in user | Bounty Hub |
| `POST` | `/api/v1/bounty-reports/{platform}/sync` | Sync | Signed-in user | Bounty Hub |

## cloud-storage { #tag-cloud-storage }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/cloud-storage` | Scan cloud storage | Signed-in user | None |
| `GET` | `/api/v1/cloud-storage/target/{target_id}` | Target cloud storage | Signed-in user | None |
| `PATCH` | `/api/v1/cloud-storage/triage` | Triage cloud storage | Signed-in user | Triage |

## connectors { #tag-connectors }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/connectors` | List connectors | Signed-in user | None |
| `POST` | `/api/v1/connectors` | Create connector | Administrator | None |
| `GET` | `/api/v1/connectors/actions` | Collect actions | Connector token | None |
| `GET` | `/api/v1/connectors/catalog` | Catalog | Signed-in user | None |
| `GET` | `/api/v1/connectors/client/{kind}` | Download client | Signed-in user | None |
| `POST` | `/api/v1/connectors/findings` | Report finding | Connector token | None |
| `GET` | `/api/v1/connectors/host` | Host facts | Connector token | None |
| `POST` | `/api/v1/connectors/ingest` | Ingest | Connector token | None |
| `GET` | `/api/v1/connectors/notices` | Collect notices | Connector token | None |
| `GET` | `/api/v1/connectors/scope` | Target scope | Connector token | None |
| `GET` | `/api/v1/connectors/targets` | Picker targets | Connector token | None |
| `PATCH` | `/api/v1/connectors/{connector_id}` | Update connector | Administrator | None |
| `DELETE` | `/api/v1/connectors/{connector_id}` | Delete connector | Administrator | None |
| `GET` | `/api/v1/connectors/{connector_id}/candidates` | Candidates | Signed-in user | None |
| `POST` | `/api/v1/connectors/{connector_id}/candidates/state` | Set candidate state | Signed-in user | Triage |
| `GET` | `/api/v1/connectors/{connector_id}/discovered` | Discovered | Signed-in user | None |
| `POST` | `/api/v1/connectors/{connector_id}/discovered/add` | Add discovered target | Signed-in user | Target editing |
| `POST` | `/api/v1/connectors/{connector_id}/discovered/dismiss` | Dismiss discovered | Signed-in user | Triage |
| `POST` | `/api/v1/connectors/{connector_id}/handoff` | Handoff to proxy | Signed-in user | Burp Suite |
| `POST` | `/api/v1/connectors/{connector_id}/rotate` | Rotate token | Administrator | None |
| `POST` | `/api/v1/connectors/{connector_id}/scan` | Scan queue | Signed-in user | Scanning |

## cves { #tag-cves }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/cves` | List CVEs | Signed-in user | None |
| `GET` | `/api/v1/cves/{cve}` | CVE exposure | Signed-in user | None |

## dashboard { #tag-dashboard }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/dashboard/activity` | Dashboard activity | Signed-in user | None |
| `GET` | `/api/v1/dashboard/discovery` | Dashboard discovery | Signed-in user | None |
| `GET` | `/api/v1/dashboard/overview` | Dashboard overview | Signed-in user | None |
| `GET` | `/api/v1/dashboard/programs` | Dashboard programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/dashboard/readiness` | Dashboard readiness | Signed-in user | None |
| `GET` | `/api/v1/dashboard/surface-risk` | Dashboard surface risk | Signed-in user | None |
| `GET` | `/api/v1/dashboard/window` | Dashboard window | Signed-in user | None |

## datasets { #tag-datasets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/datasets` | List datasets | Signed-in user | None |
| `POST` | `/api/v1/datasets/{kind}/sync` | Sync dataset | Administrator | None |

## domain-posture { #tag-domain-posture }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/domain-posture` | Domain posture | Signed-in user | None |
| `GET` | `/api/v1/domain-posture/project` | Project domain posture | Signed-in user | None |
| `GET` | `/api/v1/domain-posture/target/{target_id}` | Target domain posture | Signed-in user | None |

## endpoints { #tag-endpoints }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/endpoints/coverage` | Endpoint coverage | Signed-in user | None |
| `GET` | `/api/v1/endpoints/facets` | Facet values and counts for endpoints | Signed-in user | None |
| `POST` | `/api/v1/endpoints/gone` | Endpoints absent from a scan that earlier runs found | Signed-in user | None |
| `GET` | `/api/v1/endpoints/host` | Endpoint host brief | Signed-in user | None |
| `POST` | [`/api/v1/endpoints/search`](../developers/api/search-endpoints.md) | Search endpoints | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/counts` | Endpoint counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/groups` | Endpoints grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/leads` | Endpoint leads | Signed-in user | None |
| `POST` | `/api/v1/endpoints/search/tabs` | Endpoint tabs | Signed-in user | None |
| `GET` | `/api/v1/endpoints/structure` | Endpoint structure | Signed-in user | None |
| `GET` | `/api/v1/endpoints/summary` | Endpoint counts by class and source | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree` | Endpoints as a directory tree | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree/hosts` | Endpoint tree hosts | Signed-in user | None |
| `POST` | `/api/v1/endpoints/tree/leaves` | Endpoint tree leaves | Signed-in user | None |
| `POST` | `/api/v1/endpoints/verify` | Endpoint verify branch | Signed-in user | Scanning |
| `GET` | `/api/v1/endpoints/{endpoint_id}` | One endpoint with its response | Signed-in user | None |

## events { #tag-events }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/events/stream` | Event stream | Signed-in user | None |

## exports { #tag-exports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/exports` | Exports of a project | Signed-in user | Reporting |
| `POST` | [`/api/v1/exports`](../developers/api/export.md) | Start an export | Signed-in user | Reporting |
| `GET` | `/api/v1/exports/{export_id}` | One export and its status | Signed-in user | Reporting |
| `DELETE` | `/api/v1/exports/{export_id}` | Delete export | Signed-in user | Reporting |
| `GET` | `/api/v1/exports/{export_id}/download` | Download an export file | Signed-in user | Reporting |
| `POST` | `/api/v1/exports/{export_id}/rerun` | Rerun export | Signed-in user | Reporting |

## health { #tag-health }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/health/health` | Health check | None | None |
| `GET` | `/api/v1/health/queues` | Queue health | Administrator | None |

## http-assets { #tag-http-assets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/http-assets/{asset_id}` | One web asset response with its headers and body | Signed-in user | None |

## instance-settings { #tag-instance-settings }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/instance-settings` | Get instance settings | Signed-in user | None |
| `PATCH` | `/api/v1/instance-settings` | Update instance settings | Administrator | None |

## interest { #tag-interest }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/interest/catalog` | Get catalog | Signed-in user | None |
| `POST` | `/api/v1/interest/dismiss` | Dismiss | Signed-in user | Triage |
| `POST` | `/api/v1/interest/dismiss/bulk` | Dismiss many | Signed-in user | Triage |
| `GET` | `/api/v1/interest/dismissals` | List dismissals | Signed-in user | None |
| `DELETE` | `/api/v1/interest/dismissals/{dismissal_id}` | Restore dismissal | Signed-in user | Triage |
| `POST` | `/api/v1/interest/project` | Project interest | Signed-in user | None |
| `GET` | `/api/v1/interest/rules` | List rules | Signed-in user | None |
| `POST` | `/api/v1/interest/rules` | Create rule | Signed-in user | Triage |
| `POST` | `/api/v1/interest/rules/preview` | Preview rule | Signed-in user | None |
| `PATCH` | `/api/v1/interest/rules/{rule_id}` | Update rule | Signed-in user | Triage |
| `DELETE` | `/api/v1/interest/rules/{rule_id}` | Delete rule | Signed-in user | Triage |
| `POST` | `/api/v1/interest/scan/{scan_id}` | Scan interest | Signed-in user | None |
| `POST` | `/api/v1/interest/scan/{scan_id}/judge` | Judge scan | Signed-in user | AI |
| `POST` | `/api/v1/interest/scan/{scan_id}/suggestions` | Rule suggestions | Signed-in user | AI |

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
| `POST` | `/api/v1/ips/search/tabs` | IP search tabs | Signed-in user | None |

## issue-trackers { #tag-issue-trackers }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/issue-trackers` | List trackers | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers` | Create tracker | Administrator | None |
| `GET` | `/api/v1/issue-trackers/issues` | List issues | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers/issues` | File issues | Signed-in user | Issue filing |
| `POST` | `/api/v1/issue-trackers/issues/plan` | Plan issues | Signed-in user | Issue filing |
| `DELETE` | `/api/v1/issue-trackers/issues/{issue_id}` | Unlink issue | Signed-in user | Issue filing |
| `POST` | `/api/v1/issue-trackers/issues/{issue_id}/refresh` | Refresh issue | Signed-in user | None |
| `POST` | `/api/v1/issue-trackers/issues/{issue_id}/retry` | Retry issue | Signed-in user | Issue filing |
| `GET` | `/api/v1/issue-trackers/routes` | List routes | Signed-in user | None |
| `PUT` | `/api/v1/issue-trackers/routes` | Set route | Administrator | None |
| `DELETE` | `/api/v1/issue-trackers/routes/{route_id}` | Delete route | Administrator | None |
| `POST` | `/api/v1/issue-trackers/test` | Test tracker config | Administrator | None |
| `PATCH` | `/api/v1/issue-trackers/{tracker_id}` | Update tracker | Administrator | None |
| `DELETE` | `/api/v1/issue-trackers/{tracker_id}` | Delete tracker | Administrator | None |
| `GET` | `/api/v1/issue-trackers/{tracker_id}/destinations` | Tracker destinations | Administrator | None |
| `GET` | `/api/v1/issue-trackers/{tracker_id}/issue-types` | Tracker issue types | Administrator | None |
| `POST` | `/api/v1/issue-trackers/{tracker_id}/test` | Test tracker | Administrator | None |

## lookalikes { #tag-lookalikes }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/lookalikes` | Scan lookalikes | Signed-in user | None |
| `GET` | `/api/v1/lookalikes/target/{target_id}` | Target lookalikes | Signed-in user | None |
| `PATCH` | `/api/v1/lookalikes/triage` | Triage lookalikes | Signed-in user | Triage |

## mcp { #tag-mcp }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/mcp/calls` | MCP calls | Administrator | None |
| `PATCH` | `/api/v1/mcp/settings` | Update MCP | Administrator | None |
| `GET` | `/api/v1/mcp/status` | MCP status | Signed-in user | None |
| `GET` | `/api/v1/mcp/tokens` | MCP tokens | Administrator | None |
| `POST` | `/api/v1/mcp/tokens` | Create MCP token | Administrator | None |
| `PATCH` | `/api/v1/mcp/tokens/{token_id}` | Update MCP token | Administrator | None |
| `DELETE` | `/api/v1/mcp/tokens/{token_id}` | Delete MCP token | Administrator | None |
| `POST` | `/api/v1/mcp/tokens/{token_id}/revoke` | Revoke MCP token | Administrator | None |
| `GET` | `/api/v1/mcp/tools` | MCP tools | Signed-in user | None |

## media { #tag-media }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/media/screenshot` | Get screenshot | Signed-in user | None |

## notes { #tag-notes }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notes` | Notes of a project | Signed-in user | None |
| `POST` | `/api/v1/notes` | Add a note | Signed-in user | Triage |
| `GET` | `/api/v1/notes/facets` | Note facets | Signed-in user | None |
| `GET` | `/api/v1/notes/tags` | Note tags and their counts | Signed-in user | None |
| `GET` | `/api/v1/notes/{note_id}` | One note | Signed-in user | None |
| `PATCH` | `/api/v1/notes/{note_id}` | Edit a note | Signed-in user | Triage |
| `DELETE` | `/api/v1/notes/{note_id}` | Delete a note | Signed-in user | Triage |

## notification-channels { #tag-notification-channels }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notification-channels` | List channels | Administrator | None |
| `POST` | `/api/v1/notification-channels` | Create channel | Administrator | None |
| `POST` | `/api/v1/notification-channels/test` | Test channel config | Administrator | None |
| `PATCH` | `/api/v1/notification-channels/{id}` | Update channel | Administrator | None |
| `DELETE` | `/api/v1/notification-channels/{id}` | Delete channel | Administrator | None |
| `POST` | `/api/v1/notification-channels/{id}/test` | Test channel | Administrator | None |

## notifications { #tag-notifications }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/notifications` | List notifications | Signed-in user | None |
| `DELETE` | `/api/v1/notifications` | Clear all notifications | Signed-in user | None |
| `POST` | `/api/v1/notifications/read-all` | Mark all notifications as read | Signed-in user | None |
| `GET` | `/api/v1/notifications/stats` | Get notification stats | Signed-in user | None |
| `DELETE` | `/api/v1/notifications/{notification_id}` | Delete notification | Signed-in user | None |
| `PATCH` | `/api/v1/notifications/{notification_id}/read` | Mark notification as read | Signed-in user | None |

## onboarding { #tag-onboarding }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/onboarding/ai` | Get AI step | Administrator | None |
| `PUT` | `/api/v1/onboarding/ai` | Save AI step | Administrator | None |
| `POST` | `/api/v1/onboarding/complete` | Complete onboarding | Administrator | None |
| `PATCH` | `/api/v1/onboarding/progress` | Update progress | Administrator | None |
| `GET` | `/api/v1/onboarding/status` | Get status | Signed-in user | None |

## organizations { #tag-organizations }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/organizations` | Organizations of a project | Signed-in user | None |
| `POST` | `/api/v1/organizations` | Create organization | Signed-in user | Target editing |
| `PATCH` | `/api/v1/organizations/{organization_id}` | Update organization | Signed-in user | Target editing |
| `DELETE` | `/api/v1/organizations/{organization_id}` | Delete organization | Signed-in user | Deletion |

## out-of-band-testing { #tag-out-of-band-testing }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/oast` | Out-of-band testing settings | Signed-in user | None |
| `PATCH` | `/api/v1/oast` | Update the out-of-band testing settings | Administrator | None |
| `POST` | `/api/v1/oast/reset` | Reset the out-of-band testing settings | Administrator | None |
| `POST` | `/api/v1/oast/test` | Test the callback server | Administrator | None |

## ports { #tag-ports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/ports/ai` | Service AI | Signed-in user | None |
| `GET` | `/api/v1/ports/exposure` | Exposed services by class | Signed-in user | None |
| `GET` | `/api/v1/ports/facets` | Facet values and counts for services | Signed-in user | None |
| `GET` | `/api/v1/ports/origins` | Origin addresses reachable behind a CDN | Signed-in user | None |
| `POST` | [`/api/v1/ports/search`](../developers/api/search-services.md) | Search services | Signed-in user | None |
| `POST` | `/api/v1/ports/search/counts` | Service counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/ports/search/groups` | Services grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/ports/search/leads` | Service leads | Signed-in user | None |
| `POST` | `/api/v1/ports/search/tabs` | Service tabs | Signed-in user | None |
| `POST` | `/api/v1/ports/timeline` | Services across recent runs | Signed-in user | None |

## projects { #tag-projects }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/projects` | Projects this account opens | Signed-in user | None |
| `POST` | `/api/v1/projects` | Create a project | Signed-in user | None |

## proxies { #tag-proxies }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/proxies` | List proxies | Administrator | None |
| `POST` | `/api/v1/proxies` | Create proxy | Administrator | None |
| `PATCH` | `/api/v1/proxies/{id}` | Update proxy | Administrator | None |
| `DELETE` | `/api/v1/proxies/{id}` | Delete proxy | Administrator | None |
| `POST` | `/api/v1/proxies/{id}/set-default` | Set default proxy | Administrator | None |
| `POST` | `/api/v1/proxies/{id}/test` | Test proxy | Administrator | None |

## reference { #tag-reference }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/reference` | API reference | Signed-in user | None |

## remote-control { #tag-remote-control }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/remote-control/channels/{channel}/calls` | List calls | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/chats` | List chats | Administrator | None |
| `PATCH` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}` | Update chat | Administrator | None |
| `DELETE` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}` | Delete chat | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/chats/{chat_id}/revoke` | Revoke chat | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/commands` | List commands | Signed-in user | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/connect` | Connect channel | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/disconnect` | Disconnect channel | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/pending` | Pending pairings | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/pending/{code}/approve` | Approve pairing | Administrator | None |
| `POST` | `/api/v1/remote-control/channels/{channel}/pending/{code}/block` | Block pairing | Administrator | None |
| `PATCH` | `/api/v1/remote-control/channels/{channel}/settings` | Update channel | Administrator | None |
| `GET` | `/api/v1/remote-control/channels/{channel}/status` | Channel status | Signed-in user | None |

## reports { #tag-reports }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/reports` | List reports | Signed-in user | None |
| `POST` | `/api/v1/reports` | Create report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/catalog` | Report catalog | Signed-in user | None |
| `GET` | `/api/v1/reports/defaults` | Report defaults | Signed-in user | None |
| `PUT` | `/api/v1/reports/defaults` | Set report defaults | Administrator | None |
| `POST` | `/api/v1/reports/estimate` | Estimate report | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/fonts` | Upload font | Administrator | None |
| `DELETE` | `/api/v1/reports/fonts/{slug}` | Delete font | Administrator | None |
| `GET` | `/api/v1/reports/templates` | List templates | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/templates` | Create template | Signed-in user | Reporting |
| `PATCH` | `/api/v1/reports/templates/{template_id}` | Update template | Signed-in user | Reporting |
| `DELETE` | `/api/v1/reports/templates/{template_id}` | Delete template | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/themes` | Upload theme | Administrator | None |
| `DELETE` | `/api/v1/reports/themes/{slug}` | Delete theme | Administrator | None |
| `GET` | `/api/v1/reports/themes/{slug}/source` | Theme source | Signed-in user | None |
| `GET` | `/api/v1/reports/{report_id}` | Get report | Signed-in user | None |
| `DELETE` | `/api/v1/reports/{report_id}` | Delete report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/{report_id}/download` | Download report | Signed-in user | Reporting |
| `GET` | `/api/v1/reports/{report_id}/preview` | Preview report | Signed-in user | Reporting |
| `POST` | `/api/v1/reports/{report_id}/retry` | Retry report | Signed-in user | Reporting |

## scan-contexts { #tag-scan-contexts }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/contexts` | List contexts | Signed-in user | None |
| `POST` | `/api/v1/contexts` | Create context | Signed-in user | Scan setup |
| `GET` | `/api/v1/contexts/{id}` | Get context | Signed-in user | None |
| `PATCH` | `/api/v1/contexts/{id}` | Update context | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/contexts/{id}` | Delete context | Signed-in user | Scan setup |
| `POST` | `/api/v1/contexts/{id}/duplicate` | Duplicate context | Signed-in user | Scan setup |

## scan-engines { #tag-scan-engines }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/engines` | List engines | Signed-in user | None |
| `POST` | `/api/v1/engines` | Create engine | Signed-in user | Scan setup |
| `GET` | `/api/v1/engines/catalog` | Engine catalog | Signed-in user | None |
| `POST` | `/api/v1/engines/import` | Import engine | Signed-in user | Scan setup |
| `POST` | `/api/v1/engines/preview` | Preview engine stages | Signed-in user | None |
| `GET` | `/api/v1/engines/{id}` | Get engine | Signed-in user | None |
| `PATCH` | `/api/v1/engines/{id}` | Update engine | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/engines/{id}` | Delete engine | Signed-in user | Scan setup |
| `POST` | `/api/v1/engines/{id}/duplicate` | Duplicate engine | Signed-in user | Scan setup |
| `GET` | `/api/v1/engines/{id}/export` | Export engine | Signed-in user | None |

## scan-tags { #tag-scan-tags }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/scan-tags` | List scan tags | Signed-in user | None |
| `POST` | `/api/v1/scan-tags/assign` | Assign scan tags | Signed-in user | Target editing |

## scans { #tag-scans }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/scans` | Scans of a project | Signed-in user | None |
| `POST` | [`/api/v1/scans/batch`](../developers/api/start-scan.md) | Start scans | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/cancel-all` | Cancel all scans | Signed-in user | Scanning |
| `GET` | [`/api/v1/scans/compare`](../developers/api/compare-runs.md) | Compare two runs of a target | Signed-in user | None |
| `GET` | `/api/v1/scans/compare/diff` | Two runs compared as a text diff | Signed-in user | None |
| `GET` | `/api/v1/scans/compare/rows` | Changed rows of one dimension between two runs | Signed-in user | None |
| `GET` | `/api/v1/scans/daily` | Daily runs | Signed-in user | None |
| `GET` | `/api/v1/scans/latest` | Latest scan of each target | Signed-in user | None |
| `POST` | `/api/v1/scans/preview` | Preview scan | Signed-in user | None |
| `POST` | `/api/v1/scans/rescan` | Rescan assets | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/rescan/preview` | Rescan preview | Signed-in user | None |
| `GET` | `/api/v1/scans/rescan/schema` | Rescan vocabulary | Signed-in user | None |
| `GET` | `/api/v1/scans/stats` | Scan counts by status | Signed-in user | None |
| `GET` | `/api/v1/scans/trends` | Finding trends | Signed-in user | None |
| `GET` | [`/api/v1/scans/{id}`](../developers/api/get-scan.md) | One scan | Signed-in user | None |
| `DELETE` | `/api/v1/scans/{id}` | Delete a scan and its results | Signed-in user | Deletion |
| `GET` | `/api/v1/scans/{id}/activities` | Stages of a scan and their status | Signed-in user | None |
| `POST` | `/api/v1/scans/{id}/cancel` | Cancel a scan | Signed-in user | Scanning |
| `GET` | `/api/v1/scans/{id}/commands` | List scan commands | Signed-in user | None |
| `GET` | `/api/v1/scans/{id}/commands/{command_id}` | Get scan command | Signed-in user | None |
| `GET` | `/api/v1/scans/{id}/comparable` | Runs a scan can be compared with | Signed-in user | None |
| `POST` | `/api/v1/scans/{id}/pause` | Pause a scan | Signed-in user | Scanning |
| `POST` | `/api/v1/scans/{id}/resume` | Resume a paused scan | Signed-in user | Scanning |
| `GET` | `/api/v1/scans/{scan_id}/rechecks` | Scan rechecks | Signed-in user | None |

## schedules { #tag-schedules }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/schedules` | List schedules | Signed-in user | None |
| `POST` | `/api/v1/schedules` | Create schedule | Signed-in user | Scan setup |
| `PATCH` | `/api/v1/schedules/{id}` | Update schedule | Signed-in user | Scan setup |
| `DELETE` | `/api/v1/schedules/{id}` | Delete schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/pause` | Pause schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/resume` | Resume schedule | Signed-in user | Scan setup |
| `POST` | `/api/v1/schedules/{id}/run-now` | Run schedule now | Signed-in user | Scanning |

## secrets { #tag-secrets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/secrets/coverage` | Secret coverage | Signed-in user | None |
| `GET` | `/api/v1/secrets/facets` | Secret facets | Signed-in user | None |
| `POST` | [`/api/v1/secrets/search`](../developers/api/search-secrets.md) | Search secrets | Signed-in user | None |
| `POST` | `/api/v1/secrets/search/counts` | Secret search counts | Signed-in user | None |
| `POST` | `/api/v1/secrets/search/groups` | Secret groups | Signed-in user | None |
| `GET` | `/api/v1/secrets/{secret_id}` | Get secret | Signed-in user | None |

## software { #tag-software }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/software/coverage` | Software coverage | Signed-in user | None |
| `GET` | `/api/v1/software/facets` | Software facets | Signed-in user | None |
| `POST` | [`/api/v1/software/search`](../developers/api/search-software.md) | Search software CVEs inferred from versions | Signed-in user | None |
| `POST` | `/api/v1/software/search/counts` | Software CVE counts for several queries | Signed-in user | None |

## subdomains { #tag-subdomains }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/subdomains/correlation` | Subdomain correlation | Signed-in user | None |
| `GET` | `/api/v1/subdomains/correlation-graph` | Subdomain correlation graph | Signed-in user | None |
| `GET` | `/api/v1/subdomains/facets` | Facet values and counts for web assets | Signed-in user | None |
| `GET` | `/api/v1/subdomains/hosting` | Subdomain hosting | Signed-in user | None |
| `GET` | `/api/v1/subdomains/hygiene` | Web hygiene check results | Signed-in user | None |
| `GET` | `/api/v1/subdomains/insights` | Subdomain insights | Signed-in user | None |
| `GET` | `/api/v1/subdomains/posture` | Domain posture check results | Signed-in user | None |
| `POST` | [`/api/v1/subdomains/search`](../developers/api/search-web-assets.md) | Search web assets | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/counts` | Web asset counts for several queries | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/groups` | Web assets grouped by a field | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/leads` | Subdomain search leads | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/renders` | Subdomain search renders | Signed-in user | None |
| `POST` | `/api/v1/subdomains/search/tabs` | Subdomain search tabs | Signed-in user | None |
| `GET` | `/api/v1/subdomains/tech` | Technologies and their web asset counts | Signed-in user | None |
| `POST` | `/api/v1/subdomains/timeline` | Web assets across recent runs | Signed-in user | None |
| `POST` | `/api/v1/subdomains/timeline/renders` | Subdomain render timeline | Signed-in user | None |

## surface { #tag-surface }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/surface/delete` | Delete rows | Signed-in user | Deletion |
| `GET` | `/api/v1/surface/overview` | Surface overview | Signed-in user | None |
| `GET` | `/api/v1/surface/schemas` | Surface schemas | Signed-in user | None |

## tags { #tag-tags }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/tags` | Tags of a project | Signed-in user | None |
| `POST` | `/api/v1/tags` | Create tag | Signed-in user | Target editing |
| `PATCH` | `/api/v1/tags/{tag_id}` | Update tag | Signed-in user | Target editing |
| `DELETE` | `/api/v1/tags/{tag_id}` | Delete tag | Signed-in user | Deletion |

## targets { #tag-targets }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/targets` | Targets of a project | Signed-in user | None |
| `POST` | [`/api/v1/targets`](../developers/api/create-target.md) | Add a target | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/bulk` | Add targets | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/counts` | Get target counts | Signed-in user | None |
| `POST` | `/api/v1/targets/enrich/bulk` | Bulk enrich targets | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/estate` | Get project estate | Signed-in user | None |
| `PATCH` | `/api/v1/targets/estate/triage` | Triage estate | Signed-in user | Triage |
| `GET` | `/api/v1/targets/ids` | List matching target IDs | Signed-in user | None |
| `POST` | `/api/v1/targets/import/csv` | Import targets CSV | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/import/json` | Import targets JSON | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/organizations/bulk` | Bulk add organizations | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/search` | Search targets by value | Signed-in user | None |
| `GET` | `/api/v1/targets/stats` | Get target stats | Signed-in user | None |
| `POST` | `/api/v1/targets/tags/bulk` | Add tags to targets | Signed-in user | Target editing |
| `POST` | `/api/v1/targets/validate` | Validate target endpoint | Signed-in user | None |
| `POST` | `/api/v1/targets/validate/batch` | Validate target batch | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}` | One target | Signed-in user | None |
| `PATCH` | `/api/v1/targets/{target_id}` | Update a target | Signed-in user | Target editing |
| `DELETE` | `/api/v1/targets/{target_id}` | Remove a target and its scans | Signed-in user | Deletion |
| `POST` | `/api/v1/targets/{target_id}/assets` | Search target assets | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/bgp` | Get target BGP | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/bgp/refresh` | Refresh target BGP | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/detail` | One target with its WHOIS, DNS and BGP records | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/dns` | Get target DNS | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/dns/refresh` | Refresh target DNS | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/estate` | Get target estate | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/infostealer` | Get target infostealer | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/infostealer/refresh` | Refresh target infostealer | Signed-in user | Target editing |
| `GET` | `/api/v1/targets/{target_id}/programs` | Get target programs | Signed-in user | Bounty Hub |
| `GET` | `/api/v1/targets/{target_id}/relations` | Get target relations | Signed-in user | None |
| `GET` | `/api/v1/targets/{target_id}/seeds` | List target seeds | Signed-in user | None |
| `PUT` | `/api/v1/targets/{target_id}/seeds` | Write target seeds | Signed-in user | Target editing |
| `DELETE` | `/api/v1/targets/{target_id}/seeds/{seed_id}` | Delete target seed | Signed-in user | Deletion |
| `GET` | `/api/v1/targets/{target_id}/summary` | Counts and coverage of a target by dimension | Signed-in user | None |
| `POST` | `/api/v1/targets/{target_id}/whois/refresh` | Refresh target WHOIS | Signed-in user | Target editing |

## threat-intelligence { #tag-threat-intelligence }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `PUT` | `/api/v1/threat-intel/auto-sync` | Set auto sync | Administrator | None |
| `GET` | `/api/v1/threat-intel/changes` | Changes | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/finding/{vulnerability_id}` | Finding | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/signal/{kind}` | Signal findings | Signed-in user | None |
| `GET` | `/api/v1/threat-intel/status` | Status | Signed-in user | None |
| `POST` | `/api/v1/threat-intel/sync` | Sync | Administrator | None |

## toolbox { #tag-toolbox }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/toolbox/catalog` | Toolbox catalog | Signed-in user | None |
| `POST` | `/api/v1/toolbox/run` | Run tool | Signed-in user | Toolbox |
| `GET` | `/api/v1/toolbox/runs` | Toolbox runs | Signed-in user | None |
| `DELETE` | `/api/v1/toolbox/runs` | Clear toolbox runs | Signed-in user | None |
| `GET` | `/api/v1/toolbox/runs/{run_id}` | Toolbox run | Signed-in user | None |

## tripwires { #tag-tripwires }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/tripwires` | List tripwires | Signed-in user | None |
| `POST` | `/api/v1/tripwires` | Create tripwire | Signed-in user | Tripwire editing |
| `POST` | `/api/v1/tripwires/backtest` | Backtest tripwire | Signed-in user | None |
| `GET` | `/api/v1/tripwires/catalog` | Tripwire catalog | Signed-in user | None |
| `POST` | `/api/v1/tripwires/daily/preview` | Preview daily tripwire | Signed-in user | None |
| `POST` | `/api/v1/tripwires/preview` | Preview tripwire | Signed-in user | None |
| `GET` | `/api/v1/tripwires/runs/{run_id}` | Get run | Signed-in user | None |
| `PATCH` | `/api/v1/tripwires/{tripwire_id}` | Update tripwire | Signed-in user | Tripwire editing |
| `DELETE` | `/api/v1/tripwires/{tripwire_id}` | Delete tripwire | Signed-in user | Tripwire editing |
| `GET` | `/api/v1/tripwires/{tripwire_id}/runs` | List runs | Signed-in user | None |
| `GET` | `/api/v1/tripwires/{tripwire_id}/runs/counts` | Run counts | Signed-in user | None |

## two-factor { #tag-two-factor }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/auth/2fa/disable` | Disable two-factor authentication | Signed-in user | None |
| `POST` | `/api/v1/auth/2fa/login` | Log in with a two-factor code | None | None |
| `POST` | `/api/v1/auth/2fa/setup` | Start two-factor authentication setup | Signed-in user | None |
| `GET` | `/api/v1/auth/2fa/status` | Two-factor authentication status | Signed-in user | None |
| `POST` | `/api/v1/auth/2fa/verify` | Enable two-factor authentication | Signed-in user | None |

## untagged { #tag-untagged }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/` | Root | None | None |

## users { #tag-users }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/users` | List users | Administrator | None |
| `POST` | `/api/v1/users` | Create user | Administrator | None |
| `PATCH` | `/api/v1/users/{user_id}` | Update user | Administrator | None |
| `DELETE` | `/api/v1/users/{user_id}` | Delete user | Administrator | None |
| `PUT` | `/api/v1/users/{user_id}/projects` | Set user projects | Administrator | None |
| `GET` | `/api/v1/users/{user_id}/summary` | Get user summary | Signed-in user | None |

## viewdns { #tag-viewdns }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/tools/viewdns/cached-counts` | Cached counts | Signed-in user | None |
| `GET` | `/api/v1/tools/viewdns/reverse-ip/{host}` | Reverse IP | Signed-in user | Toolbox for a live lookup (`cached_only` false) |
| `GET` | `/api/v1/tools/viewdns/reverse-ns/{nameserver}` | Reverse NS | Signed-in user | Toolbox for a live lookup (`cached_only` false) |
| `GET` | `/api/v1/tools/viewdns/reverse-whois` | Reverse WHOIS | Signed-in user | Toolbox for a live lookup (`cached_only` false) |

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
| `POST` | `/api/v1/vulnerabilities/search/leads` | Vulnerability leads | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/search/tabs` | Vulnerability tabs | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/timeline` | Finding timeline | Signed-in user | None |
| `POST` | `/api/v1/vulnerabilities/triage/bulk` | Set the triage state of several findings | Signed-in user | Triage |
| `PATCH` | `/api/v1/vulnerabilities/triage/{fingerprint}` | Set the triage state of a finding | Signed-in user | Triage |
| `GET` | `/api/v1/vulnerabilities/{vulnerability_id}` | One finding with its request and response | Signed-in user | None |

## vulnerability-templates { #tag-vulnerability-templates }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `POST` | `/api/v1/vuln-templates/search` | Search templates | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/seen` | Templates seen | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/selection` | Preview selection | Signed-in user | None |
| `GET` | `/api/v1/vuln-templates/stats` | Library stats | Signed-in user | None |
| `POST` | `/api/v1/vuln-templates/sync` | Sync library | Administrator | None |
| `POST` | `/api/v1/vuln-templates/upload` | Upload templates | Administrator | None |
| `PATCH` | `/api/v1/vuln-templates/{template_id}` | Update template | Administrator | None |
| `DELETE` | `/api/v1/vuln-templates/{template_id}` | Delete template | Administrator | None |
| `GET` | `/api/v1/vuln-templates/{template_id}/source` | Read source | Signed-in user | None |
| `PUT` | `/api/v1/vuln-templates/{template_id}/source` | Write source | Administrator | None |

## whats-new { #tag-whats-new }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/whats-new` | What's new in a project | Signed-in user | None |
| `POST` | `/api/v1/whats-new/seen` | Mark what's new as seen | Signed-in user | None |
| `GET` | `/api/v1/whats-new/unseen` | Count of unseen events in a project | Signed-in user | None |
| `GET` | `/api/v1/whats-new/visual` | Visual changes in a project | Signed-in user | None |

## whois { #tag-whois }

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

## wordlists { #tag-wordlists }

| Method | Path | Summary | Access | Feature |
|---|---|---|---|---|
| `GET` | `/api/v1/wordlists` | List wordlists | Signed-in user | None |
| `POST` | `/api/v1/wordlists` | Upload wordlists | Administrator | None |
| `DELETE` | `/api/v1/wordlists/{wordlist_id}` | Delete wordlist | Administrator | None |
| `GET` | `/api/v1/wordlists/{wordlist_id}/preview` | Preview wordlist | Signed-in user | None |

