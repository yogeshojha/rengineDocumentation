---
title: Write a report section
description: A report section is one block of a reNgine report, such as a table of addresses or a page of text. This page documents the Section class, the config helpers and the render context.
layout: pane
sources:
  - reports/base.py
  - reports/config.py
  - reports/registry.py
  - reports/sections/ip_addresses/section.py
  - reports/sections/ip_addresses/section.html
  - reports/sections/custom_text/section.py
  - reports/render/document.py
  - reports/render/env.py
  - reports/render/text.py
  - reports/templates/section.html
  - reports/pipeline.py
  - reports/presets.py
  - reports/narrate/base.py
  - reports/themes/
  - reports/theme_store.py
  - shared/definitions/reports.py
  - api/app/services/report.py
  - worker/app/tasks/reports.py
  - tests/api/test_report_config.py
revised: 2026-12-06
---

reNgine comes with 30 sections. A section is one `Section` subclass and one HTML template under `reports/sections/`. The registry imports it, and the section appears in the report builder with a form that reNgine builds from the section's config model. The worker renders the section in the Celery task `app.tasks.reports.generate`. [Reports and exports](../pentesters/reports.md) describes the builder.

| Path | What it holds |
|---|---|
| `reports/sections/<name>/section.py` | The `Section` subclass and its config model |
| `reports/sections/<name>/section.html` | The Jinja template of the section body |
| `reports/base.py` | `Section`, `RenderContext` |
| `reports/config.py` | `SectionConfig` and the field helpers |
| `reports/registry.py` | Finds and checks sections. Also `SectionSpec` and `catalog()`. |
| `reports/render/document.py` | Runs the sections, numbers them and builds the table of contents |
| `reports/render/env.py` | The Jinja environment, with its filters and chart globals |
| `reports/templates/` | `document.html`, the `section.html` wrapper, `macros.html`, `base.css` |
| `reports/data/source.py` | `ReportSource`, the rows a section reads |
| `reports/analysis/` | `build_brief()`, which builds the `ReportBrief` that all sections share |
| `reports/narrate/` | `Narrator`, with a deterministic implementation and an AI implementation |
| `reports/themes/*.yaml` | The themes: `blueprint`, `consulting`, `editorial`, `midnight`, `noir`, `terminal`. `DEFAULT_THEME` in `shared/definitions/reports.py` is `midnight`. `reports/theme_store.py` loads it when a report sets no theme, or sets one that no longer exists. |
| `reports/presets.py` | The report templates that reNgine adds to each project |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add a section

The pane shows the **Addresses** section, `ip_addresses`, as an example for each step.

