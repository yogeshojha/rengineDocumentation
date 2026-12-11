# How data is stored

> reNgine stores targets, scans and results in PostgreSQL 16. This page lists the tables, the identity key of each result dimension, and how reNgine compares runs and deletes old data.

Applies to reNgine 3.0.0. Sources: `alembic/versions/`, `alembic/versions/2026_10_03_3f8b2d6c1a94_initial_schema.py`, `alembic/versions/2026_11_08_b6c7d8e9f0a1_scope_indexes_and_storage.py`, `alembic/versions/2026_11_08_c7d8e9f0a1b2_drop_per_row_cascades.py`, `shared/models/`, `shared/models/scan.py`, `shared/models/scan_tag.py`, `shared/models/cloud_storage.py`, `shared/models/investigate.py`, `shared/models/infostealer.py`, `shared/models/interest.py`, `shared/models/endpoint.py`, `shared/models/vulnerability.py`, `shared/definitions/vulnerabilities.py`, `shared/models/target.py`, `shared/models/instance_settings.py`, `shared/models/note.py`, `shared/models/user.py`, `shared/models/project_member.py`, `shared/models/notification.py`, `alembic/versions/2026_11_20_f0a1b2c3d4e5_project_members.py`, `alembic/versions/2026_11_20_a1b2c3d4e5f6_notification_uid.py`, `alembic/versions/2026_11_20_b2c3d4e5f6a7_access_keys.py`, `alembic/versions/2026_11_21_c3d4e5f6a7b8_schedule_created_with_key.py`, `alembic/versions/2026_11_23_d4e5f6a7b8c9_user_features.py`, `shared/services/features.py`, `shared/models/access_key.py`, `shared/models/scan_schedule.py`, `shared/services/scan_scope.py`, `api/app/services/surface_scope.py`, `shared/services/retention.py`, `shared/definitions/retention.py`, `shared/definitions/endpoints.py`, `tools/nuclei/parser.py`, `shared/services/software_match.py`, `shared/services/secret_mining/record.py`, `stages/base.py`, `stages/sink.py`. Revised 2026-12-06.

