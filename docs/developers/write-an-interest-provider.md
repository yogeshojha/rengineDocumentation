---
title: Write an exposure provider
description: An exposure provider is a Python class that adds a reason for reNgine to flag a web asset on the **Exposures** page. It returns a reason and a weight for each web asset it flags.
layout: pane
sources:
  - interest/base.py
  - interest/context.py
  - interest/registry.py
  - interest/presets.py
  - interest/providers/correlation/provider.py
  - interest/providers/rules/provider.py
  - interest/providers/ai/provider.py
  - shared/definitions/interest.py
  - shared/services/interest.py
  - shared/models/interest.py
  - worker/app/tasks/interest.py
  - worker/app/orchestrator/finalize.py
  - stages/base.py
  - api/app/api/v1/interest.py
  - api/app/services/interest.py
  - frontend/src/lib/config/interest.ts
  - frontend/src/lib/types/interest.ts
  - tests/pipeline/test_exploited_software.py
revised: 2026-12-06
---
A provider is one `InterestProvider` subclass under `interest/providers/`. In the code, exposures are called interest.

The registry finds the class and runs it with the other providers, sorted by `order`. A provider returns signals. A signal gives one web asset a reason and a weight. reNgine adds up the weights to get the exposure score of the web asset. [Exposures](../pentesters/exposures.md) explains the score from the user's side.

reNgine comes with three providers.

| Provider | Order | Sources | Signals |
|---|---|---|---|
| `rules` | 10 | `keyword`, `rule` | One for each web asset that matches an enabled saved rule or keyword list, at most 500 per rule |
| `correlation` | 20 | `correlation` | Network outlier, rare technology, outside the edge, distinct application, known exploited software, and new as a booster |
| `ai` | 30 | `ai` | What a model thinks of each web asset that answered. It runs only when AI is set up and the feature is allowed. |

| Path | Content |
|---|---|
| `interest/providers/<name>/provider.py` | The `InterestProvider` subclass |
| `interest/providers/<name>/__init__.py` | The package marker |
| `interest/base.py` | `InterestProvider`, `RawSignal` |
| `interest/context.py` | `InterestContext`, `HostRow` |
| `interest/registry.py` | Discovery: `providers()` |
| `interest/presets.py` | The saved rules that a fresh install comes with. The `rules` provider reads them. |
| `shared/definitions/interest.py` | Sources, kinds and their weights, bands and limits. `frontend/src/lib/config/interest.ts` and `frontend/src/lib/types/interest.ts` repeat the same values. |
| `shared/services/interest.py` | `evaluate()`, which runs the providers, removes the signals that should not be kept, writes `interest_signals` and adds up the score |
| `worker/app/tasks/interest.py` | The tasks `evaluate_scan`, `evaluate_live` and `refresh_project` |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add a provider

The pane shows the `correlation` provider as the example for each step.

