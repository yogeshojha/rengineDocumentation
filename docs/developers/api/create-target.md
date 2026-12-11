---
title: Add a target
description: POST /api/v1/targets adds a domain, IP address, CIDR range, URL or ASN to a project. reNgine cleans up the value, works out its type and queues its WHOIS, DNS or BGP lookups.
layout: pane
endpoint: POST /api/v1/targets
sources:
  - api/app/api/v1/targets.py
  - api/app/services/target.py
  - api/app/api/v1/projects.py
  - shared/models/target.py
  - shared/models/target_seed.py
  - shared/services/target_seeds.py
  - shared/utils/validation.py
  - shared/enums/target.py
  - shared/enums/task_status.py
  - shared/definitions/constants.py
revised: 2026-12-06
---

`POST /api/v1/targets` adds one target to a project. The Targets page accepts the same values, as [Projects and targets](../../pentesters/targets.md) shows. A launch with `target_values` also creates the targets that do not exist yet.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add a target

1. Get the project slug from `GET /api/v1/projects`. It lists the active projects with their `id` and `slug`. The slug is the short name of the project in URLs, and the target operations take it. <span class="rn-ref" data-tab="curl" data-mark="projects">Shown in the pane</span>
2. Optional. Send `{"target_value": "..."}` to `POST /api/v1/targets/validate`. It checks the value and saves nothing. It returns `valid`, the `target_type`, the cleaned-up `target_value` and an `error`.
3. Send `project_slug` and `target_value` to `POST /api/v1/targets`. The response is 201 with the new target. <span class="rn-ref" data-tab="curl" data-mark="create">Shown in the pane</span>
4. Send the `id` of the target in `target_ids` to [Start a scan](start-scan.md).

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_slug` | body | string | Yes | | The slug of the project |
| `target_value` | body | string, at most 500 characters | Yes | | A domain, IP address, CIDR range, URL or ASN |
| `display_name` | body | string or null, at most 200 characters | No | `null` | The display name of the target |
| `organization_names` | body | array of strings, at most 50 | No | `[]` | The organizations to add the target to. If a name does not exist in the project, reNgine creates it. |
| `tag_names` | body | array of strings, at most 50 | No | `[]` | The tags to add to the target. If a name does not exist in the project, reNgine creates it. |
| `seeds` | body | array of strings, at most 5,000 | No | `[]` | Seed assets. These are host names, addresses or URLs that reNgine saves with the target. Every scan of the target starts from them. |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Create a target</b><span>acme project</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="projects">request · projects</div>

```bash
curl -b jar "$RENGINE/api/v1/projects"
```

<div class="rn-pane-label" data-mark="create">request · create</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/targets" \
  -H "Content-Type: application/json" \
  -d '{"project_slug": "acme",
       "target_value": "example.com",
       "organization_names": ["Acme"],
       "seeds": ["api.example.com"]}'
```

<div class="rn-pane-label">response · 201</div>

```json
{
  "id": "2d7c9e14-5a3b-4f86-b1c0-8e9f7a6d5c4b",
  "target_value": "example.com",
  "target_type": "domain",
  "display_name": null,
  "project_id": "9b2f6d4e-1c3a-4f5b-8e7d-0a1b2c3d4e5f",
  "created_at": "2026-10-03T10:20:31.204518Z",
  "updated_at": "2026-10-03T10:20:31.204518Z",
  "created_by": "4c1e8a2b-7d3f-4b6a-9e05-2f8c1d7a6b3e",
  "whois_status": "pending",
  "whois_error": null,
  "whois_record_id": null,
  "whois": null,
  "bgp_status": "pending",
  "bgp": null,
  "dns_status": "pending",
  "dns_error": null,
  "dns_lookup_id": null,
  "dns": null,
  "infostealer_status": "pending",
  "infostealer_error": null,
  "organizations": [
    { "id": "71a0c3e5-2b4d-4e6f-8a9b-0c1d2e3f4a5b", "name": "Acme", "slug": "acme" }
  ],
  "tags": [],
  "seed_scans": true,
  "new_checks": false,
  "seed_count": 1
}
```
///

/// tab | Python
<div class="rn-pane-label">request</div>

```python
# client: httpx.Client signed in, see Authentication
r = client.post("/targets", json={
    "project_slug": "acme",
    "target_value": "example.com",
    "organization_names": ["Acme"],
    "seeds": ["api.example.com"],
})
r.raise_for_status()
target = r.json()
print(target["id"], target["target_type"])
```

<div class="rn-pane-label">response · 201</div>

```text
2d7c9e14-5a3b-4f86-b1c0-8e9f7a6d5c4b domain
```
///

</div>
</div>

## Target values