Every result row belongs to one run of one target. A dimension is one kind of result, such as web assets, endpoints or vulnerabilities. Each dimension has a key that tells its rows apart, and the key is unique inside one run. The runs come from the pipeline in [How reNgine works](https://rengine.wiki/developers/architecture.md#how-a-scan-runs).

## Conventions

The targets in [Make commands](https://rengine.wiki/developers/make-targets.md#database-migrations) create the migration for a new table.

| Topic | Rule |
|---|---|
| Models | SQLModel classes in `shared/models/`. Each entity has a table model and `Create`, `Read` and `Update` schemas. |
| Primary keys | UUID, generated in Python with `uuid.uuid4` |
| Time | Every datetime column is `timestamptz`, in UTC |
| Lists and maps | JSON or JSONB columns |
| Migrations | Alembic revisions in `alembic/versions/`, written by hand. The chain starts at the baseline `initial_schema`, revision `3f8b2d6c1a94`, which creates 110 tables. Twenty-one later revisions add tables such as `scan_tags`, `cloud_buckets`, `investigations`, `project_members` and `access_keys`, and also columns, indexes and storage parameters. |
| Extensions | `pg_trgm`, `pg_stat_statements` |

## Ownership

Everything belongs to a project. The tree shows which table belongs to which.

```text
users
  └─ projects (created_by)
       ├─ project_members    primary key (project_id, user_id)
       ├─ targets            unique (target_value, project_id)
       │    ├─ target_seeds, target_tags, target_organizations
       │    ├─ target_infostealers   unique target_id
       │    │    └─ infostealer_logins
       │    ├─ cloud_bucket_triage   unique (target_id, provider, name)
       │    ├─ interest_dismissals   unique (target_id, host, kind)
       │    ├─ vulnerability_triage  unique (target_id, fingerprint)
       │    ├─ investigations        unique (target_id, fingerprint)
       │    │    └─ investigation_plans
       │    └─ scans          one row per run
       │         ├─ scan_activities   one row per stage
       │         │    └─ scan_commands
       │         ├─ scan_tag_links    one row per tag on the run
       │         └─ result rows: subdomains, http_assets, endpoints, ports,
       │                         ip_addresses, vulnerabilities, software_cves,
       │                         secrets, interest_signals, cloud_buckets
       ├─ scan_engines, scan_contexts, scan_schedules
       ├─ organizations, tags
       ├─ scan_tags          unique (project_id, name)
       ├─ interest_rules
       └─ notes  (target, optional scan and asset)
```

Every result row has the columns `scan_id`, `target_id` and `project_id`. When you delete a target, the database deletes its scans. When you delete a scan, the database deletes its result rows, its activities and their commands. `ON DELETE CASCADE` does this.

Two references between result rows have no foreign key. `interest_signals.subdomain_id` and `endpoint_responses.endpoint_id` are plain columns. The revision `c7d8e9f0a1b2` removed the per-row cascades they had. The database deletes their rows together with the run, through `scan_id`.

## Core tables

| Table | What it stores | Relations |
|---|---|---|
| `users` | Accounts. `is_superuser` marks an administrator. `can_create_projects` lets a standard user create projects, false by default. `features` is the JSONB list of features an administrator granted to a standard user. An administrator holds every feature the instance mode offers. Revision `d4e5f6a7b8c9` gave every existing user the default features. | Unique `username` and `email` |
| `projects` | Projects | Unique `slug` |
| `project_members` | The projects a standard user opens. An administrator opens every project, with or without a row. `added_by` is the account that added the row. The revision `f0a1b2c3d4e5` made every existing user a member of every existing project. | Primary key `(project_id, user_id)`. Both columns cascade. `added_by` is set to null when that account is deleted. |
| `targets` | The domains, IP addresses, CIDR ranges, URLs and ASNs that a user adds. `infostealer_status` and `infostealer_error` record the state of the infostealer lookup of a domain target. | `project_id`. Unique `(target_value, project_id)`. |
| `target_infostealers`, `infostealer_logins` | The infostealer summary of a domain target, and the login pages that its stolen credentials were for | `target_id`. `target_infostealers.target_id` is unique, so there is one summary per target. |
| `target_seeds` | The seed values of a target | `target_id`. Unique `(target_id, value)`. |
| `organizations`, `tags` | Labels for targets | `project_id`. Joined to targets through `target_organizations` and `target_tags`. |
| `scans` | One row per run, with its status, scope, the resolved `execution_config`, counters and timings. Also `source_ip`, the address that the traffic of the run came from. | `target_id`, `project_id`. `engine_id`, `context_id` and `schedule_id` are stored with `engine_name` and `context_name` and have no foreign key. `parent_scan_id` is the scan that the assets of a focused run came from. `run_group_id` is the same for all focused runs that one rescan request created, one per target. Neither has a foreign key. |
| `scan_tags`, `scan_tag_links` | Tags on runs, and which run has which tag | `scan_tags.project_id`, unique `(project_id, name)`. `scan_tag_links` has the primary key `(scan_id, tag_id)`, and both columns cascade. |
| `scan_activities` | One row per stage of a run: status, error, result | `scan_id` |
| `scan_commands` | The commands that a stage ran | `activity_id`, `scan_id` |
| `scan_engines` | Saved lists of stages | `project_id`. One built-in engine per project, `ux_scan_engines_builtin_project`. |
| `scan_contexts` | Scope, authentication, rate limits and proxy | `project_id` |
| `scan_schedules` | Scans that start again on a schedule. `created_with_key` is true when the schedule was set through an access key. Its scans then start with the rights of a standard user. The revision `c3d4e5f6a7b8` added the column, false by default. | `project_id` |
| `notes` | Notes on a target, a run or one asset | `project_id`, `target_id`. `scan_id` is set to null when the run is deleted. `dimension` and `asset_key` identify the asset. |
| `interest_rules` | Saved exposure rules | `project_id` |
| `interest_signals` | Exposure signals on a web asset: source, kind, weight and reason | `scan_id` with cascade. `subdomain_id` has an index and no foreign key. Unique `(scan_id, subdomain_id, source, key)`. |
| `interest_dismissals` | Signals that a user dismissed on a host. They stay dismissed in later runs. | `target_id`. Unique `(target_id, host, kind)`. |
| `vulnerability_triage` | The review state of a finding. It stays the same in every run of the target. | `target_id`. Unique `(target_id, fingerprint)`. |
| `investigations`, `investigation_plans` | One verdict for each finding that was investigated, and the replay plans that led to it | `project_id`, `target_id`, `scan_id`. Unique `(target_id, fingerprint)`. A plan refers to its investigation. |
| `cloud_bucket_triage` | The review state of a cloud bucket. It stays the same in later runs. | `target_id`. Unique `(target_id, provider, name)`. |
| `instance_settings` | One row with the settings for the whole instance. It includes the switches `infostealer_lookups`, `source_ip_lookups` and `investigate_replay_kev`. | Unique `singleton_key` |
| `notifications` | Notifications. `project_id` is null for a notification of the whole instance. The API addresses a notification by `uid`, a UUID. | Unique `uid` |
| `mcp_tokens` | Agent keys, stored as a hash | Unique `token_hash` |
| `access_keys` | The access keys of each account, stored as a hash. The columns are `name`, `prefix` (the display prefix), `token_hash` (SHA-256 of the key), `access` (`read` or `write`, the enum `accesskeylevel`), `expires_at`, `revoked_at`, `last_used_at`, `last_used_ip`, `use_count` and `created_at`. The revision `b2c3d4e5f6a7` created the table. | `user_id` with cascade, indexed. Unique `token_hash`. |
| `connectors` | Proxy connector connections | Unique `(project_id, kind)` |

## Result tables

Each result dimension has one table. The identity key of a row is unique inside its run, so two runs that find the same asset write two rows.

| Dimension | Table | Row | Identity key inside a run |
|---|---|---|---|
| Web assets | `subdomains` | web asset | `(scan_id, name)` |
| Services | `ports` | service | `(scan_id, ip, number, protocol)` |
| IP addresses | `ip_addresses` | address | `(scan_id, ip)` |
| Endpoints | `endpoints` | endpoint | `(scan_id, signature)`. `signature` is the SHA-256 of `scheme://host:port`, the path and the sorted parameter names. |
| Vulnerabilities | `vulnerabilities` | finding | `(scan_id, fingerprint)`. `fingerprint` is the SHA-256 of the scanner, the template id, the matcher name and the location. |
| Software | `software_cves` | software CVE | `(scan_id, fingerprint)`. `fingerprint` is the MD5 of the host name or address, the port, the vendor, the product, the version and the CVE. |
| Secrets | `secrets` | secret | `(scan_id, fingerprint)`. `fingerprint` is the SHA-256 of the kind and the value. |
| Cloud storage | `cloud_buckets` | bucket | `(scan_id, provider, name)` |

These extra tables store more detail for the result rows:

| Table | What it stores | Identity |
|---|---|---|
| `http_assets` | The HTTP response of each probed URL: status, headers, TLS, technologies, screenshot, stored body | `(scan_id, url)` |
| `endpoint_responses` | The response headers and body that `endpoint_probe` read for an endpoint | Primary key `endpoint_id`, with no foreign key to `endpoints`. `scan_id` cascades. |
| `secret_sightings` | Each place where a secret was seen | `(secret_id, url, source)` |
| `vulnerability_coverage`, `secret_coverage`, `endpoint_coverage` | What a run tested and what it could not test | Per run |

Each field of the query language reads from one of these tables. See [Query language](https://rengine.wiki/reference/query.md).

### Storage parameters and text indexes

The result tables have storage settings for bulk inserts. Text columns that the search reads have trigram indexes. The baseline creates most of them, and the last row lists the ones that later revisions add.

| Setting | Tables |
|---|---|
| `fillfactor = 85` | `subdomains`, `http_assets`, `endpoints`, `vulnerabilities` |
| `autovacuum_analyze_scale_factor = 0.02`, `autovacuum_vacuum_scale_factor = 0.05` | The eight result tables, set in the baseline. Also `nvd_cpe_matches`, `scan_surface_items`, `scan_activities` and `secrets`, set in revision `b6c7d8e9f0a1`. |
| `autovacuum_vacuum_insert_scale_factor = 0.05`, `autovacuum_vacuum_insert_threshold = 10000` | The same twelve tables |
| `gin_trgm_ops` indexes added after the baseline | `vulnerabilities` on `extracted_results` and `cve_ids` cast to text. `software_cves` on `name`, `host` and `cve`. `secrets` on `subject`, `host` and `url`. |

The eight result tables are `subdomains`, `http_assets`, `endpoints`, `ports`, `ip_addresses`, `vulnerabilities`, `software_cves` and `interest_signals`.

## Writing rows

reNgine writes rows while a scan runs. [Write a stage](https://rengine.wiki/developers/write-a-stage.md#writing-results) shows how a stage uses the sink. These are the steps:

1. A stage writes rows through `ResultSink` while its tool runs. The sink commits every 500 rows or 2 seconds.
2. When a stage runs again, it deletes its earlier rows of the same run in its first flush.
3. After a flush, `Stage.publish_results` counts the rows of the run again and sends the `results_found` event. The sink calls it at most once every 2 seconds.
4. Finalize, the last step of a scan, stores the final counts on the `scans` row.

Each counter on the `scans` row counts the rows of one dimension.

| Counter on `scans` | Dimension |
|---|---|
| `subdomains_found` | Web assets |
| `ips_found` | IP addresses |
| `open_ports_found` | Services |
| `http_assets_found` | Probed URLs |
| `endpoints_found` | Endpoints |
| `vulnerabilities_found` | Vulnerabilities |
| `secrets_found` | Secrets |

Only `shared/services/ip_inventory.py` and `shared/services/port_inventory.py` write to `ip_addresses` and `ports`. reNgine does not update identity columns or `discovered_at` after a row is written.

## Runs and the project view

These rules decide which rows a page reads. [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md#project-scope) shows their result in the interface.

`scans.scope` is `full` or `focused`. A full scan looks at everything in its target. A focused run tests only the assets you selected.

A result page for the whole project reads one scan for each target and dimension. It picks the newest full scan that covers the dimension. A scan covers a dimension when it wrote rows for it, or when a stage that covers the dimension succeeded. For vulnerabilities, rows with scanner `rengine`, written by reNgine's own stages, do not count. For software, a stage that succeeded counts only while the NVD feed in `threat_feeds` holds rows. The vulnerabilities dimension also reads the completed new-checks runs that started after that scan. When no scan of a target covers a dimension, the target is **Not scanned** for that dimension. This is different from a scan that ran and found zero rows.

A page for one run reads the rows with that `scan_id`.

## Run comparison

reNgine compares the rows of two runs by their identity key and reports what is new and what is gone. [Compare two runs](https://rengine.wiki/developers/api/compare-runs.md) returns this comparison. A row is new when no earlier scan of the same target has its key. The first scan of a target has nothing to compare with, so it reports nothing as new.

reNgine stores these counts in tables, so it does not count again on every request:

| Table | What it stores |
|---|---|
| `scan_deltas` | Row and first-seen counts per run and dimension |
| `scan_retired` | For each dimension, the number of rows that the previous run had and this run does not have |
| `scan_revisions` | `rows_rev` and `history_rev` per run and dimension |

Statement triggers on the seven dimension tables increase `scan_revisions` on every insert and delete. A stored count is valid while its revision matches. Finalize calculates the counts of a run. The `scan-deltas-backfill` task calculates the rest every 5 minutes.

## Retention

Two settings on `instance_settings` set how long reNgine keeps old data. They are set under [Settings](https://rengine.wiki/pentesters/settings.md#retention). The `retention-enforce` task applies both every 24 hours.

| Setting | Default | Values | Deletes |
|---|---|---|---|
| `scan_history_retention_days` | 90 | 30, 60, 90, 180, 365, or 0 to keep | Finished scans older than this number of days, each with every scan nested under it, their result rows, activity log entries, screenshots, stored responses and export files |
| `screenshot_retention_days` | 30 | 7, 14, 30, 60, 90, or 0 to keep | Screenshots of finished scans older than this number of days, the stored response bodies of `http_assets`, and the `endpoint_responses` rows |

These rules decide what one run of the task deletes:

- A scan is finished when its status is `completed`, `failed` or `cancelled`. reNgine measures its age from `completed_at`, or from `created_at` when it has no `completed_at`.
- The scan history setting keeps, for every target, the most recent finished scan, the most recent finished full scan, the most recent finished full scan that ran a stage and the most recent completed full scan that ran a stage. A Browsing or Watching run starts no stage and does not take the place of a full scan that did.
- A parent scan is kept while a scan nested under it is kept. A parent that is deleted is deleted with every scan nested under it.
- One run of the task deletes at most 200 scans.
- When reNgine deletes evidence, it clears `screenshot_path` on `subdomains` and `http_assets` and removes `/app/scan_media/<scan id>`.
- While the scan history setting has a window, the task also removes the screenshot and export directories whose scan or export is no longer in the database. It removes only directories older than the window, and it skips a location when more than half of its directories have no row.
- A finding stores its request, response and curl command in `vulnerabilities.request`, `response` and `curl_command`. The nuclei parser cuts each one at 100,000 characters. The screenshot setting does not delete them. reNgine deletes them with the run when the scan history setting deletes the run. Until then, [the finding sheet](https://rengine.wiki/pentesters/findings.md#the-finding-sheet) shows them, and an export with `include_evidence` writes them, as [Export results](https://rengine.wiki/developers/api/export.md) shows.

`PATCH /api/v1/instance-settings` answers other values with a 400 error, for example `Scan history retention must be 30, 60, 90, 180, 365 days, or 0 to keep forever.` See [How reNgine is configured](https://rengine.wiki/developers/configuration.md).

## Where to go next

- [Make commands](https://rengine.wiki/developers/make-targets.md#database-migrations): write and apply the migration for a table you add.
- [Write a stage](https://rengine.wiki/developers/write-a-stage.md): write rows into these tables from a stage.
- [Query language](https://rengine.wiki/reference/query.md): the search fields that read from each table.
