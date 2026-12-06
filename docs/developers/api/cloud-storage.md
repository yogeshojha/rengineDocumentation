---
title: Cloud storage buckets
description: GET /api/v1/cloud-storage returns the storage buckets that a run found and the access each one allows. PATCH /api/v1/cloud-storage/triage saves a review state for each target.
layout: pane
endpoint: GET /api/v1/cloud-storage
sources:
  - api/app/api/v1/cloud_storage.py
  - api/app/services/cloud_storage.py
  - api/app/services/target_scope.py
  - shared/models/cloud_storage.py
  - shared/definitions/cloud_storage.py
  - stages/cloud_storage/stage.py
  - api/app/api/result_gates.py
  - shared/definitions/features.py
revised: 2026-12-06
---
The `cloud_storage` stage looks on six providers for buckets with a name based on a target, then checks without credentials what access each bucket allows. reNgine saves the review state for each target and applies it to later runs. [Cloud storage](../../reference/stages/cloud_storage.md) describes the stage.

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Read the buckets of a run

The six providers are AWS S3, Google Cloud Storage, Azure Blob, Firebase, DigitalOcean Spaces and Cloudflare R2. The stage runs on domain and URL targets, after discovery and the HTTP probe. [Cloud storage buckets](../../pentesters/cloud-storage.md#settings) shows how to turn it on.

1. **Read one run.** `GET /api/v1/cloud-storage` with `project_id` and `scan_id` returns a `CloudBucketSummary`. It has the buckets of that run, with counts for each access and each provider. <span class="rn-ref" data-tab="curl" data-mark="scan">Shown in the pane</span>
2. **Or read a target.** `GET /api/v1/cloud-storage/target/{target_id}` returns the summary of one run. reNgine picks the newest finished census run of the target in which the stage ended `success` or `partial`. When the target has no such run, `covered` is `false` and the rows are empty. <span class="rn-ref" data-tab="curl" data-mark="target">Shown in the pane</span>
3. **Check `covered`.** `true` means the stage ran, or the run has rows. In that case an empty `rows` means no bucket answered. `false` means the run did not check cloud storage. <span class="rn-ref" data-tab="curl" data-mark="response">Shown in the pane</span>
4. **Record the review.** `PATCH /api/v1/cloud-storage/triage` sets the `state` of up to 500 buckets of one target to `open`, `confirmed` or `ignored`. reNgine saves the state for the target, provider and name, so the same bucket has this state in every later run. <span class="rn-ref" data-tab="curl" data-mark="triage">Shown in the pane</span>

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `project_id` | query | UUID | Yes | | The project, on every route |
| `scan_id` | query | UUID | `GET /cloud-storage` | | The run to read |
| `target_id` | path | UUID | `GET /cloud-storage/target/{target_id}` | | The target. reNgine reads its newest run that checked cloud storage. |
| `target_id` | body | UUID | `PATCH /cloud-storage/triage` | | The target that the buckets belong to |
| `buckets` | body | array of `[provider, name]` pairs, 1 to 500 | `PATCH` | | The buckets to set. reNgine trims both parts and makes them lower case. It drops a pair that has an empty part. |
| `state` | body | `open`, `confirmed` or `ignored` | `PATCH` | | The review state to set on every pair |

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Cloud storage</b><span>example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="scan">request · one run</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/cloud-storage?project_id=$PROJECT&scan_id=$SCAN"
```

<div class="rn-pane-label" data-mark="target">request · newest covering run of a target</div>

```bash
curl -b jar \
  "$RENGINE/api/v1/cloud-storage/target/$TARGET?project_id=$PROJECT"
```

<div class="rn-pane-label" data-mark="response">response · 200</div>

```json
{
  "covered": true,
  "scan_id": "6f1d…",
  "target_id": "a7c3…",
  "observed_at": "2026-11-03T09:14:52Z",
  "candidates": 412,
  "rows": [
    {
      "id": "3d9e…",
      "scan_id": "6f1d…",
      "target_id": "a7c3…",
      "name": "example-backups",
      "provider": "aws_s3",
      "url": "https://example-backups.s3.amazonaws.com/",
      "source": "guessed",
      "access": "listable",
      "region": "us-east-1",
      "object_count": 1380,
      "size": 7340032000,
      "first_seen": "2026-10-06T09:12:30Z",
      "discovered_at": "2026-11-03T09:14:52Z",
      "state": "open"
    },
    {
      "name": "static.example.com",
      "provider": "gcs",
      "url": "https://storage.googleapis.com/static.example.com/",
      "source": "hostname",
      "access": "protected",
      "state": "ignored",
      …
    }
  ],
  "access_counts": { "listable": 1, "readable": 0, "protected": 6, "missing": 0 },
  "provider_counts": { "aws_s3": 4, "gcs": 2, "azure_blob": 1, "firebase_rtdb": 0, "do_spaces": 0, "r2": 0 },
  "open_count": 1,
  "total": 7
}
```

<div class="rn-pane-label" data-mark="triage">request · triage</div>

```bash
curl -b jar -X PATCH "$RENGINE/api/v1/cloud-storage/triage?project_id=$PROJECT" \
  -H "Content-Type: application/json" \
  -d '{"target_id": "'"$TARGET"'",
       "buckets": [["aws_s3", "example-backups"]],
       "state": "confirmed"}'
```

<div class="rn-pane-label">response · 200</div>

```json
{ "updated": 1 }
```
///

/// tab | Python
<div class="rn-pane-label">confirm every open bucket of a target</div>

```python
# client: httpx.Client signed in, see Authentication
params = {"project_id": PROJECT}
summary = client.get(f"/cloud-storage/target/{TARGET}", params=params).json()