The request has no type field. reNgine works out the type from the form of the value. It tries these types in order and takes the first one that matches: CIDR range, IP address, URL, ASN, domain. [Projects and targets](../../pentesters/targets.md#target-types) describes what a scan does with each type. The table shows an example of each type and how reNgine saves it.

| `target_type` | Example | Stored as |
|---|---|---|
| `ip_range` | `203.0.113.0/24` | `203.0.113.0/24` |
| `ip` | `198.51.100.7` | `198.51.100.7` |
| `url` | `https://Example.com/login/` | `https://example.com/login/` |
| `asn` | `AS64500` | `as64500` |
| `domain` | `*.Example.COM.` | `example.com` |

reNgine also cleans up the value. It trims whitespace and removes a `*.` at the start. For values without a scheme, it removes a `/` and a `.` at the end. It makes the value lower case. For a URL, it keeps the path and makes the host lower case. A project has one target for each cleaned-up value, so `Example.COM` and `example.com` are the same target.

reNgine refuses the values in this table. `POST /api/v1/targets` answers them with status 400 and the `detail` shown.

| Value | `detail` |
|---|---|
| A value that reNgine does not recognise | `Unrecognised target "{value}". Enter a domain, IP address, CIDR range, URL or ASN.` reNgine cuts the value in the message at 120 characters. |
| A loopback, link-local, multicast or reserved address or range | `{value} is out of scope. Loopback, link-local, multicast and reserved address space are not scanned.` |
| A range with prefix length 0 | `{value} covers every address. Enter a narrower range.` |
| An AS number outside 1 to 4294967295 | `{value} is out of range. An AS number runs from 1 to 4294967295.` |

## Seed assets

A seed asset is one host name, IP address or URL that reNgine saves with the target. [Start scans from known assets](../../pentesters/targets.md#seed-assets) describes them. Scans start from the seed assets while `seed_scans` is `true`.

| Target type | Accepted seed assets |
|---|---|
| `domain` | Host names and URLs under the domain |
| `url` | Host names and URLs on the host of the URL |
| `ip` | That address |
| `ip_range` | Addresses inside the range |
| `asn` | Addresses that are not loopback, link-local, multicast or reserved |

A seed line can have at most 2,000 characters. When you create a target, reNgine drops the lines that the target does not accept. `seed_count` tells you how many seed assets it saved. To add seed assets to an existing target, send `PUT /api/v1/targets/{target_id}/seeds` with `{"values": [...], "replace": false}`. It returns `total`, `added`, `removed` and a `rejected` list with a `reason` for each line it refused. A target can have at most 5,000 seed assets.

## Response

The response is 201 with a `TargetRead`. The scan and result operations take its `id`.

| Field | Type | Description |
|---|---|---|
| `id` | UUID | The identifier of the target |
| `target_value` | string | The cleaned-up value |
| `target_type` | string | `domain`, `ip`, `ip_range`, `asn` or `url` |
| `display_name` | string or null | The display name |
| `project_id` | UUID | The project of the target |
| `created_at`, `updated_at` | date-time | When the target was created and last changed |
| `created_by` | UUID | The user who created the target |
| `whois_status`, `dns_status`, `bgp_status`, `infostealer_status` | string | The state of each lookup: `pending`, `querying`, `success`, `failed`, `skipped` or `not_applicable` |
| `whois`, `dns`, `bgp` | object or null | A summary of each lookup, when it is available |
| `whois_error`, `dns_error`, `infostealer_error` | string or null | The error of the lookup |
| `organizations` | array | `id`, `name` and `slug` of each organization |
| `tags` | array | `id`, `name`, `slug` and `color` of each tag |
| `seed_scans` | boolean | `true` when scans start from the seed assets. Default `true`. |
| `new_checks` | boolean | [Monitor against new checks](../../pentesters/run-a-scan.md#monitor-against-new-checks). Default `false`. |
| `seed_count` | integer or null | The number of saved seed assets |

When you create a target, reNgine queues a WHOIS lookup for it. For `domain` and `url` targets, it also queues a DNS lookup. For `ip`, `ip_range` and `asn` targets, it queues a BGP lookup. It queues an infostealer lookup for every target, and the worker sets `infostealer_status` to `not_applicable` when the target has no domain. The infostealer lookup asks Hudson Rock for infected devices that had a login on the target. See [Infostealer infections](../../pentesters/infostealers.md). The `*_status` fields start at `pending`.

## Related operations

| Operation | Use |
|---|---|
| `POST /api/v1/targets/bulk` | Adds up to 1,000 values in `targets` with one `project_slug`, `organization_names`, `tag_names` and `seeds`. Each new target keeps the seed lines that are inside its own scope. Returns 201 with `total`, `imported`, `failed`, `skipped_duplicates` and one result for each value. |
| `POST /api/v1/targets/validate/batch` | Checks up to 500 `values`. If you send `project_slug`, each valid result has the `target_id` of the existing target, when there is one. |
| `POST /api/v1/targets/import/csv` | Imports a CSV file of at most 10 MB and 500 targets, with `project_slug` in the query. [File formats](../../pentesters/targets.md#import-formats) describes the columns. |
| `GET /api/v1/targets` | Lists the targets of a project. You can filter by `project_slug`, `search`, `organization_ids`, `tag_ids`, `target_type` or `signal`, and page with `page` and `size`. |
| `GET`, `PATCH`, `DELETE /api/v1/targets/{target_id}` | Read, change or delete one target |

A bulk request returns 201 even when reNgine refuses some values. A refused value has `success: false` and an `error`, such as `Target value is longer than 500 characters` or one of the messages above. A value that already exists in the project also has `duplicate: true` and its `target_id`.

## Errors

| Status | `detail` | What to do |
|---|---|---|
| 400 | One of the messages in [Target values](#target-values) | Send a value that reNgine accepts. |
| 403 | `Target editing is not granted to this account.` | An administrator grants **Target editing** in the **Access** dialog. See [Features](../../pentesters/users.md#features). `POST /api/v1/targets/bulk`, `/import/json` and `/import/csv` need the same feature. |
| 404 | `Project not found.` | Send the `slug` from `GET /api/v1/projects`. |
| 409 | `Target exists in this project.` | Use the existing target. To get its id, call `POST /api/v1/targets/validate/batch` with `project_slug`. |
| 422 | Validation list, for example `loc` `["body", "target_value"]` for a value longer than 500 characters | Send `project_slug` and `target_value` within their limits. See [Validation errors](errors.md#validation-errors). |

## Where to go next

- [Start a scan](start-scan.md): starts a scan on targets.
- [Search web assets](search-web-assets.md): the web assets a run found.
- [Errors, limits and counts](errors.md): the validation list and the body size limits behind the 422 and 413 responses.
