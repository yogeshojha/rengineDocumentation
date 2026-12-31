---
title: Write a stage
description: A stage reads what earlier stages found, runs a tool or a lookup, and writes rows into a result dimension. This page documents the class attributes, settings, execution order, transport and result writing.
layout: pane
sources:
  - stages/base.py
  - stages/registry.py
  - stages/config.py
  - stages/sink.py
  - stages/presets.py
  - stages/waf_detect/stage.py
  - stages/content_discovery/stage.py
  - stages/content_discovery/config.py
  - stages/vulnerability_scan/config.py
  - shared/plugins.py
  - install.sh
  - shared/definitions/intensity.py
  - shared/definitions/stage_counts.py
  - shared/services/scan_resolve.py
  - shared/services/scan_scope.py
  - shared/services/scope_filter.py
  - shared/enums/scan.py
  - worker/app/orchestrator/stage.py
  - api/app/services/scan_engine/catalog.py
  - api/app/api/v1/scan_engines.py
  - shared/services/orchestrator/events.py
  - tests/pipeline/test_stage_knobs.py
  - tests/pipeline/test_execution_plan.py
  - tests/pipeline/test_stage_counts.py
  - tests/pipeline/test_check_severities.py
revised: 2026-12-07
---
A stage is a `Stage` subclass in a directory under `stages/`. The registry imports the class, places it in the plan from `depends_on`, and builds its settings form. A result dimension is one kind of result, such as web assets. [How reNgine works](architecture.md#how-a-scan-runs) describes the {{ counts.stages }} stages and {{ counts.steps }} steps.

| Path | What it holds |
|---|---|
| `stages/<name>/stage.py` | The `Stage` subclass |
| `stages/<name>/config.py` | The `StageConfig` subclass and the constants of the stage |
| `stages/base.py` | `Stage`, `StageContext`, `StageResult`, `NetOptions`, and the target type sets `ALL_TARGETS`, `IP_TARGETS`, `DOMAIN_TARGETS`, `RANGE_TARGETS` |
| `stages/config.py` | `StageConfig`, `FieldTier`, `FieldNeeds`, `advanced()`, `wordlist()`, `share_rate()` |
| `stages/registry.py` | Finds and checks stages. Also `StageSpec` and `execution_plan()`. |
| `stages/sink.py` | `ResultSink` |
| `stages/presets.py` | The engine presets, which reNgine builds from the stage flags |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add a stage

The pane shows two real stages as examples: the settings of `content_discovery` and the class of `waf_detect`.

1. Add `stages/<name>/` with `config.py` and `stage.py`. No `__init__.py` is needed, and the registry is not edited. <span class="rn-ref" data-tab="Config">Shown in the pane</span>
2. Subclass `StageConfig` for the settings. It already defines `enabled`. Give each field a `Field` with `title`, `description` and bounds. The title is the label of the field, and the description is its help text. `advanced(...)` puts a field behind the **Advanced** disclosure of the stage. `wordlist(kind, title=...)` adds a picker for a list from the [Arsenal](../pentesters/arsenal.md#wordlists). reNgine builds the engine form from the model's JSON schema and takes the defaults from its `model_dump()`. The API checks submitted values with the same model. <span class="rn-ref" data-tab="Config">Shown in the pane</span>
3. Subclass `Stage` and set `name`, `title`, `description`, `phase`, `depends_on`, `group`, `role`, `consumes`, `produces`, `tools` and `config_model`. A stage that sends traffic with a tool also sets `transport_tool`, the transport profile that sets the rate and concurrency of the stage at each intensity. <span class="rn-ref" data-tab="Stage class">Shown in the pane</span>
4. Write `run`. Read the inputs from the rows of the run with `self.session`, filtered on `self.ctx.scan_id`. Build the tool client from `self.net_options()`, `self.transport`, `self.ctx.recorder` and `self.ctx.resolved.tool_args(<tool>)`. Call `self._check_abort()` between units of work, so that cancel and pause stop the stage. Call `self.emit_progress(...)` to write a line to the activity log. Return a `StageResult`. <span class="rn-ref" data-tab="Stage class">Shown in the pane</span>
5. Write results while the tool runs. Open a sink with `self.results_sink(dimension, write)`. A sink collects rows and writes them in batches. `add` each row, and `close` the sink at the end. The `write` callback commits. <span class="rn-ref" data-tab="Write results">Shown in the pane</span>
6. Add every key of `StageResult.counts` to `STAGE_COUNT_LABELS` in `shared/definitions/stage_counts.py`, as a singular and plural pair. A count key without a label makes `tests/pipeline/test_stage_counts.py` fail. <span class="rn-ref" data-tab="Write results">Shown in the pane</span>
7. Restart the workers. The workers do not reload code, and the api does. <span class="rn-ref" data-tab="Check">Shown in the pane</span>
8. Print `execution_plan()`, which shows the step of the stage. Then read its entry in `GET /api/v1/engines/catalog`, which has the settings that the engine builder shows. <span class="rn-ref" data-tab="Check">Shown in the pane</span>
9. Run the tests. The registry tests check every stage, including a new one. Add unit tests for the logic of the stage under `tests/pipeline/`. <span class="rn-ref" data-tab="Test">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Stage</b><span>stages/</span></div>

/// tab | Config
<div class="rn-pane-label">stages/content_discovery/config.py</div>

```python
from pydantic import Field

from shared.definitions.wordlists import WordlistKind
from stages.config import StageConfig, advanced, wordlist

class ContentDiscoveryConfig(StageConfig):
    enabled: bool = Field(
        default=False,
        title="Guess paths and files",
        description="Request wordlist paths on every web asset. "
        "One request per word per web asset.",
    )
    wordlist: str = wordlist(
        WordlistKind.CONTENT.value,
        title="Wordlist",
        description="List to guess from. Custom lists are uploaded in the Arsenal.",
    )
    wordlist_limit: int = Field(
        default=1000,
        ge=50,
        le=200_000,
        title="Words to try",
        description="Words tried per web asset, from the top of the list.",
    )
    max_minutes: int = Field(
        default=20,
        ge=1,
        le=480,
        title="Time budget (min)",
        description="Stop after this many minutes. Web assets cut short are reported.",
    )
    max_hosts: int = advanced(
        25,
        ge=1,
        le=1_000,
        title="Web assets to guess against",
        description="Web assets that answered are picked first.",
    )
```

<div class="rn-pane-label">stages/vulnerability_scan/config.py, a field that needs instance configuration</div>

```python
interactsh: bool = Field(
    default=True,
    title="Out-of-band testing",
    description="Run the checks that report through a callback. "
    "Fuzzing follows the same setting. The server is set under Settings.",
    json_schema_extra={"needs": FieldNeeds.OAST.value},
)
```
///

/// tab | Stage class
<div class="rn-pane-label">stages/waf_detect/stage.py, shortened</div>

```python
from sqlalchemy import select, update

from shared.definitions.intensity import TransportTool
from shared.enums.scan import AssetKind, Phase, StageGroup, StageRole
from shared.models.http_asset import HttpAsset
from stages.base import Stage, StageResult
from stages.waf_detect.config import WafDetectConfig
from tools.wafw00f.client import Wafw00fClient, Wafw00fError

_MAX_URLS = 500

class WafDetectStage(Stage):
    name = "waf_detect"
    title = "WAF detection"
    description = "Fingerprint web application firewalls in front of live web assets."
    phase = Phase.EXPANSION.value
    depends_on = frozenset({"http_probe"})
    group = StageGroup.WEB.value
    role = StageRole.SUPPORT.value
    consumes = frozenset({AssetKind.HTTP_ASSETS.value})
    tools = ("wafw00f",)
    transport_tool = TransportTool.HTTPX.value
    thread_weight = 1 / 25
    config_model = WafDetectConfig

    def run(self) -> StageResult:
        self._check_abort()
        net = self.net_options()
        live = self.session.execute(
            select(HttpAsset.id, HttpAsset.url).where(
                HttpAsset.scan_id == self.ctx.scan_id,
                HttpAsset.status_code.isnot(None),
            )
        ).all()
        if not live:
            return StageResult(counts={"waf": 0})
        try:
            client = Wafw00fClient(
                rate=self.transport.rate,
                proxy_url=net.proxy_url,
                headers=net.headers,
                concurrency=self.transport.threads,
                recorder=self.ctx.recorder,
                extra_args=self.ctx.resolved.tool_args("wafw00f"),
            )
        except Wafw00fError as exc:
            return StageResult(counts={"waf": 0}, warnings=[str(exc)], partial=True)

        by_url = {url: asset_id for asset_id, url in live}
        scan = client.detect([url for _, url in live][:_MAX_URLS])
        updates = [
            {"id": by_url[url], "waf": firewall[:100]}
            for url, firewall in scan.found.items()
            if url in by_url
        ]
        if updates:
            self.session.execute(update(HttpAsset), updates)
            self.session.commit()
        self.emit_progress(f"{len(updates)} web assets behind a WAF")
        skipped = max(0, len(live) - _MAX_URLS)
        warnings = []
        if client.unreadable_headers:
            names = ", ".join(client.unreadable_headers)
            warnings.append(
                f"{names} not sent to wafw00f. A header value holding a colon is "
                "unreadable by wafw00f."
            )
        if scan.unfinished:
            warnings.append(
                f"wafw00f did not finish {scan.unfinished:,} of "
                f"{scan.scanned + scan.unfinished:,} web assets."
            )
        if skipped:
            warnings.append(
                f"{skipped:,} web assets not checked. Limit is {_MAX_URLS:,} per scan."
            )
        return StageResult(
            counts={"waf": len(updates), "checked": scan.scanned},
            warnings=warnings,
            partial=bool(warnings),
        )
```
///

/// tab | Write results
<div class="rn-pane-label">stages/content_discovery/stage.py, shortened</div>

```python
sink = self.results_sink(
    SurfaceDimension.ENDPOINTS.value, self._write, rows=_SINK_ROWS
)
with ThreadPoolExecutor(max_workers=workers) as pool:
    futures = {pool.submit(self._one, args, host, ...) for host in hosts}
    remaining = futures
    while remaining:
        done, remaining = wait(remaining, timeout=_DRAIN_SECONDS)
        for future in done:
            for parsed in future.result().kept:
                sink.add(_observation(parsed, label))
        self._check_abort()
written = sink.close()

def _write(self, batch: list[EndpointObservation]) -> int:
    result = endpoint_inventory.upsert(
        self.session,
        scan_id=self.ctx.scan_id,
        target_id=self.ctx.target_id,
        project_id=self.ctx.project_id,
        source=EndpointSource.FUZZ.value,
        observations=batch,
        policy=NoisePolicy.protected(),
    )
    self.session.commit()
    return result.created + result.updated
```

<div class="rn-pane-label">shared/definitions/stage_counts.py</div>

```python
STAGE_COUNT_LABELS: dict[str, Label] = {
    "checked": ("checked", "checked"),
    "endpoints": noun(_ENDPOINTS),
    "waf": ("firewall identified", "firewalls identified"),
}

STAGE_COUNT_OVERRIDES: dict[tuple[str, str], Label] = {
    ("waf_detect", "checked"): noun(_WEB, after="checked"),
}
```
///

/// tab | Check
<div class="rn-pane-label">restart the workers</div>

```bash
docker compose restart worker-default worker-scans worker-control
```

<div class="rn-pane-label">print the steps</div>

```bash
docker compose exec -T api /app/.venv/bin/python -c \
  "from stages.registry import execution_plan; print(execution_plan())"
```

<div class="rn-pane-label">read the catalog entry</div>

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar "$RENGINE/api/v1/engines/catalog"
```

<div class="rn-pane-label">response · 200, one entry of stages[]</div>

```json
{
  "name": "waf_detect",
  "title": "WAF detection",
  "description": "Fingerprint web application firewalls in front of live web assets.",
  "phase": "expansion",
  "level": 5,
  "applies_to": ["asn", "domain", "ip", "ip_range", "url"],
  "tools": ["wafw00f"],
  "api_keys": [],
  "api_key_names": [],
  "requires_api_keys": false,
  "touches_target": true,
  "passive_capable": false,
  "always_on": false,
  "launch_fields": [],
  "group": "web",
  "role": "support",
  "consumes": ["http_assets"],
  "produces": [],
  "transport": {
    "tool": "httpx",
    "rates": {"passive": 150, "normal": 150, "aggressive": 400},
    "threads": {"passive": 6, "normal": 6, "aggressive": 12},
    "timeout": 10
  },
  "check_of": null,
  "finding_severities": [],
  "defaults": {"enabled": true},
  "fields": [{"name": "enabled", "title": "Detect WAFs", "tier": "basic",
              "needs": null, "unavailable_reason": null, …}]
}
```
///

/// tab | Test
<div class="rn-pane-label">tests/pipeline/, after test_check_severities.py</div>

```python
import uuid

import pytest

from shared.services.scan_resolve import ResolvedScanConfig
from stages.base import StageContext
from stages.waf_detect.stage import WafDetectStage

pytestmark = pytest.mark.pipeline

def _context(stages: dict) -> StageContext:
    return StageContext(
        scan_id=uuid.uuid4(),
        target_id=uuid.uuid4(),
        project_id=uuid.uuid4(),
        target_value="example.com",
        target_type="domain",
        resolved=ResolvedScanConfig(
            target_value="example.com", target_type="domain", stages=stages
        ),
    )

def test_a_disabled_stage_does_not_run():
    ctx = _context({"waf_detect": {"enabled": False}})
    assert not WafDetectStage(None, ctx).should_run()
```

<div class="rn-pane-label">run</div>

```bash
docker compose exec -T api /app/.venv/bin/python -m pytest tests/pipeline -q
```
///

</div>
</div>

## Class attributes

The class must set `name`, `group` and `role`. Every other attribute has a default. `Stage` declares each attribute as a class variable, and the registry copies them into a `StageSpec`.

| Attribute | Default | Meaning |
|---|---|---|
| `name` | required | The stage id. It must be unique in the registry. It is the key of the stage in the `stages` map of an engine. |
| `title` | `name` in title case | The label of the stage in the catalog and the interface |
| `description` | `""` | One sentence, shown in the catalog |
| `phase` | `expansion` | A group for display: `discovery`, `expansion`, `depth`, `finalize`. It does not change the order stages run in. |
| `depends_on` | empty | The names of the stages that must settle before this stage starts. This is the execution graph. |
| `applies_to` | `ALL_TARGETS` | The target types the stage runs for: `domain`, `ip`, `ip_range`, `asn`, `url`. The runner enforces it. |
| `group` | `""` | The row in the launch picker: `hosts`, `addresses`, `services`, `web`, `endpoints`, `vulnerabilities`, `analysis`. Required. |
| `role` | `""` | `capability` for a stage that a user asks for, or `support` for a stage that runs when its inputs exist. Required. |
| `consumes` | empty | The asset kinds the stage reads |
| `produces` | empty | The asset kinds the stage writes. This decides which result dimension the stage fills and covers. |
| `tools` | `()` | The tool names listed in the catalog |
| `api_keys` | `()` | The API key providers the stage reads |
| `requires_api_keys` | `False` | Whether the stage needs one of `api_keys` to run |
| `touches_target` | `True` | Whether any part of the stage sends traffic to the target |
| `passive_capable` | `False` | Whether the stage can run at passive intensity. Such a stage keeps its public sources and turns off its own active providers. |
| `deferrable` | `True` | `False` keeps a stage that nothing waits on in its own step. `session_check` sets it. |
| `always_on` | `False` | Whether the stage cannot be turned off. `http_probe` and `ip_enrichment` set it. |
| `catalog_hidden` | `False` | Whether the stage is hidden from the catalog. Reserved for `asset_seed`. |
| `launch_fields` | `()` | The config fields offered at launch |
| `transport_tool` | `None` | The tool profile in `shared/definitions/intensity.py` that sets rate, concurrency, timeout and retries |
| `rate_weight`, `thread_weight` | `1.0` | Multipliers for the rate and concurrency of the profile |
| `transport_timeout` | `None` | A timeout per request, in seconds, to use in place of the one in the profile |
| `config_model` | `StageConfig` | The settings model |
| `check_of` | `None` | The stage whose `severities` field filters the findings of this stage |
| `finding_severities` | `()` | The severities this stage writes. Set it together with `check_of`. |

The asset kinds for `consumes` and `produces` are `hosts`, `addresses`, `ports`, `http_assets`, `endpoints`, `vulnerabilities` and `secrets` (`shared/enums/scan.py:AssetKind`).

`should_run()` returns `cfg.enabled`. Override it only when the stage needs an extra condition. `self.cfg` is the config model, built from the resolved settings of the run for the stage.

## Settings fields

Each config field is one row of the engine form. Two values in `json_schema_extra` set how the form treats a field.

The first value is the tier. `advanced(...)` writes `tier: advanced`. `StageConfig.tiers()` reads the tier of every field for the catalog. The default tier is `basic`.

The second value is `needs`. Some fields do nothing until an administrator configures the instance. Such a field declares what it needs with `json_schema_extra={"needs": FieldNeeds.OAST.value}`. The `interactsh` switch of `vulnerability_scan` does this. The catalog copies `needs` to the field. When that configuration is missing, the catalog fills `unavailable_reason` with the reason the api found at request time, and the engine builder shows it. `FieldNeeds` has one value, `oast`. It is the callback server set under **Settings**, which [Fuzzing and callbacks](../pentesters/fuzzing.md#out-of-band) describes.

## Stage context { #the-context }

`self.ctx` is the `StageContext`. The runner builds it for this stage of this run.

| Member | What it holds |
|---|---|
| `scan_id`, `target_id`, `project_id` | The run, its target and its project |
| `target_value`, `target_type` | The target as it was added, and its type |
| `resolved` | `ResolvedScanConfig`: intensity, stage settings, headers, proxy, exclusions, `tool_args(<tool>)`, `follow_redirects` |
| `activity_id` | The `scan_activities` row of this stage. `emit_progress()` writes its lines to this row. |
| `stage_name` | The `name` of the stage |
| `recorder` | The command recorder. Pass it to every tool client. The command log of the run is written through it. |
| `events` | The `ScanEventPublisher`. `emit_progress()` and the result sink publish through it. When it is `None`, as in a unit test, `emit_progress()` does nothing and the sink sends no `results_found` event. |
| `is_aborted` | A callable that the runner connects to the state of the scan. `self.aborted()` and `self._check_abort()` read it. `None` means the stage can never be stopped, as in a unit test. |

`Stage.follow_redirects(default)` returns the answer of the scan context when the user set one. Otherwise it returns `default`. A client that follows redirects calls this method and does not read the config field.

A stage that sends traffic skips what the [scan context](../pentesters/scan-contexts.md#scope) excludes. `self.ctx.resolved` holds `excluded_subdomains`, `excluded_paths` and `excluded_ips`. A stage that reads `subdomains` rows leaves out the rows where `Subdomain.is_excluded` is true. `shared/services/scope_filter.py` has `host_excluded`, `ip_excluded` and `addresses_excluded`. `self.hosts_on_excluded_addresses()` returns the host names of the run whose every resolved address is excluded.

## Execution order { #execution-order }

`depends_on` is the execution graph. The registry gives each stage a level. The level is the length of the longest path to the stage through `depends_on`. `execution_plan()` turns the levels into steps. A step with several stages is a Celery chord, and a step with one stage is a chain. A cycle or an unknown name in `depends_on` stops the registry from loading.

reNgine moves deferred stages toward the end of the run. A stage is deferred when all of these are true:

- No stage depends on it.
- No stage consumes what it produces.
- `deferrable` is `True`.
- It sends traffic to the target, or it is past the last level that another stage waits for.

A deferred stage runs in the last gating step or later, after the deferred stages it depends on. reNgine dispatches every stage for every run. A stage that is disabled, or that does not apply to the target, records a `skipped` activity.

`ip_enrichment` is always on and runs in step 7. It enriches the addresses that a stage writes in an earlier step.

## Intensity and transport

A config field must not be a transport setting. Rate, concurrency, timeout and retries come from the profile of `transport_tool` at the [intensity](../pentesters/scan-engines.md#intensity) of the run. reNgine then applies the multipliers, per-tool overrides and ceiling of the scan context. The stage reads the result from `self.transport`.

| Profile | Normal rate, concurrency | Aggressive rate, concurrency | Timeout | Retries |
|---|---|---|---|---|
| `httpx` | 150, 150 | 400, 300 | 10 s | 0 |
| `naabu` | 1,000, 100 | 3,000, 200 | 3 s | 1 |
| `nuclei` | 150, 25 | 400, 50 | 10 s | 1 |
| `katana` | 150, 50 | 300, 100 | 15 s | 0 |
| `ffuf` | 150, 40 | 400, 80 | 8 s | 0 |
| `dnsx` | no limit, 30 | no limit, 50 | 5 s | 0 |
| `banner` | no limit, 32 | no limit, 64 | 4 s | 0 |
| `julius` | 150, 20 | 400, 40 | 5 s | 0 |

Passive intensity uses the Normal values. A weight scales the profile. For example, `thread_weight = 1 / 25` gives `waf_detect` 6 threads at Normal. A stage that runs several tool processes splits its rate between them with `share_rate(rate, processes)`.

`self.transport` returns the transport stored with the run for the stage, when the resolver wrote one. Otherwise it calls `Stage.default_transport(intensity)`. This class method applies `rate_weight`, `thread_weight` and `transport_timeout` to the profile of `transport_tool`. The catalog calls the same class method to print the rates for each intensity. On a stage without `transport_tool`, `default_transport()` raises `<name> declares no transport tool.`

At passive intensity, the resolver sets `enabled` to `False` on every stage that has `touches_target` and does not have `passive_capable`. A `passive_capable` stage reads `self.ctx.resolved.intensity` and skips its own active providers at `passive`.

reNgine builds the engine presets from the same flags, so the flags of a stage set which presets include it.

| Preset | Stages turned on |
|---|---|
| Standard Recon | Every stage at its config default |
| Passive Recon | Stages with `touches_target` off, or `passive_capable` on. Passive intensity. `url_discovery` reads public archives as well as stored responses. |
| Full Sweep | Every stage. Subdomain discovery also bruteforces, permutes and attempts a zone transfer, `url_discovery` reads every source and `vulnerability_scan` tests the full surface. |
| Blank | Always-on stages only |

The Default engine runs every stage at its config default, with `vulnerability_scan` on. An engine that does not mention a stage runs it at its config default, so the `enabled` default of a new stage sets whether existing engines run it.

## Result writing { #writing-results }

[How data is stored](data-model.md#writing-rows) lists the tables and the counters that a flush updates. A flush is one write of the rows the sink has collected. `ResultSink` collects rows and flushes when it has enough rows, 500 by default, or when the rows are old enough, 2 seconds by default. Each flush calls `write`.

After a flush, the sink calls `publish_results(dimension)`. It does this at most once every 2 seconds, and always on `close()`. `publish_results` updates the live counters of the run, sends `results_found` and starts the live tripwire pass for the dimension. A `web_assets` flush also starts the live exposure pass.

These rules apply to writing:

- The `write` callback commits. If a flush only calls `session.flush()`, the interface cannot see the rows while the stage runs.
- Clear a previous attempt inside the first flush, and never before it.
- Only the stage thread writes. A thread pool gives its rows back to the stage thread, as in `content_discovery`.
- `shared/services/ip_inventory.py` and `shared/services/port_inventory.py` are the only code that writes the `ip_addresses` and `ports` tables.
- `flush_rows(batch)` writes a batch in a savepoint. When the database refuses the batch, it tries again row by row. It returns the number of rows the database refused.
- When a tool is missing or fails, report a warning and a `partial` result. Never report an empty success.
- A null count means not reported. A stage reports a count only when it measured it.

A stage that produces the asset kind of a dimension can write that dimension. When a `capability` stage that produces it succeeds, reNgine marks the dimension as covered for the run (`shared/services/scan_scope.py`). The interface uses coverage to tell **Not scanned** from zero.

## Tool flags

Check every flag that a client passes against the help of the tool itself, in the worker image. These rules apply to a stage:

- A rate is a budget for the whole stage. It is not a budget for each process the stage starts.
- A provider that sends its own requests sets the size of its pool from `transport.threads` and spaces its requests at `transport.rate`.
- Engine tool args add flags. They never repeat a flag. `merge_extra_args` drops any flag the client already set.
- The header flag is different for each tool. Each client has its own `HEADER_FLAG`.

[Write a tool wrapper](write-a-tool-wrapper.md) lists the flags that are already measured.

## Run outcomes { #run-outcome }

The runner opens a `scan_activities` row, runs the stage and records the outcome in the activity log.

| Outcome | Status | What reNgine stores |
|---|---|---|
| `run()` returns with `partial=False` | `success` | `counts` |
| `run()` returns with `partial=True` | `partial` | `counts`, and the warnings as the activity note |
| `run()` raises | `failed` | The error and the traceback, with run secrets removed |
| `StageAbortedError` | `aborted` or `paused` | The state of the scan decides which one |
| `StageAbortedError` after reNgine dispatched the run again | `skipped` | `Superseded by a stage retry.` |
| A new attempt of the stage starts, after a resume or a stall recovery | `skipped` on each older `running` or `paused` row of the stage | `Superseded by a stage retry.` |
| The worker stopped twice during the stage | `failed` | `The worker stopped twice during this stage. Stage not run again.` |
| The target type is not in `applies_to` | `skipped` | `Not applicable to this target type.` |
| `should_run()` is `False` | `skipped` | `Not applicable to this target or configuration.` |

## Registration errors

A stage is not registered by hand. The registry looks at every directory under `stages/` whose name does not start with `_` or `.`. For each one, it does this:

1. It imports `stages.<dir>` and `stages.<dir>.stage`.
2. It collects each concrete `Stage` subclass declared there.
3. It checks the class.
4. It works out the place of the stage in the plan from `depends_on`.

The directory name and the stage `name` can differ. For example, `stages/subdomain/` holds `subdomain_discovery`. The registry skips a directory without a `stage` module and shows no message. If `stage.py` exists and fails to import, the registry skips it and logs `plugin module skipped`.

For a class that is declared wrong, the registry raises `StageRegistrationError` with one of these messages:

| Message | Cause |
|---|---|
| ``<class> must set a `name`.`` | `name` is empty |
| `Duplicate stage name '<name>': <class>.` | Two classes have the same `name` |
| `<name>: unknown phase '<phase>'.` | `phase` is not a `Phase` value |
| `<name>: group must be one of [...]` | `group` is empty or unknown |
| `<name>: role must be one of [...]` | `role` is empty or unknown |
| `<name>: unknown asset kind '<kind>'.` | A `consumes` or `produces` value is not an `AssetKind` |
| `<name>: unknown severity '<severity>'.` | A `finding_severities` value is unknown |
| `<name>: check_of and finding_severities are set together.` | One is set without the other |
| `<name>: a check must produce vulnerabilities.` | A check does not produce `vulnerabilities` |
| `<name>: no transport profile for '<tool>'.` | `transport_tool` has no profile |
| `<name>: check_of must name a stage with a severities field.` | The stage in `check_of` has no `severities` field |
| `<name>: depends_on names unknown stage '<dep>'.` | A name in `depends_on` is not a stage |
| `Stage dependency cycle through '<name>'.` | `depends_on` forms a cycle |

## Vulnerability scan checks { #checks-inside-the-vulnerability-scan }

A support stage that writes its own findings is a check of `vulnerability_scan`. To declare one, set `check_of = "vulnerability_scan"` and `finding_severities`. The severities that the user selects for the vulnerability scan then apply to the stage too. The engine builder lists it with the **Vulnerability scan** stage. While `vulnerability_scan` runs, `Stage.selected_findings` drops the findings that are outside its selected severities. `takeover`, `zone_transfer`, `broken_links`, `name_ownership` and `origin_probe` are checks.

## Registry tests { #tests-that-cover-every-stage }

These tests run against every stage.

| Test | Fails when |
|---|---|
| `tests/pipeline/test_execution_plan.py` | A stage is dispatched twice, starts before a stage it depends on, or runs in the same step as a stage that consumes what it produces |
| `tests/pipeline/test_stage_knobs.py` | Nothing reads a config field, a field has the name of a transport setting (`rate`, `threads`, `timeout`, `retries`, `dns_threads`, `dns_timeout`), or a stage that sends traffic with a tool declares no `transport_tool` |
| `tests/pipeline/test_stage_counts.py` | A count key that a stage reports has no label |
| `tests/pipeline/test_check_severities.py` | A support stage writes findings and is not in the `CHECKS` set |

## Ship the stage

reNgine has no plugin directory. The registry imports stages from the `stages` package inside the images, so a new stage needs images built from the checkout.

- To install from a checkout, install the instance with `install.sh --build`, as described in [Build from source](../pentesters/install.md#build-from-source).
- To roll out a change, update the checkout and run the installer again, as described in [Update a source install](../pentesters/update.md#source-installs). `rengine update` refuses a source install.
- To pull the images from a registry, push the three images under one prefix at the release tag. Then pass the prefix with `--image`, as described in [Change the image registry](../pentesters/update.md#image-registries).

## Where to go next

- [Write a tool wrapper](write-a-tool-wrapper.md): the wrapper for the binary that a stage calls.
- [Stages](../reference/stages/index.md): the generated reference of every stage, built from the same registry.
- [Scan engines and intensity](../pentesters/scan-engines.md): how a user turns a stage on and sets its fields.
