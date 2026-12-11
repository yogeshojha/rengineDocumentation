# Glossary

> The glossary defines the terms that the reNgine interface and these pages use.

Applies to reNgine 3.0.0. Sources: `frontend/src/lib/config/routes.ts`, `frontend/src/lib/glossary.test.ts`, `shared/definitions/surface.py`, `shared/definitions/asset_query.py`, `shared/definitions/tripwires.py`, `shared/definitions/watch.py`, `shared/definitions/interest.py`, `shared/definitions/evidence.py`, `shared/definitions/estate.py`, `shared/definitions/timeline.py`, `shared/definitions/investigate.py`, `shared/definitions/cloud_storage.py`, `shared/models/scan_tag.py`, `shared/services/new_checks.py`, `mcp/capabilities.py`, `shared/definitions/features.py`, `frontend/src/lib/config/users.ts`. Revised 2026-12-06.

Interface labels are in bold. The Never column lists words that the interface and these pages do not use for that meaning.

## Assets and results

These terms describe what a scan finds and how reNgine counts it.

| Term | Meaning | Never | See |
|---|---|---|---|
| Target | What you add to a project: a domain, an IP address, a CIDR range, a URL or an ASN. A scan runs against one target. | | [Projects and targets](https://rengine.wiki/pentesters/targets.md) |
| Candidate target | A domain that is not a target yet but is related to one. This is the case when a target redirects or delegates to it, serves a certificate that includes it, shares an address with it, has employee logins for it, or contains its name. The **Candidate targets** tray lists them, and each one can be added or dismissed. | | [Candidate targets](https://rengine.wiki/pentesters/candidate-targets.md) |
| Web asset | A host name that a scan recorded, with the HTTP response reNgine got when it probed it. The **Web assets** dimension lists them. | host, web host, live host, subdomain, for the probed row | [Web assets](https://rengine.wiki/reference/query/web-assets.md) |
| Address | An IP address. The **IP addresses** dimension lists each different address once, with every target it serves. | | [IP addresses](https://rengine.wiki/reference/query/ips.md) |
| Service | One open port on one address, written as `ip:port`, that a scan recorded. | | [Services](https://rengine.wiki/reference/query/services.md) |
| Endpoint | A URL that a scan recorded. It is made of a host, a path and a parameter shape. | | [Endpoints](https://rengine.wiki/reference/query/endpoints.md) |
| Finding | One match of one check at one location in one run. | | [Findings and triage](https://rengine.wiki/pentesters/findings.md) |
| Issue | All the findings of one check, shown as one group. | | [Findings and triage](https://rengine.wiki/pentesters/findings.md) |
| Software CVE | One published CVE that reNgine inferred for one software name and version on one asset in one run. | | [Software](https://rengine.wiki/reference/query/software.md) |
| Secret | One distinct value that a detector matched in a stored response, with every place where it was found. | | [Secret mining](https://rengine.wiki/pentesters/secret-mining.md) |
| Dimension | One of the seven result types: **Web assets**, **Endpoints**, **Services**, **IP addresses**, **Vulnerabilities**, **Software** and **Secrets**. | | [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md) |
| Attack surface | The rows of the seven dimensions. The **Attack surface** section of the sidebar opens them for a whole project. | | [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md) |
| Coverage | A dimension is covered for a target when a stage that covers it succeeded in a run, or when a run wrote rows to it. | | [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md) |
| Not scanned | A dimension without coverage. This is different from zero rows. | zero, for a dimension that was not scanned | [Your attack surface](https://rengine.wiki/pentesters/attack-surface.md) |
| Exposure | An asset that an exposure rule, a correlation or AI flagged, with an interest score above zero. The **Exposures** page lists them. | | [Exposures](https://rengine.wiki/pentesters/exposures.md) |
| Evidence | How strong the proof for a result is. There are four levels, from the weakest to the strongest: **Inferred**, **Observed**, **Cross-checked**, **Proven**. A finding is **Observed** when a check matched the response. It is **Cross-checked** when two independent signals agree at the same location. It is **Proven** when the asset produced an out-of-band interaction. A software CVE is **Inferred** because the reported version is inside the affected range. The query flag is `is:cross-checked`. | corroborated | [Exploit intelligence](https://rengine.wiki/pentesters/exploit-intelligence.md) |
| Bucket | A cloud storage bucket that a scan linked to a target. A CNAME, page or script points at it, its name is a discovered hostname, or its name is the target's name joined with a common word. The `cloud_storage` stage found that it exists at one of six providers, and recorded the access it allows: readable, listable or protected. Each bucket is reviewed as **Open**, **Confirmed** or **Ignored**. | | [Cloud storage buckets](https://rengine.wiki/pentesters/cloud-storage.md) |
| Seed asset | A stored asset that a run starts from, so the run does not discover it again. | | [Projects and targets](https://rengine.wiki/pentesters/targets.md) |

## Scanning

These terms describe how scans are set up and run.

| Term | Meaning | Never | See |
|---|---|---|---|
| Project | A set of targets, with the scan engines, scan contexts and schedules that run against them. | | [Projects and targets](https://rengine.wiki/pentesters/targets.md) |
| Scan, run | A scan is one launch against one target. The **Scans** page lists each scan as a run. Two runs of a target can be compared. | | [Run a scan](https://rengine.wiki/pentesters/run-a-scan.md) |
| Stage | One unit of work in a scan, such as **HTTP probe** or **Vulnerability scan**. A run executes its stages in steps. | step, for a stage | [Stages](https://rengine.wiki/reference/stages.md) |
| Capability stage | A stage that you select in a scan engine or a custom scan. | | [Stages](https://rengine.wiki/reference/stages.md) |
| Support stage | A stage that runs when a selected stage needs its output, or when its own input is available. | | [Stages](https://rengine.wiki/reference/stages.md) |
| Execution step | A group of stages that run at the same time within a run. The next step starts when every stage of the step has settled. | | [Stages](https://rengine.wiki/reference/stages.md) |
| Scan engine | A saved selection of stages, with stage settings and an intensity. | profile, template, for an engine | [Scan engines and intensity](https://rengine.wiki/pentesters/scan-engines.md) |
| Custom scan | A selection of stages that you choose in the launch dialog for one launch, in place of a saved scan engine. | | [Run a scan](https://rengine.wiki/pentesters/run-a-scan.md) |
| Preset | The stage selection that a new scan engine starts with: **Standard Recon**, **Passive Recon**, **Full Sweep** or **Blank**. | | [Stages](https://rengine.wiki/reference/stages.md#presets) |
| Intensity | The request rates of a run: **Passive**, **Normal** or **Aggressive**. At Passive, reNgine skips the stages that send traffic to the target. | | [Scan engines and intensity](https://rengine.wiki/pentesters/scan-engines.md) |
| Passive | This word has three separate meanings: the **Passive Recon** preset (a stage selection), passive intensity (a setting for the whole run) and stage names such as `passive_ports`. | | [Scan engines and intensity](https://rengine.wiki/pentesters/scan-engines.md) |
| Scan context | Saved scope, authentication, rate limits, runtime settings and a proxy. reNgine applies them to a run on top of its scan engine. A saved scan context is chosen when a scan is launched. | | [Scan contexts](https://rengine.wiki/pentesters/scan-contexts.md) |
| Schedule | A repeating launch of a scan engine against targets. | | [Schedule scans](https://rengine.wiki/pentesters/schedules.md) |
| Focused rescan | A run of stages you choose, against assets you pick from completed scans. It does not enumerate the target again. | | [Focused rescans](https://rengine.wiki/pentesters/focused-rescans.md) |
| Monitor against new checks | A daily focused run. It tests the web assets of a target with the checks that the check library gained since the target's last new-checks sweep. The window starts at that sweep, not at the target's last scan. | | [Run a scan](https://rengine.wiki/pentesters/run-a-scan.md#monitor-against-new-checks) |
| Scan tag | A label on runs, such as `q3-audit`. Tags are set in the launch dialog or on the **Scans** page, up to 20 tags per change with up to 50 characters each. The run list filters by tag. | | [Scan tags](https://rengine.wiki/developers/api/scan-tags.md) |
| Timeline | One dimension of a target across its census runs, with one cell per run. It shows when a web asset, a service or a finding appeared, changed and went away. The **Web assets** and **Services** tables offer a **Timeline view**. | | [Timelines](https://rengine.wiki/pentesters/timeline.md) |
| Investigation | An AI agent checks one finding against the stored evidence. It ends with a verdict saved on the finding: **Reproduced**, **Confirmed from evidence**, **Not reproduced**, **False positive** or **Needs a person**. The agent may propose to run the finding's own check again. That run happens only after you approve it. | | [Investigate a finding](https://rengine.wiki/pentesters/investigate.md) |
| Tripwire | A saved condition with actions. When a result of a run or a daily check matches it, the tripwire sends a notification or starts a scan. | | [Tripwires](https://rengine.wiki/pentesters/tripwires.md) |

## Interface and integrations

These terms describe pages of the interface and integrations.

| Term | Meaning | See |
|---|---|---|
| Arsenal | The page that holds the check library, wordlists, threat intelligence and the callback server. | [Arsenal](https://rengine.wiki/pentesters/arsenal.md) |
| Toolbox | Lookups that run outside a scan, such as WHOIS, DNS records and the subdomain finder. | [The Toolbox](https://rengine.wiki/pentesters/toolbox.md) |
| What's new | The feed of changes across every target of a project. | [Compare runs and What's new](https://rengine.wiki/pentesters/compare-runs.md) |
| Connector | A link between reNgine and a proxy tool. Burp Suite is the connector in this release. | [Burp Suite](https://rengine.wiki/pentesters/burp-suite.md) |
| Remote control | Commands sent to reNgine from a paired Telegram chat. | [Control reNgine from Telegram](https://rengine.wiki/pentesters/telegram.md) |
| Agent | An MCP client that uses a key issued on the **Agents** page. | [Connect your agent](https://rengine.wiki/agents/mcp/connect.md) |
| Capability | A permission of an MCP key: `read`, `plan`, `write` or `launch`. | [Control what an agent can do](https://rengine.wiki/agents/mcp/capabilities.md) |
| Instance ceiling | The capabilities an administrator allows for every MCP key on the instance. `launch` is off by default. | [Control what an agent can do](https://rengine.wiki/agents/mcp/capabilities.md) |
| Bounty Hub | The pages of bug bounty mode. They list HackerOne and Intigriti programs from the platform APIs, Bugcrowd, Intigriti and YesWeHack programs from the public Bounty Targets feed, and HackerOne reports. | [Bounty Hub](https://rengine.wiki/pentesters/bounty-hub.md) |
| Program watch | Continuous discovery for one bug bounty program. It monitors certificate transparency and runs scheduled scans inside the program scope. | [Program watches](https://rengine.wiki/pentesters/program-watches.md) |
| Instance mode | **Bug bounty** or **Corporate**, one per instance. | [Bug bounty and corporate modes](https://rengine.wiki/pentesters/instance-modes.md) |
| Administrator | One of the two privilege levels. The other is standard user. An administrator holds every feature that the instance mode offers. For each standard user, an administrator sets the projects it opens and the features it holds in the **Access** dialog. | [Users and two-factor authentication](https://rengine.wiki/pentesters/users.md) |
| Feature | A permission that an administrator grants to a standard user, such as **Scanning**, **AI** or **Bounty Hub**. | [Features](https://rengine.wiki/pentesters/users.md#features) |

## Reach tags

Reach tags show whether a stage, a tool or a command sends traffic to the target.

| Tag | Meaning |
|---|---|
| Passive | A stage, a tool or a command that sends no traffic to the target |
| Active | A stage, a tool or a command that sends traffic to the target |

## Where to go next

- [What reNgine can do](https://rengine.wiki/pentesters/capabilities.md): every feature with a link to its guide.
- [Search the attack surface](https://rengine.wiki/pentesters/query.md): the query language over the seven dimensions.
- [Stages](https://rengine.wiki/reference/stages.md): what each stage of a scan does.
