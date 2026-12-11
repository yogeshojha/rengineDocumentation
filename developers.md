# Developers

> The Developers section describes how reNgine works inside, its HTTP API, and how to add stages, tools and connectors. It also has the development setup and the checks a change has to pass.

Applies to reNgine 3.0.0. Sources: `README.md`, `dev-README.md`, `docker-compose.yml`, `api/app/main.py`. Revised 2026-11-09.

All of reNgine is in one repository. The repository builds three images: a FastAPI api, a Celery worker and a SvelteKit frontend. Shared Python packages contain the models, the scan stages, the MCP server and the connectors. Docker Compose runs everything together. The HTTP API is at `/api/v1` on the same address as the interface, and the interface uses it too.

Starting pages:

- [How reNgine works](https://rengine.wiki/developers/architecture.md) describes how a scan runs from launch to results.
- Scripts that read results start with [the HTTP API](https://rengine.wiki/developers/api.md) and [signing in](https://rengine.wiki/developers/api/authentication.md).
- The pages under Extend below describe how to add a stage, a tool wrapper, a connector or another plug-in.
- Work on reNgine itself starts with [set up a development environment](https://rengine.wiki/developers/development-environment.md).
- The [Agents](https://rengine.wiki/agents.md) section describes how to connect an AI agent over MCP. [Connect your agent](https://rengine.wiki/agents/mcp/connect.md) explains the key, the client configurations and what an agent is allowed to do.

## Foundations

| Page | Covers |
|---|---|
| [How reNgine works](https://rengine.wiki/developers/architecture.md) | reNgine runs as one Docker Compose stack with a FastAPI api, a SvelteKit frontend and Celery workers. This page lists the services and describes how a request reaches the api and how a scan runs. |
| [Where the code lives](https://rengine.wiki/developers/repository-layout.md) | The reNgine repository has the api, the worker, the frontend, shared Python packages, deployment files and tests. This page lists each directory, the image it is built into, the root files and the four Python projects. |
| [How data is stored](https://rengine.wiki/developers/data-model.md) | reNgine stores targets, scans and results in PostgreSQL 16. This page lists the tables, the identity key of each result dimension, and how reNgine compares runs and deletes old data. |
| [How reNgine is configured](https://rengine.wiki/developers/configuration.md) | reNgine is configured by environment variables that each service reads when it starts, and by instance settings in one database row. This page lists the settings classes, the environment files and the startup checks. |

## HTTP API

| Page | Covers |
|---|---|
| [Get started with the API](https://rengine.wiki/developers/api.md) | The reNgine HTTP API returns JSON under /api/v1 at the address of the interface. This page lists the base URL of each install option and the rules every call follows. |
| [Sign in to the API](https://rengine.wiki/developers/api/authentication.md) | A script calls the reNgine API with an access key, or signs in with a user account and gets a session in two cookies. This page lists what an access key can call, the sign-in calls, the sign-in limits and the administrator-only operations. |
| [Errors, limits and counts](https://rengine.wiki/developers/api/errors.md) | This page lists the status codes, error bodies, query errors, rate limits and body size limits of the reNgine API. It also has the count cap of 10,000 and the responses where no count was computed. |
| [Search web assets](https://rengine.wiki/developers/api/search-web-assets.md) | `POST /api/v1/subdomains/search` searches web assets with a query. It returns the matching rows and their count. The Web assets table of the reNgine interface uses the same operation. |
| [Search endpoints](https://rengine.wiki/developers/api/search-endpoints.md) | `POST /api/v1/endpoints/search` searches endpoints with a query. It returns the matching rows and their count. The Endpoints table of the reNgine interface uses the same operation. |
| [Search services](https://rengine.wiki/developers/api/search-services.md) | `POST /api/v1/ports/search` searches services with a query. It returns the matching rows and their count. The Services table of the reNgine interface uses the same operation. |
| [Search IP addresses](https://rengine.wiki/developers/api/search-ips.md) | `POST /api/v1/ips/search` searches addresses with a query. It returns the matching rows and their count. The IP addresses table of the reNgine interface uses the same operation. |
| [Search vulnerabilities](https://rengine.wiki/developers/api/search-vulnerabilities.md) | `POST /api/v1/vulnerabilities/search` searches findings with a query. It returns the matching rows and their count. The Vulnerabilities table of the reNgine interface uses the same operation. |
| [Search software](https://rengine.wiki/developers/api/search-software.md) | `POST /api/v1/software/search` searches software CVEs with a query. It returns the matching rows and their count. The Software table of the reNgine interface uses the same operation. |
| [Search secrets](https://rengine.wiki/developers/api/search-secrets.md) | `POST /api/v1/secrets/search` searches secrets with a query. It returns the matching rows and their count. The Secrets table of the reNgine interface uses the same operation. |
| [Count several queries at once](https://rengine.wiki/developers/api/search-counts.md) | POST /api/v1/<dimension>/search/counts returns the number of rows for up to 32 queries in one request, over the same scope as the search. Every result dimension has a counts route. A count stops at 10,000. |
| [Read a timeline](https://rengine.wiki/developers/api/timelines.md) | The timeline routes return how the web assets, screenshots, services or findings of a target changed over its last runs. Each answer has one column per run and one row per asset. |
| [Add a target](https://rengine.wiki/developers/api/create-target.md) | POST /api/v1/targets adds a domain, IP address, CIDR range, URL or ASN to a project. reNgine cleans up the value, works out its type and queues its WHOIS, DNS or BGP lookups. |
| [Start a scan](https://rengine.wiki/developers/api/start-scan.md) | The route POST /api/v1/scans/batch starts one run for each target, for up to 500 targets in one call. The runs use a saved scan engine or the stages set in the request. |
| [Follow a scan](https://rengine.wiki/developers/api/get-scan.md) | GET /api/v1/scans/{id} returns the status, stages, commands and result counts of a run. GET /api/v1/events/stream sends scan events as server-sent events. |
| [Compare two runs](https://rengine.wiki/developers/api/compare-runs.md) | GET /api/v1/scans/compare reports what changed on a target between two runs, such as new web assets, closed services or new findings. The response has a verdict on whether the two runs can be compared fairly. |
| [Export results](https://rengine.wiki/developers/api/export.md) | POST /api/v1/exports writes the results of a run, a target or a project to a CSV, JSON or plain text file. A worker writes the file in the background. A file has up to 50,000 rows and is kept for 30 days. |
| [Tag runs](https://rengine.wiki/developers/api/scan-tags.md) | A run tag is a short label on a run, such as `quarterly` or `pre-release`. The API sets tags at launch or on existing runs and filters runs by tag. A tag belongs to a project. |
| [Cloud storage buckets](https://rengine.wiki/developers/api/cloud-storage.md) | GET /api/v1/cloud-storage returns the storage buckets that a run found and the access each one allows. PATCH /api/v1/cloud-storage/triage saves a review state for each target. |
| [Investigate a finding](https://rengine.wiki/developers/api/investigate.md) | POST /api/v1/investigate/run starts the Investigate agent on one finding. The agent reads the stored evidence, proposes checks and records a verdict. The API sends its steps as server-sent events. |
| [Ask about your scan results](https://rengine.wiki/developers/api/ask.md) | The Ask routes answer a question about the targets of a project or about one run with an AI model. Each number in the answer is a block, which is a saved query. The answer is a stream of server-sent events. |

## Extend

| Page | Covers |
|---|---|
| [Write a stage](https://rengine.wiki/developers/write-a-stage.md) | A stage reads what earlier stages found, runs a tool or a lookup, and writes rows into a result dimension. This page documents the class attributes, settings, execution order, transport and result writing. |
| [Write a tool wrapper](https://rengine.wiki/developers/write-a-tool-wrapper.md) | A tool wrapper is a client under tools/ that runs one external tool through CLIToolRunner. This page documents the runner, tool args and measured flags. |
| [Write a toolbox tool](https://rengine.wiki/developers/write-a-toolbox-tool.md) | A toolbox tool is a one-off lookup, such as the DNS records or the WHOIS record of a domain, that users run from the **Toolbox** dialog without a scan. It is one Python module under `toolbox/tools/`. |
| [Write an MCP tool](https://rengine.wiki/developers/write-an-mcp-tool.md) | An MCP tool is one question or action that an AI agent can call on reNgine. It is one Python module under `mcp/tools/`. Every key that has the capability of the tool can call it, and a tool can also be a chat command. |
| [Write a connector](https://rengine.wiki/developers/write-a-connector.md) | A connector links a web proxy to reNgine. This page documents the ProxyConnector class, the connector token, the client endpoints and their limits. |
| [Write a report section](https://rengine.wiki/developers/write-a-report-section.md) | A report section is one block of a reNgine report, such as a table of addresses or a page of text. This page documents the Section class, the config helpers and the render context. |
| [Write an exposure provider](https://rengine.wiki/developers/write-an-interest-provider.md) | An exposure provider is a Python class that adds a reason for reNgine to flag a web asset on the **Exposures** page. It returns a reason and a weight for each web asset it flags. |

## Contribute

| Page | Covers |
|---|---|
| [Set up a development environment](https://rengine.wiki/developers/development-environment.md) | A development environment runs reNgine from a source checkout with Docker Compose. The api and the interface reload when a file changes. This page lists the first run, the addresses and which services need a restart. |
| [Make commands](https://rengine.wiki/developers/make-targets.md) | The Makefile at the repository root has targets that start the stack, run the checks that CI runs, create and apply migrations, and open a shell in a container. |
| [Tests and CI](https://rengine.wiki/developers/tests-and-ci.md) | reNgine has a pytest suite and a vitest suite. This page lists the test directories, the source checks, the commands that run them and the CI workflows. |
| [Product copy rules](https://rengine.wiki/developers/copy-rules.md) | Product copy is the text inside reNgine, which is interface text, backend messages and code comments. This page lists its rules and the CI tests that check some of them. |
| [Report a vulnerability](https://rengine.wiki/developers/security-reporting.md) | Security vulnerabilities in reNgine are reported in private through GitHub's private vulnerability reporting on the yogeshojha/rengine repository. |