1. Add `reports/sections/<name>/` with `section.py` and `section.html`. <span class="rn-ref" data-tab="Section class">Shown in the pane</span>
2. Subclass `SectionConfig` for the settings. Build each field with a helper from `reports/config.py`: `text`, `paragraph`, `flag`, `limit`, `choice`, `multi` or `columns`. The report builder makes the form from the model's JSON schema, and the API uses the same schema to check submitted values. <span class="rn-ref" data-tab="Section class">Shown in the pane</span>
3. Subclass `Section` and set `name`, `title`, `description`, `group`, `order` and `config_model`. Set `requires` to the [result dimensions](../pentesters/attack-surface.md#the-seven-dimensions) the section reads. reNgine offers the section only when one of them was scanned. `Section.available(ctx)` makes that check and can be overridden. <span class="rn-ref" data-tab="Section class">Shown in the pane</span>
4. Write `build`. Read rows from `ctx.data`, facts from `ctx.brief` and written text from `ctx.narrator`. Return the variables the template needs. Return `None` to leave the section out of this report. <span class="rn-ref" data-tab="Section class">Shown in the pane</span>
5. Write the template. `section.html` renders the body only. The wrapper adds the heading, the number and the anchor. The template can use `ctx`, `cfg` and the variables that `build` returned. <span class="rn-ref" data-tab="Template">Shown in the pane</span>
6. A preset is a report template that comes with reNgine. To include the section in one, add it to the preset's `sections` in `reports/presets.py`, with its config. [Reports and exports](../pentesters/reports.md#templates) lists these templates. A section that is in no preset is still available through **Add section** in the builder. <span class="rn-ref" data-tab="Preset">Shown in the pane</span>
7. Restart `worker-default`. The api reloads by itself, and the worker that renders reports does not. Then read the section's entry in `GET /api/v1/reports/catalog`. <span class="rn-ref" data-tab="Check">Shown in the pane</span>
8. `tests/api/test_report_config.py` builds the default config of every section, including a new one. Add tests for the bounds and options of the section. <span class="rn-ref" data-tab="Test">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Report section</b><span>reports/sections/ip_addresses/</span></div>

/// tab | Section class
<div class="rn-pane-label">reports/sections/ip_addresses/section.py</div>

```python
from reports.base import RenderContext, Section
from reports.config import SectionConfig, flag, limit
from shared.definitions.reports import SectionGroup
from shared.definitions.surface import SurfaceDimension

class IpAddressesConfig(SectionConfig):
    max_rows: int = limit(60, title="Rows shown", minimum=5, maximum=2000)
    show_ptr: bool = flag(False, title="Show reverse DNS")
    show_hosts: bool = flag(True, title="Show hostnames")
    only_open: bool = flag(False, title="Only addresses with an open port")

class IpAddressesSection(Section):
    name = "ip_addresses"
    title = "Addresses"
    description = "Addresses with network, country and open ports."
    group = SectionGroup.SURFACE.value
    order = 40
    requires = frozenset({SurfaceDimension.IPS.value})
    config_model = IpAddressesConfig

    def build(self, ctx: RenderContext, cfg: IpAddressesConfig) -> dict | None:
        rows = ctx.data.address_rows
        if cfg.only_open:
            rows = [a for a in rows if a.open_ports]
        if not rows:
            return None
        rows = sorted(rows, key=lambda a: (-a.open_ports, a.ip))
        total = len(rows)
        return {
            "rows": rows[: cfg.max_rows],
            "total": total,
            "hidden": max(0, total - cfg.max_rows),
            "show_ptr": cfg.show_ptr,
            "show_hosts": cfg.show_hosts,
            "networks": len({a.asn for a in rows if a.asn}),
            "countries": len({a.country for a in rows if a.country}),
        }
```

<div class="rn-pane-label">reports/sections/custom_text/section.py, a heading from the config</div>

```python
return {
    "title": cfg.heading,
    "body": cfg.body,
    "callout": cfg.style != "plain",
    "kind": kind,
}
```
///

/// tab | Template
<div class="rn-pane-label">reports/sections/ip_addresses/section.html, shortened</div>

```html
<p class="block muted small">{{ total|num }} addresses across {{ networks|num }}
  networks and {{ countries|num }} countries.</p>
<table class="table table--fixed">
  <thead>
    <tr>
      <th style="width:32mm">Address</th><th class="num" style="width:14mm">Ports</th>
      <th style="width:44mm">Network</th><th style="width:14mm">Country</th>
      {% if show_hosts %}<th>Hostnames</th>{% endif %}
    </tr>
  </thead>
  <tbody>
    {% for row in rows %}
    <tr>
      <td class="micro mono-break">{{ row.ip }}</td>
      <td class="num micro">{{ row.open_ports|num }}</td>
      <td class="micro muted wrap">{% if row.asn %}AS{{ row.asn }} {% endif %}{{ row.asn_org|clip(38) }}</td>
      <td class="micro">{{ row.country or '—' }}</td>
      {% if show_hosts %}<td class="micro mono-break wrap">{{ row.hosts[:2]|join(', ')|clip(46) }}</td>{% endif %}
    </tr>
    {% endfor %}
  </tbody>
</table>
{% if hidden %}<p class="micro faint">{{ hidden|num }} further addresses are not listed.</p>{% endif %}
```

<div class="rn-pane-label">reports/templates/section.html, the wrapper</div>

```html
<section class="section {{ 'section--flow' if flow else '' }} section--{{ heading_style }}" id="{{ anchor }}">
  <div class="section__head">
    {% if kicker %}<span class="kicker">{{ kicker }}</span>{% endif %}
    <h1 class="section__title" ...>{{ title }}</h1>
  </div>
  {{ body|safe }}
</section>
```
///

/// tab | Preset
<div class="rn-pane-label">reports/presets.py, shortened</div>

```python
Preset(
    slug="vapt",
    name="Penetration test report",
    description="Scope, methodology, findings with evidence, remediation and appendices.",
    scope=ReportScope.SCAN.value,
    theme="consulting",
    sections=(
        ("cover", {}),
        ("document_control", {}),
        ("contents", {}),
        ("executive_summary", {}),
        ("risk_summary", {}),
        ("attack_paths", {}),
        ("findings_detail", {"max_issues": 100, "show_evidence": True}),
        ("remediation_plan", {}),
        ("methodology", {}),
        ("coverage", {}),
        ("severity_definitions", {}),
        ("signoff", {}),
    ),
),
```
///

/// tab | Check
<div class="rn-pane-label">restart and print the registry</div>

```bash
docker compose restart worker-default
docker compose exec -T api /app/.venv/bin/python -c \
  "from reports.registry import sections; print(list(sections()))"
```

<div class="rn-pane-label">catalog</div>

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar "$RENGINE/api/v1/reports/catalog"
```

<div class="rn-pane-label">response · 200, one entry of sections[]</div>

```json
{
  "name": "ip_addresses",
  "title": "Addresses",
  "description": "Addresses with network, country and open ports.",
  "group": "surface",
  "role": "content",
  "requires": ["ips"],
  "repeatable": false,
  "default_enabled": true,
  "always_available": false,
  "fields": [
    { "name": "max_rows", "label": "Rows shown", "type": "number",
      "default": 60, "minimum": 5.0, "maximum": 2000.0, "launch": false },
    { "name": "show_ptr", "label": "Show reverse DNS", "type": "flag",
      "default": false, "launch": false },
    …
  ],
  "defaults": { "max_rows": 60, "show_ptr": false, "show_hosts": true,
                "only_open": false }
}
```
///

/// tab | Test
<div class="rn-pane-label">tests/api/test_report_config.py, extended</div>

```python
import pytest
from pydantic import ValidationError

from reports.registry import section, sections

def test_every_section_default_is_one_of_its_options():
    for spec in sections().values():
        spec.config({})

def test_rows_below_the_minimum_are_refused():
    spec = section("ip_addresses")
    assert spec is not None
    with pytest.raises(ValidationError):
        spec.config({"max_rows": 1})
```
///

</div>
</div>

## Class attributes

The class must set `name` and `title`. Everything else has a default.

| Attribute | Default | Meaning |
|---|---|---|
| `name` | required | The section id. It is the `section` value of a section entry. It must be unique. |
| `title` | required | The heading of the section, and its label in the builder |
| `description` | `""` | One sentence, shown in the builder |
| `group` | `summary` | `front_matter`, `summary`, `findings`, `surface`, `intelligence` or `appendix`. The builder shows them as **Front matter**, **Summary**, **Findings**, **Attack surface**, **Intelligence** and **Appendices**. |
| `role` | `content` | `content`, or `furniture` for document structure such as the cover, the contents and the sign-off. A template row in the interface lists only its content sections. |
| `order` | `100` | The position inside the group |
| `requires` | empty | Result dimensions. The section is available when at least one of them was scanned. Empty means the section is always available. |
| `launch_fields` | empty | The config fields that the **Generate report** dialog offers |
| `repeatable` | `False` | Whether the section can appear more than once in a report |
| `default_enabled` | `True` | Whether the section is on when a user adds it |
| `in_toc` | `True` | Whether the section is numbered and listed in the contents |
| `page_break` | `auto` | `auto` starts the section on the theme's chapter break. `flow` continues on the same page. |
| `template` | `""` | A template path to use in place of `<name>/section.html`. `template_name()` returns the one that applies. |
| `available(ctx)` | `requires` is empty, or a scan covered one of its dimensions | Override it to decide at render time whether the section has anything to show |
| `config_model` | `SectionConfig` | The settings model |

A section is not registered by hand. The registry looks at every directory under `reports/sections/` whose name does not start with `_` or `.`. For each one, it imports `reports.sections.<dir>` and `reports.sections.<dir>.section`, and collects each concrete `Section` subclass. It sorts sections by group order, then by `order`, then by `title`.

For a class that is declared wrong, the registry raises `SectionRegistrationError` with one of these messages:

- ``<class> must set a `name`.``
- `Duplicate section name '<name>': <class>.`
- `<name>: unknown group '<group>'.`

## Config helpers

Each helper builds one field and sets the control that the report builder shows for it.

| Helper | Field type | Control in the builder |
|---|---|---|
| `text(default, title=, description=, max_length=500)` | `str` | A text input |
| `paragraph(default, title=, description=, max_length=20000)` | `str` | A Markdown editor |
| `flag(default, title=, description=)` | `bool` | A switch |
| `limit(default, title=, description=, minimum=0, maximum=5000)` | `int` | A number input with bounds |
| `choice(default, title=, options={value: label})` | `str` | One option. reNgine refuses a value that is not in the options. |
| `multi(default, title=, options={value: label})` | `list[str]` | Several options. reNgine refuses a value that is not in the options. |
| `columns(default, title=, options={value: label})` | `list[str]` | A column picker |

When a value is not in the options, the error message is `<title> must be one of <values>.`

## Render context { #the-render-context }

`build(ctx, cfg)` receives the `RenderContext` as `ctx` and the checked config as `cfg`.

| Member | What it holds |
|---|---|
| `ctx.spec` | The `ReportSpec`: title, scope, sections, style, branding, narrative options |
| `ctx.data` | `ReportSource`: findings, web asset, address, service and endpoint rows, coverage, certificates, hygiene and domain posture rollups, facets and trends |
| `ctx.brief` | `ReportBrief`: posture score and grade, ranked risks, attack paths, remediation actions, change lines and caveats. reNgine computes it once per report. |
| `ctx.narrator` | `executive_summary`, `risk_narrative`, `remediation_plan`, `surface_narrative`, `attack_path`, `issue_explainer` |
| `ctx.theme` | The theme tokens, already resolved |
| `ctx.now` | The time of the render |
| `ctx.style`, `ctx.branding` | Shortcuts to the style and branding of the spec |
| `ctx.palette`, `ctx.sev(severity)`, `ctx.hue(index)` | Resolved colours for inline SVG |

The narrator writes the text of a report from the brief. When AI is turned on under [AI providers](../pentesters/ai-providers.md), the AI narrator writes from the same brief. If it fails for any reason, reNgine uses the deterministic narrator.

## Rendering { #rendering }

A report is a list of section entries that reNgine renders in order. A report template is a saved list of sections. The `reports` package also comes with seven report templates and six themes. It is mounted into the api and the worker. The api serves the catalog and checks report specs. The worker renders the reports.

`render_html` goes through the section entries of the spec in order.

| Case | Result |
|---|---|
| The entry is disabled | reNgine leaves it out |
| No section has that name | Warning `Unknown section '<name>'.` |
| `available(ctx)` is `False`. By default this happens when none of `requires` was scanned. | reNgine skips it and lists it in `skipped` |
| `build` returns `None` | reNgine skips it and lists it in `skipped` |
| `build` or the template raises | Warning `<title> not rendered.` The error itself goes to the worker log and does not appear in the report. |
| `build` returns a dict | reNgine renders the body template and wraps it |

The renderer reads four keys of the returned dict. It removes them before the template renders:

- `title` replaces the section title, unless the entry has its own title.
- `toc_subs` lists `(title, anchor)` pairs to add to the contents.
- `bare` set to `True` outputs the body without the wrapper.
- `flow` set to `True` continues on the same page, like `page_break = "flow"` does. **Custom text** uses this for its **Start on a new page** switch, with `"flow": not cfg.new_page`.

The anchor of a section is `s<index>-<slug>`. `<index>` is the position of the entry in the section list, from 0, counting disabled entries. `<slug>` is the section name with `_` replaced by `-`. The **Addresses** section at position 5 has the anchor `s5-ip-addresses`.

reNgine renders PDF and HTML from the sections. It writes Markdown and JSON from the brief, so a new section does not appear in them.

## Template environment { #template-environment }

A template can use these filters.

| Filter | What it outputs |
|---|---|
| `num` | A number with thousands separators, or `—` for `None` |
| `date`, `at` | `03 October 2026`, or `03 Oct 2026, 09:12 UTC` |
| `clip(n)` | The text, cut at `n` characters |
| `sev`, `svc` | The labels of a severity and of a service class |
| `plural(word, suffix)` | The word, with `suffix` added when the count is not 1. `suffix` is `s` by default, so `total|plural('address', 'es')` writes `addresses` when `total` is not 1. |
| `md` | Markdown rendered to HTML. Images that are not data URIs are removed. |
| `shot` | A screenshot path as a data URI |
| `pairs` | `(name, count)` pairs for a chart |

A template can also use these chart globals: `donut`, `bars`, `stack_bar`, `dial`, `sparkline`, `cover_art` and `Slice`. Autoescape is on.

The renderer loads only `data:` URIs and `file://` paths under `reports/assets`, `/app/report-fonts` and `/app/scan_media`. [How reNgine works](architecture.md#where-state-lives) lists the volume of each path. WeasyPrint does not resolve `var()` inside inline SVG attributes, so a chart takes its colours from `ctx.palette`, `ctx.sev()` and `ctx.hue()`.

## Section list validation { #validation }

reNgine checks the section list in four places: a report request, a page estimate, creating a template and updating a template. When it refuses the list, it answers `400` with one of these messages:

| Message | Cause |
|---|---|
| `A report may hold at most 60 sections.` | More than 60 entries |
| `Unknown section '<name>'.` | No section has that name |
| `'<title>' can only appear once in a report.` | A section that is not `repeatable` appears twice |
| `<title>: <error>` | The config of the entry does not pass the section's model |

To estimate the page count, reNgine reads the config of each section. A section with a `max_rows` field counts 42 rows per page. `findings_detail`, `appendix_assets` and `screenshots` have their own rules. Any other section counts as one page.

## Where to go next

- [AI providers](../pentesters/ai-providers.md): the AI narrator that a section reads text from.
- [How data is stored](data-model.md): the result tables that `ReportSource` reads.
- [Tests and CI](tests-and-ci.md): how to run `tests/api/test_report_config.py` with the rest of the suite.
