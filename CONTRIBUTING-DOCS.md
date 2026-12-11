# Writing rengine.wiki

Authoring guide for the reNgine documentation site. This file is not published.

## Stack and commands

MkDocs 1.6.1 with Material for MkDocs 9.7.7, Python only, no Node build step.

| Command | Effect |
|---|---|
| `make serve` | Regenerates the reference and serves the site on `http://127.0.0.1:8008` |
| `make gen` | Writes the generated reference pages from `data/` |
| `make build` | `mkdocs build --strict` into `site/` |
| `make lint` | Checks every page against the copy rules |
| `make check` | `build`, `lint` and the link check |
| `make snapshot` | Refreshes `data/repo.json` from a reNgine checkout at `../rengine` |

`hooks/rengine.py` adds the page metadata block, the Markdown copy of every page, `llms.txt` and `llms-full.txt`. `overrides/` holds the theme templates. `docs/assets/stylesheets/rengine.css` and `docs/assets/javascripts/rengine.js` hold the styling and the pane behaviour.

A running `make serve` rebuilds pages when templates, styles or data change, but it keeps the `hooks/rengine.py` it imported at start. After editing the hook, restart `make serve`, or the served pages keep the old behaviour, for example home-page links that point at `.` and empty step text.

## Front matter

Every page starts with front matter. The build fails on a page without `title`, `description`, `sources` or `revised`.

```yaml
---
title: Run a scan
description: A scan runs a scan engine, or a custom stage selection, against one target at one intensity.
layout: pane
sources:
  - frontend/src/lib/components/scans/launch/launch-dialog.svelte
  - api/app/api/v1/scans.py
revised: 2026-10-03
---
```

| Key | Use |
|---|---|
| `title` | The page title. The template renders it as the H1. A page body has no `# ` heading. |
| `description` | One or two declarative sentences. Rendered as the lede under the title and used for the entry in `llms.txt`. Backticks and `**bold**` render. Do not repeat it as the first paragraph. The whole, or its first sentence when the whole is longer than 160 characters, is the `<meta name="description">`. |
| `summary` | Optional, at most 160 characters. The `<meta name="description">` and link preview text for a page whose description's first sentence is itself longer than 160 characters. The hook warns, and the strict build fails, on a page that needs one and has none. |
| `sources` | Repository paths in `yogeshojha/rengine`, relative to the root. `path:line` and `path:start-end` link to lines. A path ending in `/` links to a directory. A path with the prefix `docs:` names a file of this documentation repository, for example `docs:hooks/rengine.py`. |
| `revised` | The date of the last factual review, `YYYY-MM-DD`. |
| `layout` | `pane` for a task page, an API operation page or an MCP page. Omit for every other page. `pane` hides the table of contents. |
| `endpoint` | API operation pages: `POST /api/v1/subdomains/search`. Rendered under the title. |
| `generated` | Generated pages only: the script that wrote the page. |
| `nav_order` | Generated pages in a directory listed in the nav as `reference/stages/`. |

## Page types

| Type | Layout | Examples |
|---|---|---|
| Task | `pane` | Run a scan, Burp Suite connector, Connect an MCP client |
| API operation | `pane` | Search web assets |
| MCP page | `pane` | Recipes, Connect an MCP client |
| Concept, install, administration | full width, table of contents on the right | Install reNgine, Security model |
| Reference | full width | Query language fields, Stages |

## Writing rules

`VOICE.md` at the root of this repository is the voice of the site. Read it first. In short: say what the thing is in the first sentence, use short common words and short sentences, explain every special word, and keep every fact.

- **Talk to the reader as "you".** The reader may be new to security tools. Write so they understand every sentence the first time.
- **Start with what the feature is.** A page opens with one short paragraph: what the feature is or what the page helps you do, why you would use it, with one small example, and where it is in reNgine, as a link. No scene-setting and no clever first line. `docs/pentesters/candidate-targets.md` is the model.
- **Connect the page.** Link in prose to the page that produces this page's input and to the page the reader goes to next, where the reader needs them. End every page except a section landing page with `## Where to go next`: two to four bullets, `- [Page](path.md): what you do there next.`
- **No tours.** A page exists for a feature with a purpose, not for a screen. The sidebar, the dashboard, the command palette and the target page have no page of their own; their labels are named where a task uses them.
- **Use everyday words.** Use, run, set up, connect, find, send, check. Avoid machine words such as operate, drive, record, ingest, fold, surface, emit or ceiling, unless you explain them.
- **Explain reNgine terms on first use.** Do it in plain words, for example: "A scan context holds the login headers, scope rules and rate limits for a target, so you set them once and every scan uses them."
- **Say who does what.** Use the active voice and one idea per sentence: "reNgine sends the request to Burp", not "The request is sent".
- **Show an example.** A query, a command or a screen does more than an abstract description.
- **Stay accurate.** Every fact, number, label and limit stays exactly as verified in the code. A friendlier sentence must not change what is true, and a fact that cannot be verified is left out.
- **Introduce tables.** Keep tables of limits, flags and fields, and introduce each one with a sentence that says why you would look at it.
- **No hype.** Not powerful, seamless, robust, cutting-edge, best-in-class, game-changing or amazing. Not "simply", "just" or "easily", which make the reader feel slow when something does not work. No exclamation marks and no emoji.
- **No arguing.** Do not argue for reNgine or compare it with other tools. Saying what a feature is good for is not arguing; it is the point of the page.
- **Bold interface labels** exactly as the interface prints them. Verify each label in `frontend/src`.

