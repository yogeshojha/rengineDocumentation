# How rengine.wiki is written

This file is not published. It is the voice of the documentation. Read it before you write or edit a page. `docs/pentesters/candidate-targets.md` is the model page.

## The reader

A person who wants to use reNgine today. They may be new to security tools, and English may be their second language. They read one page, not the whole site. Write so they understand every sentence the first time.

## The rules

1. **Say what the thing is first.** The first sentence of a page tells the reader what the feature is or what the page helps them do, in plain words. "Tripwires alert you when a scan finds something new that matches a query you saved." Not a scene, not a puzzle, not a clever line.
2. **Then say why they would use it**, with one small example. Then how.
3. **Use short, common words.** use, find, show, list, send, run, check, add, remove, turn on, set up, look at, belongs to, related to, because, so, when, if.
4. **Short sentences. One idea each.** Most sentences have fewer than 20 words. If a sentence has two commas and an "and", split it.
5. **Explain every special word the first time**, in the same sentence or the next one. "A scan engine is a saved list of scan steps and their settings."
6. **Use "you" and "reNgine".** "You add a target. reNgine scans it." Active voice.
7. **Sound like a person explaining it to a colleague.** Contractions are fine where they read naturally (don't, isn't, you'll). Do not force them.
8. **Titles and headings use the simplest words that are still correct.** A heading says what the section is about or what the reader does: "How it works", "Before you start", "Add a target", "What each column means", "Limits". Keep the real name of a feature when it is a label in reNgine (Tripwires, Scan contexts, Bounty Hub). Sentence case.
9. **Introduce every table and list** with one plain sentence that says what it is for.
10. **Keep every fact.** Numbers, limits, labels, field names, commands, paths and behaviours stay exactly as they are. Simpler words must never change what is true. Do not add facts. Do not remove facts.

## Write like the person who built it (added 2026-11-10, overrides anything above that conflicts)

The first rewrite was simple but still read as marketing copy. The owner rejected it. Write like a developer documenting their own tool in a README: flat, factual, a little dry. If a sentence could appear in an advert, rewrite it.

- **Headings are labels, not sentences or slogans.** "Evidence levels", "Signals", "Limits", "Burp Suite integration", "Add a target". Not "Know which findings are real", not "Why a domain shows up", not "Findings you can trust". Task headings stay as a short verb phrase ("Start a scan").
- **State what the thing does. Do not sell it.** Cut every sentence whose job is to say why it is good: "so you can decide faster", "you see what is real", "this way you learn about a new host soon after it appears", "that is a way around the WAF". If the fact is useful, the reader will see why.
- **No contrast for effect.** Not "Most scanners do X. reNgine does Y." Not "It is not X, it is Y." Say what reNgine does.
- **No "you" coaching.** Prefer "reNgine reports…", "The tab lists…", "Select **Review**." Use "you" for steps and for things only the reader can do. Do not write "Use it when…", "This helps you…", "You will…".
- **No rhythm tricks.** No runs of bold lead-ins in the same shape, no three-part lists for cadence, no short punchy closer after a longer sentence ("No new requests.", "There is no paid tier."). Fold the fact into a normal sentence.
- **No scene or story openings, no rhetorical questions, no "for example, imagine".** One concrete example is fine when it is a real value: `example-login.com`, `tech:jenkins`.
- **Plain verbs:** runs, reads, stores, lists, shows, reports, sends, compares, checks, matches. Not "lets you", "helps you", "gives you", "makes it easy".
- **Opening paragraph:** first sentence is "X is …" or "X does …". Second says where it is in the interface or how it is started. Then the content. Two or three sentences total.
- **Definitions only when needed, and short.** Do not explain common security terms (CVE, CDN, DNS). Explain reNgine's own terms once.

| Marketing-simple (rejected) | Plain |
|---|---|
| reNgine connects what it finds | How reNgine links scan results |
| Know which findings are real | Evidence levels |
| Find related domains you are not scanning yet | Candidate targets |
| reNgine looks up a few facts about each candidate in the background, so you can decide faster. | A background task looks up each candidate every 5 minutes. |
| Use it when comparing two runs at a time is too slow. | (deleted) |
| Secret mining reads the responses reNgine already saved and finds API keys. It sends no new traffic to the target. | Secret mining searches saved responses for API keys, tokens and passwords. The stage sends no requests. |

## Do not write like this

These patterns make text sound machine-written or clever. Remove them when you see them.

- Openings that set a scene or state a paradox: "A scan sees domains that are not in the project." "A finding from a scanner is a match, not a proof." Say what the feature is.
- "X, not Y" and "not X but Y" contrasts used for effect.
- Lists of three for rhythm, and long sentences packed with five or six items. Use a list or a table.
- Abstract or coined nouns: estate, surface (as a verb), picture, posture (unless it is the label), signal (unless explained), rung, ladder, footprint, landscape, layer, lens.
- Stiff or rare verbs: ties, names (as a verb), carries, attributes, yields, emits, ingests, folds, drives, lands on, hands, presents, exposes (unless a service is exposed to the internet), covers (when vague).
- Words that hide who does what: "is read from", "are counted under". Say "reNgine reads", "reNgine counts".
- Semicolons and colons used to glue two sentences together. Use two sentences.
- Filler and hype. The lint script bans: powerful, seamless, robust, easily, simply, just, comprehensive, leverage, streamline, please, and similar. Also avoid: essentially, basically, in order to, note that, it is worth, allows you to (use "lets you" or "you can").
- No em dashes, no exclamation marks, no emoji, no "e.g.", "i.e." or "etc.".

## Before and after

| Before | After |
|---|---|
| A scan sees domains that are not in the project. A web asset redirects to `example-login.com`, a CNAME hands a name to `example.net`. reNgine lists the registrable domains its scans tie to your estate, with the evidence for each. | When reNgine scans a target, it often finds other domains that look like they belong to the same organization. For example, a web asset redirects to `example-login.com`. reNgine collects these domains and calls them candidate targets. |
| A signal is **direct** when it names the domain itself and **shared** when other estates could share it. | A signal is the reason reNgine thinks the domain is related to your target. A signal is **direct** when it points at the domain itself. It is **shared** when other organizations could have the same thing. |
| One application is reachable under many names. reNgine groups the web assets that share an identity. | Correlation shows you which web assets are the same application. reNgine groups web assets that have something in common, such as the same certificate or the same favicon. |
| A target scanned daily for a month has 29 pairs of runs to compare. | The Timeline view shows how each web asset changed over your last scans, in one row. |
| ## What ties a domain to your estate | ## Why a domain shows up |
| ## The dossier | ## What reNgine looks up for each candidate |
| Results are cached and rebuilt when a covering run or a target of the project changes. | reNgine saves the list and builds it again when a new run finishes or a target in the project changes. |

## What must not change

- Front matter keys and their order. You may reword `title`, `description` and `summary`. `summary` stays at 160 characters or fewer. A value that contains `: ` must be in double quotes.
- Heading anchors such as `{ #signals }`. If a heading has no explicit anchor and you change its text, add `{ #old-slug }` with the old slug so links keep working.
- Links, link targets, code blocks, commands, JSON, query examples, HTML blocks (`<div class="rn-...">`), `/// tab` blocks, `data-mark` attributes and `aria-label` text.
- Bold interface labels. They are copied from the reNgine interface and must stay letter for letter.
- Table structure and the facts in each cell. You may reword a cell to make it easier to read.
- The closing `## Where to go next` section stays, with the same links. You may reword the text after each link.
- Example names stay reserved names: `example.com`, `acme`, `203.0.113.0/24`.
- Glossary terms stay: target, web asset, address, service, endpoint, finding, check, exposure, scan, run, scan engine, scan context, schedule, stage.
