# Product copy rules

> Product copy is the text inside reNgine, which is interface text, backend messages and code comments. This page lists its rules and the CI tests that check some of them.

Applies to reNgine 3.0.0. Sources: `frontend/src/lib/voice.test.ts`, `frontend/src/lib/glossary.test.ts`, `frontend/src/lib/skeleton.test.ts`, `frontend/src/lib/test-utils/source-files.ts`, `frontend/src/lib/api/client.ts`, `frontend/src/lib/config/access-keys.ts`, `shared/definitions/access_keys.py`. Revised 2026-12-06.

The rules are stricter than the rules for this documentation. Product copy uses plain statements and does not say "you". It uses the terms from the product glossary for assets. Three vitest files in `frontend/src/lib` check some of these rules in CI, as [Tests and CI](https://rengine.wiki/developers/tests-and-ci.md) shows.

## Scope

The rules apply to three kinds of text.

| Kind of text | Includes |
|---|---|
| Interface | Labels, buttons, headings, descriptions, toasts, empty states, errors and confirmations in `frontend/src` |
| Backend strings | `Field(description=)`, `HTTPException(detail=)`, labels and help in `shared/definitions`, the [stage configuration help](https://rengine.wiki/developers/write-a-stage.md#settings-fields), report text, the [MCP tool descriptions](https://rengine.wiki/developers/write-an-mcp-tool.md) |
| Source | Comments and docstrings in every package |

## Interface copy

Interface copy calls each thing by the name a person would use for it. A person manages notifications and does not manage a webhook configuration.

Each kind of interface element has its own rule.

| Element | Rule | Example |
|---|---|---|
| Control | Says what it does | **Start scan** |
| Success | `<Noun> <verbed>` | `Scan started for <target>` |
| Failure | `<Noun> not <verbed>.` | |
| Error | Says what went wrong and how to fix it. Does not apologize. | `The API did not respond. Check that the api service is running.` |
| Empty state | Says what is missing. A widget fills the space, and a sentence does not. | `Not scanned` |
| Confirmation | Says what is removed and says nothing more | `<Noun> <name> and its <children> are removed.` |

Some sentences have a standard form. Use these forms wherever they fit:

| Form | Use |
|---|---|
| `<Noun> <name> and its <children> are removed.` | Confirmation of a deletion |
| `Shown once. Only a hash is stored.` | A secret that is shown when it is created |
| `The API did not respond. Check that the api service is running.` | The API cannot be reached |
| `Unsaved changes are discarded.` | Leaving a form with changes |
| `<Noun> is read-only.` | A locked object |
| `Not scanned` | No scan has checked this kind of data |

## Banned words and characters

Product copy does not use these words and characters. The table groups them by the reason they are left out.

| Group | Not used |
|---|---|
| Marketing tone | `seamlessly`, `robust`, `powerful`, `leverage`, `unlock`, `elevate`, `comprehensive`, `effortlessly`, `simply`, `just`, `dive in`, `let's`, marketing adjectives |
| Giving reasons | `because`, `so that`, `so`, `which means`, `otherwise`, `rather than`, `instead of`, a fact followed by a comma and a reason |
| Reassurance | `never`, `always`, `still`, `already`, `keeps working`, `nothing leaves`, `cannot be undone` |
| Speaking to the reader | `you`, `your`, `we`, and `reNgine` as the subject of a sentence |
| Colourful language | `the story behind it`, `worth a look`, `forgotten`, `an attacker gets`, metaphors, clever or punning titles |
| Characters and short forms | The em dash, a semicolon in prose, parentheses, a question mark in a title, the exclamation mark, `e.g.`, `please`, emoji |
| Alarming text | `This is permanent`, `Are you absolutely sure?` |

## Headings and descriptions

A description is the short line under a heading. Add one only when it gives one fact that the heading and the widget next to it do not show. A description can do one of these four things:

| A description may | Example |
|---|---|
| Explain what the sizes or colours in a chart mean | `<Items> sized by <measure> and tinted by <measure>` |
| Say what is measured when the title does not | Title `Geography`, description `IP addresses by country` |
| Explain a term that reNgine made up | Arsenal, Hygiene, Scan context, MCP |
| Say what the page applies to when nothing on screen shows it | Title `Settings`, description `Instance-wide configuration` |

A description does not do any of these things:

- Repeat its title.
- Describe the query behind the data (`from the latest scan of each target`).
- Repeat a scope that a control already shows (`in this project`, `across all targets`).
- Explain a sort order that the columns already show.

Remove a description that repeats its title.

## Glossary

Interface text and backend strings use these terms. The last column lists the words that are not used for the same thing.

| Term | Meaning | Not used for it |
|---|---|---|
| target | What a user adds: a domain, IP address, CIDR range, URL or ASN | |
| web asset | A host name that a scan probed and recorded | `host`, `web host`, `live host` |
| address | An IP address | |
| service | One `ip:port` | |
| endpoint | A URL | |
| finding | One result of a check on one asset | |
| scan engine | A saved set of stages and their settings | stage |
| stage | One step that runs in a scan | engine |
| agent, key, access | In interface text: an MCP client, its credential and what it is allowed to do | `token`, `service token` |
| access key | The credential a user creates on the **Profile** page to call the HTTP API | `token`, `API key`. **API keys** are the provider keys in Settings. |

The column header **Host** is a label, so it stays as it is. The full list of terms is in [Glossary](https://rengine.wiki/reference/glossary.md).

## Comments

Comments in the source code follow the same rules and stay short:

- A comment is one line at most. Do not describe what the code does step by step, do not write an explanation at the top of a module, and do not write docstrings with more than one line.
- A comment states a fact. If a comma and a reason follow the fact, cut the comment at the comma.
- You can keep directives that tools read (`# noqa`, `ts-expect-error`, `eslint-disable`), section dividers, short field labels, and a short warning where the code has a trap.
- Do not put the reasons for a decision in the source code.

| Not used | Used |
|---|---|
| `# a bearer token deserves the same brute-force ceiling as a password` | `"""Aggregate the filtered endpoints into a directory tree."""` |
| A docstring whose second sentence argues for the first | `# ---------- catalog ----------`, `# fingerprint`, `# noqa: S501` |

## CI checks

Three vitest files check some of the rules. They read the source files under `frontend/src` and skip `lib/components/ui`. Each one fails the build when it finds a match. The other rules have no automatic check.

### voice.test.ts

This test reads every `.svelte` file and collects three kinds of text:

| Text | Where it comes from |
|---|---|
| Description | Every literal `description="…"` attribute of 4 to 200 characters |
| Subtitle | The `<p>` with `text-muted-foreground` directly under an `<h1>` |
| Heading | The literal `title` of `Widget`, `PanelHead`, `SectionHead` and `EmptyState` |

Then it runs these checks on that text. The first column is the name of the check in the test file.

| Check | Applies to | Fails on |
|---|---|---|
| keeps LLM register out of copy | Descriptions, subtitles | `REGISTER` |
| does not address the reader | Descriptions, subtitles | `ADDRESS` |
| does not narrate scope a control already shows | Descriptions, subtitles | `SCOPE_NARRATION` |
| does not explain a sort the columns show | Descriptions, subtitles | `SORT_NARRATION` |
| does not pose a heading or description as a question | Descriptions, subtitles, headings | `RHETORICAL` |
| does not instruct the reader from a description | Descriptions, subtitles | `IMPERATIVE` |
| does not restate a title in its own description | `Widget` and `PanelHead` with a title and a description | Every word of the title also appears in the description. The test ignores short words and stop words, and compares the first five letters of each word. A description that matches `ENCODING` passes. |

These are the regular expressions that the checks use:

```ts
const REGISTER =
	/\b(seamless(ly)?|robust|powerful|leverage|unlock|elevate|comprehensive|effortless(ly)?|supercharge|streamline|cutting-edge|best-in-class|empower|holistic|dive in|at a glance|simply|just)\b/i;
const ADDRESS = /\b(you|your|you're|we|we'll|our|let's|please)\b/i;
const SCOPE_NARRATION =
	/\b(in this project|across all targets|of each target|from the latest (scan|run|covering run))\b/i;
const SORT_NARRATION =
	/\b(sorted by|newest first|oldest first|latest first|most recent first|highest first)\b/i;
const ENCODING = /\b(sized|tinted|coloured|colored|ranked|ordered|scaled|shaded) by\b/i;
const RHETORICAL = /^(What|Where|Why|How|Who)\b/;
const IMPERATIVE = /^(Leave|Pick|Tick|Press|Make sure|Please|Head|Go|Click|Hover)\b/;
```

### glossary.test.ts

This test reads every `.svelte` and `.ts` file except test files. It fails when it finds either of these expressions:

```ts
const RETIRED = [/\bweb hosts?\b/gi, /\blive hosts?\b/gi];
```

### skeleton.test.ts

A skeleton is a grey placeholder in the shape of the content that is loading. This test makes sure that a loading state uses a skeleton and does not use text. The first column is the name of the check in the test file.

| Check | Fails on |
|---|---|
| never prints a sentence where a skeleton belongs | Text starting with `Loading`, `Searching` or `Fetching`, outside `routes/+page.svelte`, `routes/(app)/+layout.svelte` and `routes/onboarding/+page.svelte` |
| never fakes a skeleton by pulsing text | A `span` with `animate-pulse` that contains text |
| builds table skeletons from the table columns | `{#each Array(…)}` around a `Skeleton` in a `-table.svelte` file |

### Run the checks

This command runs only these three tests:

```bash
cd frontend
npx vitest run src/lib/voice.test.ts src/lib/glossary.test.ts src/lib/skeleton.test.ts
```

`npm run test` runs them with the rest of the suite. CI runs `npm run test` on pushes and pull requests to `master` and `release/*`. See [Tests and CI](https://rengine.wiki/developers/tests-and-ci.md).

## Where to go next

- [Glossary](https://rengine.wiki/reference/glossary.md): the full list of product terms.
- [Write a stage](https://rengine.wiki/developers/write-a-stage.md#settings-fields): the stage titles and help texts that must follow these rules.