1. **Create the directory.** Add `interest/providers/<name>/__init__.py` and `interest/providers/<name>/provider.py`. <span class="rn-ref" data-tab="Provider class">Shown in the pane</span>
2. **Declare the source.** The source says which provider a signal came from. In `shared/definitions/interest.py`, add a member to `InterestSource` and add its `SOURCE_LABELS` and `SOURCE_HELP` entries. Add the same value to `INTEREST_SOURCE` in `frontend/src/lib/types/interest.ts`. A source is at most 16 characters. <span class="rn-ref" data-tab="Source and kind">Shown in the pane</span>
3. **Declare the kinds.** A kind is the reason a web asset is flagged, such as **Outside the edge**. Each kind has a weight. [Exposures](../pentesters/exposures.md#reasons) lists the reasons that come with reNgine. Use an existing `InterestKind` when one fits. If none fits, add a member with a `KindSpec` that has a label, help, weight and tone. Then add it to the `InterestKind` enum and to `KIND_ICONS` in `frontend/src/lib/config/interest.ts`. <span class="rn-ref" data-tab="Source and kind">Shown in the pane</span>
4. **Declare the provider.** Subclass `InterestProvider` and set `name`, `source`, `title` and `order`. Set `emits` if the provider writes more than one source, and `requires_ai` if it calls a model. <span class="rn-ref" data-tab="Provider class">Shown in the pane</span>
5. **Write `evaluate`.** Read the web assets of the run with `ctx.session`. Filter on `ctx.scan.id` and on `is_excluded` false. Yield one `RawSignal` for each web asset and reason, and set its weight with `kind_weight(kind)`. Override `available(ctx)` when the provider needs something before it can run, such as a service that must be set up. <span class="rn-ref" data-tab="Provider class">Shown in the pane</span>
6. **Restart and check the registry.** The api reloads by itself. The worker that runs evaluations does not, so restart `worker-default`. <span class="rn-ref" data-tab="Check">Shown in the pane</span>
7. **Judge a run again.** `POST /api/v1/interest/scan/{scan_id}/judge` queues a new evaluation of an existing run with every provider. The endpoint needs the **AI** feature. Without it, it answers `403` with `AI is not granted to this account.` Read the result with `POST /api/v1/interest/scan/{scan_id}` and filter on your new source. <span class="rn-ref" data-tab="HTTP API">Shown in the pane</span>
8. **Test it.** Add test data for a run, build an `InterestContext` and check the signals that the provider returns. <span class="rn-ref" data-tab="Test">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Interest provider</b><span>interest/providers/correlation/</span></div>

/// tab | Provider class
<div class="rn-pane-label">interest/providers/correlation/provider.py, shortened</div>

```python
from collections.abc import Iterable

from sqlalchemy import bindparam, text

from interest.base import InterestProvider, RawSignal
from interest.context import InterestContext
from shared.definitions.interest import (
    EDGE_MAJORITY,
    MAX_EVIDENCE,
    MIN_ESTATE_FOR_RARITY,
    InterestKind,
    InterestSource,
    kind_weight,
)

CAP = 300

class CorrelationProvider(InterestProvider):
    name = "correlation"
    source = InterestSource.CORRELATION.value
    title = "Correlation"
    order = 20

    def evaluate(self, ctx: InterestContext) -> Iterable[RawSignal]:
        yield from self._guard(self._network, ctx)
        yield from self._guard(self._edge, ctx)
        ...

    def _guard(self, fn, ctx: InterestContext) -> list[RawSignal]:
        try:
            return list(fn(ctx))
        except Exception:
            ctx.session.rollback()
            logger.warning("correlation signal failed", exc_info=True)
            return []

    def _rows(self, ctx: InterestContext, sql: str, **params):
        stmt = text(sql).bindparams(bindparam("sid", ctx.scan.id), **params)
        return ctx.session.execute(stmt).all()

    def _signal(self, row, kind: str, reason: str, evidence: str) -> RawSignal:
        return RawSignal(
            subdomain_id=row.id,
            host=row.name,
            source=InterestSource.CORRELATION.value,
            key=kind,
            kind=kind,
            weight=kind_weight(kind),
            label=self.title,
            reason=reason,
            evidence=evidence[:MAX_EVIDENCE],
        )

    def _edge(self, ctx: InterestContext) -> Iterable[RawSignal]:
        rows = self._rows(
            ctx, _EDGE_SQL, min_estate=MIN_ESTATE_FOR_RARITY,
            majority=EDGE_MAJORITY, cap=CAP,
        )
        for row in rows:
            share = round(100 * row.behind / row.estate) if row.estate else 0
            reason = (
                f"Answers directly. {share}% of the {row.estate} responding "
                "web assets are behind a CDN."
            )
            yield self._signal(
                row, InterestKind.UNPROTECTED_EDGE.value, reason, "not is:cdn"
            )
```

<div class="rn-pane-label">interest/providers/ai/provider.py, a precondition</div>

```python
class AIProvider(InterestProvider):
    name = "ai"
    source = InterestSource.AI.value
    title = "AI"
    requires_ai = True
    order = 30

    def available(self, ctx: InterestContext) -> bool:
        return ctx.ai is not None and ctx.ai.allows(FEATURE)
```
///

/// tab | Source and kind
<div class="rn-pane-label">shared/definitions/interest.py</div>

```python
class InterestSource(StrEnum):
    KEYWORD = "keyword"
    RULE = "rule"
    CORRELATION = "correlation"
    AI = "ai"

SOURCE_LABELS: dict[str, str] = {
    ...
    InterestSource.CORRELATION.value: "Correlation",
}

SOURCE_HELP: dict[str, str] = {
    ...
    InterestSource.CORRELATION.value: "Stands out from the rest of this estate.",
}

KINDS: tuple[KindSpec, ...] = (
    ...
    KindSpec(
        InterestKind.UNPROTECTED_EDGE.value,
        "Outside the edge",
        "Answers directly while the rest of this estate sits behind a CDN.",
        20,
        TONE_INFO,
    ),
)
```

<div class="rn-pane-label">frontend/src/lib/types/interest.ts</div>

```typescript
export const INTEREST_SOURCE = {
	KEYWORD: 'keyword',
	RULE: 'rule',
	CORRELATION: 'correlation',
	AI: 'ai'
} as const;
```
///

/// tab | Check
<div class="rn-pane-label">restart and print the registry</div>

```bash
docker compose restart worker-default
docker compose exec -T api /app/.venv/bin/python -c \
  "from interest.registry import providers; print([(p.name, p.sources()) for p in providers()])"
```

<div class="rn-pane-label">output</div>

```text
[('rules', ('keyword', 'rule')), ('correlation', ('correlation',)), ('ai', ('ai',))]
```
///

/// tab | HTTP API
<div class="rn-pane-label">judge a run again</div>

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar -X POST "$RENGINE/api/v1/interest/scan/$SCAN/judge"
```

<div class="rn-pane-label">response · 202</div>

```json
{ "status": "queued" }
```

<div class="rn-pane-label">read the exposures of one source</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/interest/scan/$SCAN" \
  -H "Content-Type: application/json" \
  -d '{"sources": ["correlation"], "limit": 20}'
```

<div class="rn-pane-label">response · 200, one row</div>

```json
{
  "host": "legacy.example.com",
  "score": 20,
  "band": "notable",
  "kinds": ["unprotected_edge"],
  "sources": ["correlation"],
  "signals": [{
    "source": "correlation",
    "kind": "unprotected_edge",
    "kind_label": "Outside the edge",
    "label": "Correlation",
    "reason": "Answers directly. 92% of the 48 responding web assets are behind a CDN.",
    "evidence": "not is:cdn",
    "weight": 20,
    "judgement": false
  }],
  …
}
```
///

/// tab | Test
<div class="rn-pane-label">tests/pipeline/test_exploited_software.py, shortened</div>

```python
import pytest

from interest.context import InterestContext
from interest.providers.correlation.provider import CorrelationProvider
from shared.definitions.interest import InterestKind
from shared.models.scan import Scan

pytestmark = pytest.mark.pipeline

async def _signals(estate, scan: str) -> list:
    def run(session):
        row = session.get(Scan, estate.scans[scan])
        ctx = InterestContext(session=session, scan=row)
        return list(CorrelationProvider()._exploited(ctx))

    return await estate.session.run_sync(run)

async def test_a_catalogued_product_is_flagged(estate, now):
    await _seed(estate, now, [TOMCAT])
    await _kev(estate, "CVE-2016-8735", "Apache", "Tomcat", ransomware=True)

    signals = await _signals(estate, "run")

    assert len(signals) == 1
    assert signals[0].kind == InterestKind.EXPLOITED_SOFTWARE.value
    assert "Version not identified" in signals[0].reason
```
///

</div>
</div>

## Provider attributes

Only `evaluate` is required, but reNgine ignores a provider without a `name`.

| Attribute | Default | Meaning |
|---|---|---|
| `name` | `""` | The provider id. reNgine ignores a class with an empty `name`. |
| `source` | `""` | The `InterestSource` that the provider writes |
| `emits` | `()` | Every source that the provider writes, when there is more than one. `sources()` returns `emits`, or `(source,)`. |
| `title` | `""` | The label that reNgine writes on its signals |
| `requires_ai` | `False` | The provider calls a model. reNgine skips it when an evaluation runs without AI. |
| `order` | `50` | The run order. Lower numbers run first. |
| `available(ctx)` | `True` | When it returns `False`, reNgine skips the provider for this evaluation |
| `evaluate(ctx)` | required | Yields `RawSignal` objects |
| `warnings` | none | An optional `list[str]` on the instance. After `evaluate`, `_collect` in `shared/services/interest.py` reads it from every provider that ran and adds it to the evaluation result. When the list is not empty, the `evaluate_scan` task logs it as `interest evaluation partial`. The `rules` provider fills it when a rule matched more web assets than its cap of 500. The warning includes the name of the rule. |

## RawSignal

Each signal that a provider returns is a `RawSignal`. It has these fields.

| Field | Content |
|---|---|
| `subdomain_id` | The web asset row |
| `host` | Its name |
| `source` | An `InterestSource` value |
| `key` | The id of the reason inside the source. A web asset has one signal for each `(source, key)`. |
| `kind` | An `InterestKind` value |
| `weight` | The points that the signal adds to the score. `kind_weight(kind)` returns the weight of the kind. |
| `label` | A short label, stored up to 80 characters |
| `reason` | One sentence |
| `evidence` | The fact behind the reason, up to `MAX_EVIDENCE`, 300 characters |
| `rule_id` | The saved rule, for the `rules` provider |
| `model`, `prompt_version` | The model, for the `ai` provider |
| `booster` | When set, the signal adds weight but never flags a web asset by itself |

## The context

reNgine calls `evaluate(ctx)` with an `InterestContext`. The table lists its members. When the evaluation runs with AI, `ctx.ai` holds the configuration from [AI providers](../pentesters/ai-providers.md).

| Member | Content |
|---|---|
| `ctx.session` | A sync `Session` on the worker |
| `ctx.scan` | The run that reNgine is judging |
| `ctx.rules` | The enabled saved rules of the instance and the project |
| `ctx.ai` | The AI configuration, or `None` |
| `ctx.now` | The evaluation time |
| `ctx.answered_hosts` | The web assets of the run that have an HTTP status, without the excluded ones, as `HostRow(id, name, http_status, page_title, tech)` |
| `ctx.judgeable()` | `answered_hosts` with at most 3 per response shape and at most 1,500 in all |

## When providers run

The `interest` package is mounted into the api and the worker. Evaluation runs on the worker. The table lists the tasks that run providers, when each one runs and which providers it runs.

| Task | When | Providers |
|---|---|---|
| `evaluate_live` | During a run, after web assets are written, at most once every 90 seconds | `keyword` and `rule` sources only |
| `evaluate_scan` | When a run completes, followed by the digest notification. reNgine does not run it at the end of a focused run or a failed run. Also on `POST /api/v1/interest/scan/{scan_id}/judge`. | Every provider, with AI |
| `evaluate_scan` without AI | When someone reads the exposures of a finished run and the saved rules changed after its last evaluation | Every provider except those with `requires_ai` |
| `evaluate_scan` without AI | When a dismissed exposure is restored, on the newest completed run of its target that is not a focused run | Every provider except those with `requires_ai` |
| `refresh_project` | After a saved rule is created, changed or deleted, for the 25 most recent completed runs of the project whose rules changed | Every provider except those with `requires_ai` |

`evaluate_live` starts each time a stage writes web assets, see [Write a stage](write-a-stage.md#writing-results). [Notifications](../pentesters/notifications.md) describes the digest that follows `evaluate_scan`.

`evaluate()` runs the providers in order. It skips a provider when `available(ctx)` returns `False`. When a provider raises an error, reNgine logs `interest provider failed`, skips the provider and keeps its earlier signals. For every provider that ran, reNgine deletes the earlier signals of its sources for the run and writes the new ones.

Before reNgine writes the signals, it removes some of them and limits the rest:

- reNgine drops a signal when the user dismissed that kind on that web asset for the target. It also drops every signal on a dismissed web asset.
- reNgine does not flag a web asset that has only booster signals.
- For each web asset, reNgine keeps one signal for each `(source, key)`, highest weight first, and at most 8 signals.
- reNgine keeps every weight between 0 and 100.

The score of a web asset is the sum of the weights of its signals, with a maximum of 100. The score decides the band. [Exposures](../pentesters/exposures.md#score-and-band) explains the bands.

| Band | Score |
|---|---|
| Critical | 55 and above |
| High | 30 to 54 |
| Notable | 1 to 29 |

## Kinds and weights

One kind with a weight of 30 is enough to put a web asset in the High band.

| Kind | Label | Weight |
|---|---|---|
| `admin_interface` | Administrative interface | 30 |
| `exposed_content` | Exposed content | 30 |
| `takeover_risk` | Takeover risk | 30 |
| `developer_tooling` | Developer tooling | 28 |
| `remote_access` | Remote access | 28 |
| `exploited_software` | Known exploited software | 28 |
| `no_authentication` | No authentication | 26 |
| `diagnostic` | Diagnostic output | 26 |
| `sensitive_service` | Sensitive service | 26 |
| `ai_service` | AI service | 26 |
| `business_system` | Business system | 24 |
| `legacy` | Legacy | 22 |
| `non_production` | Non-production | 20 |
| `unprotected_edge` | Outside the edge | 20 |
| `internal_naming` | Internal naming | 18 |
| `network_outlier` | Network outlier | 18 |
| `rare_technology` | Rare technology | 16 |
| `certificate_anomaly` | Certificate anomaly | 14 |
| `rare_identity` | Distinct application | 14 |
| `other` | Other reason | 12 |
| `newly_appeared` | New | 10 |

`GET /api/v1/interest/catalog` returns the kinds, the sources, the bands and the maximum score.

## Provider discovery { #registration-error }

A provider needs no registration call. The registry looks at every directory under `interest/providers/` whose name does not start with `_` or `.`. For each one it imports `interest.providers.<dir>` and `interest.providers.<dir>.provider`. It creates each concrete `InterestProvider` subclass that has a `name`. Then it sorts the providers by `order`, then by `name`.

If two classes have the same `name`, the registry raises `ProviderRegistrationError` with `Two providers claim the name '<name>'.` If a module fails to import, the registry skips it and logs `plugin module skipped`.

## Where to go next

- [Write a stage](write-a-stage.md#writing-results): how a stage writes web assets, which starts the live evaluation.
- [AI providers](../pentesters/ai-providers.md): the configuration that `ctx.ai` holds, for a provider that calls a model.
- [Notifications](../pentesters/notifications.md): the digest that reNgine sends after an evaluation finishes.