### Before and after

| Before | After |
|---|---|
| reNgine 3.0 documentation | reNgine 3.0 |
| Install and operate reNgine, query the attack surface, and drive it from the HTTP API or an MCP client. | Everything you need to install reNgine, scan your targets, find what matters in the results, and connect reNgine to Burp Suite, your own scripts and your AI agents. |
| A finding opens in Burp Repeater with the request nuclei sent. Requests repeated in Burp return to reNgine as endpoints with `source:proxy`. | Burp Suite and reNgine now work together. Send a finding to Burp Repeater in one click and test it by hand, starting from the exact request nuclei sent. What you find in Burp comes back to reNgine as endpoints, so your manual testing and your scans stay in one place. |
| The connector is a Burp Suite extension paired with one connection in a reNgine project. | The connector is a small Burp Suite extension. Load it in Burp, paste in a token from reNgine, and the two stay connected while you work. |
| Intensity sets the request rate of every tool. | Intensity decides how hard reNgine hits your target. Use Passive when you must not send any traffic, Normal for most scans, and Aggressive when you own the target and want results faster. |

`make lint` checks the mechanical rules: banned words, emoji, exclamation marks and retired nouns. `python3 scripts/lint_copy.py <file>` checks one file. Reading the page aloud checks the rest.

`make lint` enforces the mechanical part of these rules. `python3 scripts/lint_copy.py <file>` checks one file.

### Glossary

| Term | Meaning | Never |
|---|---|---|
| target | What a user adds: a domain, IP address, CIDR range, URL or ASN | |
| web asset | A probed host name recorded by a scan | host, web host, live host, subdomain, for the probed row |
| address | An IP address | |
| service | One `ip:port` | |
| endpoint | A URL | |
| finding | One result of a check on one asset | |
| check | Findings grouped by the check that produced them, the **Checks** view | issue, for the group of findings |
| exposure | A saved rule over the attack surface and the rows that match it | |
| scan, run | A scan is launched. Each execution of it is a run. | |
| scan engine | A saved stage selection with settings and an intensity | |
| scan context | Saved scope, authentication, rate limits and proxy for a run | |
| schedule | A recurring launch | |
| stage | One unit of the pipeline | |

"Passive" has three meanings. Keep them apart: the Passive preset (a stage selection in an engine), passive intensity (a run-level switch) and stage names such as `passive_ports`.

## The pane

A task page puts the prose on the left and a sticky dark pane on the right. The pane shows the same task as code, one tab per surface: **HTTP API** and **MCP**, plus **curl**, **Python** or **Telegram** where they apply. The pane holds code only. Do not draw the interface in it; the prose describes the interface with its bold labels.

```markdown
<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Start a scan

1. **Open the launch dialog.** Select **New scan** on the **Scans** page.
2. **Add the targets.** Type a domain in **Targets**. <span class="rn-ref" data-tab="HTTP API" data-mark="targets">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Launch dialog</b><span>example.com</span></div>

/// tab | HTTP API
<div class="rn-pane-label">request</div>

```bash
curl -b jar -X POST "$RENGINE/api/v1/scans/batch?project_id=$PROJECT" ...
```
///

/// tab | MCP
<div class="rn-pane-label">tools/call</div>

```json
{ "name": "start_scan", "arguments": { "target": "example.com" } }
```
///

</div>
</div>
```

Rules:

- The wrapper is `div.rn-split` holding `div.rn-prose` and `div.rn-pane`, each with the `markdown` attribute. A page may hold several splits, one per task.
- Tabs use `pymdownx.blocks.tab`: `/// tab | Label` on its own line, the content, then `///`. Consecutive tabs form one tab set. The indented `===` syntax of `pymdownx.tabbed` cannot hold raw HTML and is not used.
- An ordered list in `rn-prose` renders as numbered steps. The first `**bold**` run of a step is its title.
- A step that refers to the pane ends with `<span class="rn-ref" data-tab="<tab label>" data-mark="<name>">Shown in the pane</span>`. Selecting or scrolling to the step selects that tab.
- `div.rn-pane-head` names the view and its scope. `div.rn-pane-label` labels a block inside a tab, such as `request` or `response · 200`.
- On screens narrower than 1,056 pixels the pane stacks under the prose.

