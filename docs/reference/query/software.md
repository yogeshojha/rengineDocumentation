---
title: Software
description: "The Software dimension holds software CVEs. This page lists every field and flag used to search and sort them, with example queries."
sources:
  - shared/definitions/asset_query.py
  - shared/services/software_match.py
  - shared/services/surface_query/software.py
  - frontend/src/lib/components/scans/results/software-table.svelte
revised: 2026-12-07
generated: scripts/gen_query.py
layout: reference
nav_order: 5
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_query.py` and it reads `data/query-schema.json`, `data/openapi.json` and `data/mcp-dimensions.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

A dimension is one type of result in reNgine. Each row in the Software dimension is one software CVE: one published CVE inferred for one software name and version on one asset in one scan (a software_cves row). The rows can be searched in the query bar of the table and in the HTTP API with `POST /api/v1/software/search`. [Query language](index.md) has the query rules that apply to every dimension.

## About this dimension

This table shows what a row is, which stages add rows, and where the dimension is searched.

| Property | Value |
|---|---|
| One row is | One software CVE: one published CVE inferred for one software name and version on one asset in one scan (a software_cves row). |
| Singular and plural | software CVE, software CVEs |
| Identified by | <code>fingerprint = md5(host or ip&#124;port&#124;vendor&#124;product&#124;version&#124;cve)</code> |
| Stages that add rows | [`http_probe`](../stages/http_probe.md), [`passive_ports`](../stages/passive_ports.md), [`port_scan`](../stages/port_scan.md) |
| Stages that cover it | [`http_probe`](../stages/http_probe.md), [`port_scan`](../stages/port_scan.md) |
| Free-text fields | `cve`, `software`, `host` |
| Flag prefixes | `is:`, `has:` |
| Search API | `POST /api/v1/software/search` |
| Query bar placeholder | `severity:critical and is:stated`{ .rn-q } |

Coverage records whether reNgine looked for this type of result on a target. A dimension is covered for a target when a covering stage succeeded in a run, or when a run added rows to it. When a dimension is not covered, reNgine shows **Not scanned**, which is different from zero rows.

## Fields

A field is a searchable property of a row, written as `field:value`. An alias is another name for a field and works the same way. Each field links to its operators, its values and an example.

| Field | Aliases | Type | Group | Description |
|---|---|---|---|---|
| [`cve`](#f-cve) |  | string | Vulnerability | Published identifier of the weakness. |
| [`software`](#f-software) | `name` | string | Software | Name of the software as the scan read it. |
| [`product`](#f-product) |  | string | Software | Product as NVD files it. |
| [`vendor`](#f-vendor) |  | string | Software | Vendor as NVD files it. |
| [`version`](#f-version) |  | string | Software | Version the asset reported. |
| [`source`](#f-source) |  | enum | Software | Source of the reported version. |
| [`severity`](#f-severity) |  | enum | Vulnerability | Severity NVD scored the CVE at. |
| [`cvss`](#f-cvss) |  | number | Vulnerability | CVSS base score. |
| [`epss`](#f-epss) |  | number | Vulnerability | Probability of exploitation in the next 30 days. |
| [`rank`](#f-rank) |  | number | Vulnerability | Exploitation rank built from the intelligence signals. |
| [`confidence`](#f-confidence) |  | enum | Confidence | Verification level of the match. |
| [`caveat`](#f-caveat) |  | enum | Confidence | A part of the match that is not verified. |
| [`evidence`](#f-evidence) |  | enum | Confidence | Inferred from the version alone, or cross-checked against a check at the same host. |
| [`target`](#f-target) |  | string | Asset | Target the asset belongs to. |
| [`host`](#f-host) |  | string | Asset | Hostname running the software. |
| [`ip`](#f-ip) |  | ip | Asset | Address running the software. |
| [`port`](#f-port) |  | number | Asset | Port the software answers on. |
| [`seen`](#f-seen) | `discovered`, `age` | date | Asset | When the CVE was inferred. |
| [`is`](#f-is) | `has` | flag | Flags | Property of the match. |

## Flags

A flag is a yes-or-no property of a row. It is written with `is:` or `has:`, for example `is:new`{ .rn-q }.

| Flag | Description |
|---|---|
| [`is:new`](#is-new) | Not inferred by an earlier scan of this target |
| [`is:kev`](#is-kev) | Listed in CISA KEV |
| [`is:ransomware`](#is-ransomware) | Listed in CISA ransomware campaigns |
| [`is:overdue`](#is-overdue) | Past the CISA remediation deadline |
| [`is:likely`](#is-likely) | EPSS 8.8% or above |
| [`is:firm`](#is-firm) | Every part of the match is verified |
| [`is:conditional`](#is-conditional) | NVD names a further component not identified on the asset |
| [`is:backport`](#is-backport) | A distribution build. Fixes may land without a version change |
| [`is:fingerprinted`](#is-fingerprinted) | Version read from the page body |
| [`is:stated`](#is-stated) | Version stated in a server header |
| [`is:web`](#is-web) | Inferred from a web asset |
| [`is:service`](#is-service) | Inferred from a service banner |
| [`is:cross-checked`](#is-cross-checked) | A check at the same host names the same CVE |
| [`is:fixable`](#is-fixable) | A newer release on the same target is not affected |

## Group keys

reNgine defines these group keys for software CVEs. The table for this dimension has no group menu, and the HTTP API has no `groups` operation for it.

| Key | Label | Groups |
|---|---|---|
| `target` | Target | Rows belonging to the same target |
| `cve` | CVE | Every asset affected by one published CVE |
| `product` | Product | Everything running the same software |
| `version` | Version | Everything running the same release |
| `host` | Web asset | Everything inferred on one hostname |
| `severity` | Severity | Matches of the same severity |
| `confidence` | Confidence | Matches with the same amount verified |
| `evidence` | Evidence | Matches with the same evidence |

## Sort

This table lists the sort keys and the default order.

| Property | Value |
|---|---|
| Sort keys | `rank`, `cvss`, `epss`, `cve`, `software`, `host`, `seen` |
| API default | `None` |
| Interface default | `rank` |
| Tie-break | Cve, id. |

## Columns

The table always starts with its leading columns. The optional columns can be shown or hidden. An export of this dimension has the export columns.

| Set | Columns |
|---|---|
| Leading columns | **CVE**, **Software** |
| Optional columns | **Asset**, **Severity**, **Exploitation**, **Evidence**, **Confidence**, **Seen** |
| Shown by default | **Asset**, **Severity**, **Exploitation**, **Evidence**, **Confidence** |
| Export columns | `cve`, `name`, `version`, `product`, `vendor`, `cpe`, `severity`, `cvss_score`, `epss_score`, `is_kev`, `exploit_score`, `evidence`, `confidence`, `caveats`, `version_source`, `host`, `ip`, `port`, `url` |

## Examples

These queries are examples for this dimension.

### Priority

| Query | Finds |
|---|---|
| `is:kev`{ .rn-q } | Software carrying a CVE with confirmed exploitation |
| `is:kev and is:firm`{ .rn-q } | Confirmed exploited and fully verified |
| `severity:critical and is:stated`{ .rn-q } | Critical CVEs where the server stated its own version |
| `epss>=0.5`{ .rn-q } | EPSS probability of 0.5 or above |
| `is:kev and is:fixable`{ .rn-q } | Known exploited CVEs with an unaffected release on the same target |

### Change

| Query | Finds |
|---|---|
| `is:new`{ .rn-q } | Matches absent from every earlier scan of this target |
| `is:new and severity:[critical,high]`{ .rn-q } | Severe matches absent from every earlier scan |

### Software

| Query | Finds |
|---|---|
| `software:nginx`{ .rn-q } | Everything running nginx |
| `product:http_server and cvss>=9`{ .rn-q } | Apache builds carrying a critically scored CVE |
| `software:wordpress and is:new`{ .rn-q } | WordPress matches absent from every earlier scan |

### Confidence

| Query | Finds |
|---|---|
| `confidence:high`{ .rn-q } | Matches with no unverified part |
| `caveat:backport`{ .rn-q } | Distribution builds that may patch without a version change |
| `not caveat:conditional`{ .rn-q } | Matches NVD does not tie to a further component |
| `evidence:cross-checked`{ .rn-q } | Matches that a check at the same host also names |

## Field reference

This section lists the type, the operators, the values, an example and the matching rules of each field.

### cve { #f-cve }

Published identifier of the weakness.

Type
:   `string`

Group
:   Vulnerability

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `cve:CVE-2021-23017`{ .rn-q }

Free text
:   Yes. A bare word searches this field

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### software { #f-software }

Name of the software as the scan read it.

Type
:   `string`

Group
:   Software

Aliases
:   `name`

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `software:nginx`{ .rn-q }

Free text
:   Yes. A bare word searches this field

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### product { #f-product }

Product as NVD files it.

Type
:   `string`

Group
:   Software

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `product:http_server`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### vendor { #f-vendor }

Vendor as NVD files it.

Type
:   `string`

Group
:   Software

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `vendor:apache`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### version { #f-version }

Version the asset reported.

Type
:   `string`

Group
:   Software

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `version:2.4.52`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### source { #f-source }

Source of the reported version.

Type
:   `enum`

Group
:   Software

Operators
:   `:` `=` `!=`

Values
:   `banner`, `fingerprint`

Example
:   `source:banner`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case.

### severity { #f-severity }

Severity NVD scored the CVE at.

Type
:   `enum`

Group
:   Vulnerability

Operators
:   `:` `=` `!=`

Values
:   `critical`, `high`, `medium`, `low`, `info`, `unknown`

Example
:   `severity:critical`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case.

### cvss { #f-cvss }

CVSS base score.

Type
:   `number`

Group
:   Vulnerability

Operators
:   `:` `=` `!=` `>` `>=` `<` `<=`

Example
:   `cvss>=9`{ .rn-q }

Matching
:   `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare. Decimal value.

### epss { #f-epss }

Probability of exploitation in the next 30 days.

Type
:   `number`

Group
:   Vulnerability

Operators
:   `:` `=` `!=` `>` `>=` `<` `<=`

Example
:   `epss>=0.5`{ .rn-q }

Matching
:   `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare. Decimal value.

### rank { #f-rank }

Exploitation rank built from the intelligence signals.

Type
:   `number`

Group
:   Vulnerability

Operators
:   `:` `=` `!=` `>` `>=` `<` `<=`

Example
:   `rank>=40`{ .rn-q }

Matching
:   `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare.

### confidence { #f-confidence }

Verification level of the match.

Type
:   `enum`

Group
:   Confidence

Operators
:   `:` `=` `!=`

Values
:   `high`, `medium`, `low`

Example
:   `confidence:high`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case.

### caveat { #f-caveat }

A part of the match that is not verified.

Type
:   `enum`

Group
:   Confidence

Operators
:   `:` `=` `!=`

Values
:   `backport`, `conditional`, `fingerprint`, `coarse`

Example
:   `caveat:backport`{ .rn-q }

Matching
:   `:` and `=` behave the same and match the whole value, in any case.

### evidence { #f-evidence }

Inferred from the version alone, or cross-checked against a check at the same host.

Type
:   `enum`

Group
:   Confidence

Operators
:   `:` `=` `!=`

Values
:   `inferred`, `cross-checked`

Example
:   `evidence:cross-checked`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case.

### target { #f-target }

Target the asset belongs to.

Type
:   `string`

Group
:   Asset

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `target:example.com`{ .rn-q }

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### host { #f-host }

Hostname running the software.

Type
:   `string`

Group
:   Asset

Operators
:   `:` `=` `!=` `~` `!~`

Example
:   `host:www.example.com`{ .rn-q }

Free text
:   Yes. A bare word searches this field

Matching
:   `:` contains the value and `=` equals it, both in any case. `~` and `!~` take a regular expression, in any case.

### ip { #f-ip }

Address running the software.

Type
:   `ip`

Group
:   Asset

Operators
:   `:` `=` `!=`

Example
:   `ip:203.0.113.10`{ .rn-q }

Matching
:   A CIDR range matches the addresses inside it. A full IPv4 address, or any value after `=`, matches exactly. Any other value matches as a substring.

### port { #f-port }

Port the software answers on.

Type
:   `number`

Group
:   Asset

Operators
:   `:` `=` `!=` `>` `>=` `<` `<=`

Example
:   `port:443`{ .rn-q }

Matching
:   `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare.

### seen { #f-seen }

When the CVE was inferred.

Type
:   `date`

Group
:   Asset

Aliases
:   `discovered`, `age`

Operators
:   `:` `=` `!=` `>` `>=` `<` `<=`

Example
:   `seen:<24h`{ .rn-q }

Matching
:   A calendar date or a relative age. See [Dates](index.md#dates). A relative age counts back from now.

### is { #f-is }

Property of the match.

Type
:   `flag`

Group
:   Flags

Aliases
:   `has`

Operators
:   `:`

Values
:   [`new`](#is-new), [`kev`](#is-kev), [`ransomware`](#is-ransomware), [`overdue`](#is-overdue), [`likely`](#is-likely), [`firm`](#is-firm), [`conditional`](#is-conditional), [`backport`](#is-backport), [`fingerprinted`](#is-fingerprinted), [`stated`](#is-stated), [`web`](#is-web), [`service`](#is-service), [`cross-checked`](#is-cross-checked), [`fixable`](#is-fixable)

Example
:   `is:kev`{ .rn-q }

Matching
:   One or more flag names. A list matches any of them. An unknown name is an error.

## Flag reference

This section describes each flag and the rule a row must meet to match it.

### is:new { #is-new }

Not inferred by an earlier scan of this target.

Written as
:   `is:new`, `has:new`

Matches when
:   An earlier scan of the target recorded at least one software CVE, and none had this fingerprint.

### is:kev { #is-kev }

Listed in CISA KEV.

Written as
:   `is:kev`, `has:kev`

Matches when
:   Is_kev is true.

### is:ransomware { #is-ransomware }

Listed in CISA ransomware campaigns.

Written as
:   `is:ransomware`, `has:ransomware`

Matches when
:   Kev_ransomware is true.

### is:overdue { #is-overdue }

Past the CISA remediation deadline.

Written as
:   `is:overdue`, `has:overdue`

Matches when
:   Kev_due_date is before today.

### is:likely { #is-likely }

EPSS 8.8% or above.

Written as
:   `is:likely`, `has:likely`

Matches when
:   EPSS at or above 0.088.

### is:firm { #is-firm }

Every part of the match is verified.

Written as
:   `is:firm`, `has:firm`

Matches when
:   Confidence is high.

### is:conditional { #is-conditional }

NVD names a further component not identified on the asset.

Written as
:   `is:conditional`, `has:conditional`

Matches when
:   Caveats include conditional.

### is:backport { #is-backport }

A distribution build. Fixes may land without a version change.

Written as
:   `is:backport`, `has:backport`

Matches when
:   Caveats include backport.

### is:fingerprinted { #is-fingerprinted }

Version read from the page body.

Written as
:   `is:fingerprinted`, `has:fingerprinted`

Matches when
:   Version_source is fingerprint.

### is:stated { #is-stated }

Version stated in a server header.

Written as
:   `is:stated`, `has:stated`

Matches when
:   Version_source is banner.

### is:web { #is-web }

Inferred from a web asset.

Written as
:   `is:web`, `has:web`

Matches when
:   Bound to an HTTP asset.

### is:service { #is-service }

Inferred from a service banner.

Written as
:   `is:service`, `has:service`

Matches when
:   Bound to a port.

### is:cross-checked { #is-cross-checked }

A check at the same host names the same CVE.

Written as
:   `is:cross-checked`, `has:cross-checked`

Matches when
:   Evidence is cross-checked.

### is:fixable { #is-fixable }

A newer release on the same target is not affected.

Written as
:   `is:fixable`, `has:fixable`

Matches when
:   Fixed_in is set.