if not summary["covered"]:
    raise SystemExit("no run of this target checked cloud storage")

open_buckets = [
    [row["provider"], row["name"]]
    for row in summary["rows"]
    if row["access"] in ("listable", "readable") and row["state"] == "open"
]
print(summary["open_count"], "open of", summary["total"])

for start in range(0, len(open_buckets), 500):
    r = client.patch("/cloud-storage/triage", params=params, json={
        "target_id": TARGET,
        "buckets": open_buckets[start:start + 500],
        "state": "confirmed",
    })
    r.raise_for_status()
```
///

</div>
</div>

## Response

Both read routes return a `CloudBucketSummary` with these fields.

| Field | Type | Description |
|---|---|---|
| `covered` | boolean | `true` when the stage ended `success` or `partial` in the run, or the run has bucket rows |
| `scan_id` | UUID or null | The run that was read. On the target route, this is the run reNgine picked. |
| `target_id` | UUID or null | The target of the rows |
| `observed_at` | date-time or null | The newest `discovered_at` among the rows |
| `candidates` | integer or null | The number of names the stage checked in the run, taken from the stage result |
| `rows[]` | array | The buckets, as `CloudBucketRead`, at most 1,000. They are sorted by access (`listable`, `readable`, `protected`), then by source (`referenced`, `hostname`, `guessed`), then by provider and name. |
| `access_counts` | object | The number of rows for each access: `listable`, `readable`, `protected`, `missing`. It is `{}` when the run has no bucket rows. |
| `provider_counts` | object | The number of rows for each provider. Every provider key is there, with `0` when it has no rows. |
| `open_count` | integer | The number of rows with the access `listable` or `readable` |
| `total` | integer | All rows of the run, even when `rows` stops at 1,000 |

Each row is a `CloudBucketRead` with these fields.

| Field | Type | Description |
|---|---|---|
| `id`, `scan_id`, `target_id` | UUID | The row, its run and its target |
| `name` | string | The bucket name, at most 253 characters |
| `provider` | string | `aws_s3`, `gcs`, `azure_blob`, `firebase_rtdb`, `do_spaces` or `r2` |
| `url` | string | The URL that the stage checked, at most 2,000 characters |
| `source` | string | How reNgine found the name. See below. |
| `access` | string | What the check without credentials got. See below. |
| `region` | string or null | The region, when the provider reports one |
| `object_count`, `size` | integer or null | The number of objects and bytes, read from a listing when the bucket is listable |
| `first_seen` | date-time | When a run of the target first found the bucket |
| `discovered_at` | date-time | When this run found it |
| `state` | string | The review state: `open` (default), `confirmed` or `ignored` |

`source` is how reNgine found the bucket name. [Where the bucket names come from](../../pentesters/cloud-storage.md#sources) explains each one.

| `source` | Label | Meaning |
|---|---|---|
| `referenced` | Referenced | A CNAME, page or script that the scan read points at this bucket. |
| `hostname` | Named after a hostname | A discovered hostname is also the bucket name. |
| `guessed` | Guessed | The bucket name is the name of the target joined with a common word. |

`access` is what the check got without credentials. The values are the same as the [access verdicts](../../pentesters/cloud-storage.md#access-verdicts) in the interface.

| `access` | Label | Meaning |
|---|---|---|
| `listable` | Listable | Anyone can list the objects in the bucket. |
| `readable` | Readable | Anyone can read the contents of the bucket. |
| `protected` | Protected | The bucket exists and refuses access without credentials. |
| `missing` | Not found | No bucket answers to this name. reNgine does not save it as a row, so its count is 0. |

reNgine saves a Cloudflare R2 bucket only when something refers to it. The stage does not guess R2 names.

## Triage

`PATCH /api/v1/cloud-storage/triage` returns `{"updated": n}`. `n` is the number of different `[provider, name]` pairs that reNgine wrote. It counts them after it trims them, makes them lower case and drops the pairs with an empty part. If a pair already has a state, the new state replaces it. A state does not belong to one run. The same bucket has the same `state` in every run of the target. A bucket of another target is a different record. The interface sets the same states. See [Review states](../../pentesters/cloud-storage.md#review-states).

The triage route needs the **Triage** feature. See [Features](../../pentesters/users.md#features). Without it, the answer is 403 with `Triage is not granted to this account.`

## Limits

| Limit | Value |
|---|---|
| Rows returned in a summary | 1,000. `total` still counts every row. |
| Buckets in one triage call | 1 to 500 |
| Bucket name | 253 characters |
| Bucket URL | 2,000 characters |

## Errors

The table lists each status and `detail` that reNgine returns when it refuses a call. A 422 `detail` is a list in the same form as a request validation error.

| Status | `detail` | What to do |
|---|---|---|
| 403 | `Triage is not granted to this account.` | The account does not hold **Triage**. The triage route returns it. Ask an administrator to grant **Triage**. |
| 404 | `Scan not found.` | `scan_id` is not a run of `project_id`. `GET /api/v1/cloud-storage` returns it. |
| 404 | `Target not found.` | `target_id` is not a target of `project_id`. The target route and triage return it. |
| 422 | Validation list | `buckets` is empty or has more than 500 pairs, a pair is not two strings, or `state` is not `open`, `confirmed` or `ignored`. The `loc` has the field. |

## Where to go next

- [Cloud storage buckets](../../pentesters/cloud-storage.md): the review panel, the stage settings and the messages of the stage in the interface.
- [Follow a scan](get-scan.md): the run list, and the stage results that show whether the stage ended `success` or `partial`.
- [Errors, limits and counts](errors.md#validation-errors): the validation list in the 422 answers.