## Inline elements

| Element | Markup |
|---|---|
| Reach tag | `<span class="rn-tag passive">Passive</span>`, `<span class="rn-tag active">Active</span>` |
| Severity chip | `<span class="rn-sev critical">critical</span>`, also `high`, `medium`, `low`, `info` |
| Query chip | `` `tech:jenkins is:live`{ .rn-q } ``. Field names are coloured. |
| Keys | `++ctrl+k++` or `<kbd>Ctrl</kbd>` |
| Count | `{{ counts.stages }}`. Keys are computed by `hooks/rengine.py` from `data/`: `query_dimensions`, `query_fields`, `query_flags`, `stages`, `steps`, `mcp_tools`, `mcp_capabilities`, `api_paths`, `api_operations`, `api_tags`, `cli_commands`, `installer_flags`, `env_variables`, `chat_commands`, `pinned_tools`. |
| Section index | `{{ section_index }}` on a line of its own, in a section landing page, expands to one table per group of the section with each page and its `description`. |

## Callouts

Three kinds only: `note`, `warning`, `danger`. An empty title shows no title line.

```markdown
!!! note ""
    Passive intensity is a run-level switch. The Passive preset is a stage selection.

!!! danger "SECRET_KEY"
    Rotating SECRET_KEY makes stored secrets and two-factor secrets unreadable.
```

## Links

Link to pages by their source path: `[Run a scan](run-a-scan.md)`, `[Stages](../reference/stages/index.md)`. The build fails on a broken link or anchor.

## Generated pages

Pages under `docs/reference/` that carry `generated:` front matter are written by `scripts/gen_*.py` from `data/`. Edit the generator or the data, then run `make gen`. `data/README.md` names the dump script and the command that refreshes each snapshot.

## Redirects

`extra.redirects` in `mkdocs.yml` maps an old path to a page. The hook writes a page at the old path that sends the browser to the new one. The interface links to `/import/targets/`, `/import/json/` and `/import/csv/`, and the 2.x site used paths such as `/getting-started/` and `/usage/subscan/`, and the reNgine README links to `/whats-new/3_0_0/`. Keep those entries. `overrides/404.html` catches every other old address.

## Search metadata

`overrides/main.html` writes, for every page, the browser title, the Open Graph and Twitter card tags, and a JSON-LD graph: `WebSite`, `Person` and, on the home page, `SoftwareApplication`; on every other page `TechArticle` with `dateModified` from `revised`, and `BreadcrumbList` from the sections that have an index page. The home title carries `extra.tagline`. Pages under `developers/api/` and `reference/stages/` carry their section in the title, so two pages never share one.

`docs/assets/images/og.png` is the link preview image. `make og` renders it from `scripts/og_template.html`; run it after changing the template or the tagline. `docs/robots.txt` keeps the Markdown copies and `llms-full.txt` out of Google and Bing, so they never outrank the HTML pages; every other crawler reads everything, and `llms.txt` stays open to all. The hook rewrites `lastmod` in `sitemap.xml` from `revised`.

The fonts are served from `docs/assets/fonts/`, declared in `docs/assets/stylesheets/fonts.css` with fallbacks that carry the same metrics, so no page requests Google Fonts and the swap moves nothing. `theme.font` stays `false`; the licence texts are in `docs/assets/fonts/OFL.txt`.

## Lint pragmas

`<!-- lint: retired nouns listed -->` in a page lets it name the retired nouns, as the glossary does. The comment is removed from the Markdown copy.

## Agent outputs

The hook writes, for every page:

- a Markdown copy at the page URL with `.md` in place of the trailing slash, for example `/pentesters/install.md`. The home page is `/index.md`.
- an entry in `/llms.txt`, grouped by section, with the page description.
- the full Markdown in `/llms-full.txt`.
- the files under `agent-files/` at `/agent-files/`, for example `/agent-files/AGENTS.md`.

The Markdown copy is built from the page source: wrappers are removed, tabs become bold labels, interface recreations become their `aria-label`, callouts become block quotes, and links point at Markdown copies.

Every page ends with a **For agents** block, rendered by `overrides/partials/agent-copy.html` under the page content and at the foot of the home page. It shows the page's Markdown address and offers **Copy as Markdown**, **Copy address** and **Open Markdown**, and links `llms.txt`, `llms-full.txt` and the MCP connect guide. The block is part of the template, not of the page source, so it does not appear in the Markdown copy. The copy buttons are bound in `docs/assets/javascripts/rengine.js` (`copyPage`); a button carries `data-md-url` to copy a page or `data-copy` to copy a literal string.
