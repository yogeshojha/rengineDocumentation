# Tests and CI

> reNgine has a pytest suite and a vitest suite. This page lists the test directories, the source checks, the commands that run them and the CI workflows.

Applies to reNgine 3.0.0. Sources: `tests/conftest.py`, `pyproject.toml`, `frontend/vitest.config.ts`, `frontend/package.json`, `frontend/src/lib/voice.test.ts`, `frontend/src/lib/glossary.test.ts`, `frontend/src/lib/links.test.ts`, `frontend/src/lib/type-scale.test.ts`, `frontend/src/lib/skeleton.test.ts`, `frontend/src/lib/number-format.test.ts`, `frontend/src/lib/contrast.test.ts`, `frontend/src/lib/control-size.test.ts`, `frontend/src/lib/empty-state.test.ts`, `frontend/src/lib/overlay-size.test.ts`, `frontend/src/lib/page-width.test.ts`, `frontend/src/lib/monospace.test.ts`, `frontend/src/lib/secret-input.test.ts`, `frontend/src/lib/toggle-group-name.test.ts`, `.github/workflows/`, `.pre-commit-config.yaml`, `.github/CONTRIBUTING.md`, `clients/burp/test.sh`, `Makefile`, `tests/api/test_access_keys_routes.py`, `shared/definitions/access_keys.py`, `tests/api/test_feature_routes.py`, `api/app/api/features.py`. Revised 2026-12-08.

The Python suite runs with pytest inside the api container and uses its own database. The frontend suite runs with vitest and also checks the source for rules about interface text, links and text sizes. `make test` runs both suites, and GitHub Actions runs the same checks on every push and pull request to `master` and the release branches. See [Make commands](https://rengine.wiki/developers/make-targets.md).

## Python tests

The Python suite is in `tests/`. The api container mounts `tests/` and the root `pyproject.toml`, as [Where the code lives](https://rengine.wiki/developers/repository-layout.md) shows.

| Directory | Marker | What it tests |
|---|---|---|
| `tests/api/` | `api` | Routes and services, tested over HTTP: auth, sessions, access keys, two-factor, throttling, connectors, MCP, dashboards, reports, scan scope |
| `tests/channels/` | `channels`, set in `tests/channels/conftest.py` | Remote control: the command set, dispatch guards, rendering, step-up |
| `tests/deploy/` | | The deployment files: compose services, Dockerfiles, the installer, backup and update, the release workflow |
| `tests/grammar/` | `grammar` | The asset query language, counts, and the frontend mirrors of backend vocabularies |
| `tests/hygiene/` | `hygiene` | Web hygiene checks that reNgine runs on stored responses |
| `tests/investigate/` | `investigate` | The finding verification agent and its policy |
| `tests/pipeline/` | `pipeline` | Scan orchestration and stage behaviour: canvas shape, pause and resume, tool arguments, redaction, parsers |
| `tests/posture/` | `posture` | Sender, mail and zone checks that reNgine runs on DNS data |
| `tests/toolbox/` | | Toolbox lookups |

`tests/api/test_access_keys_routes.py` pins every route the api serves, with the rule an access key gets for it: refused, read or write. A new route fails `test_every_served_route_is_pinned` until it is added to the pin. The rule comes from `key_rule` in `shared/definitions/access_keys.py`. A `POST` that only reads goes into `READING_POSTS` there, and a route no key may call goes into `REFUSED_PREFIXES` or `REFUSED_ROUTES`. An administrator route is refused for every key without an entry in that file, and it still needs its line in the pin. The test also fails when a route does not pass through `access_key_gate`.

`tests/api/test_feature_routes.py` pins every route the api serves to the features it needs. A route that needs a feature has a `FeatureGate` dependency from `api/app/api/features.py`. Its line goes in the block of its features, such as `SCANS`, `SCAN_SETUP` or `AI_AND_SCANS`. A route that needs no feature goes in `OPEN`. A new route fails `test_every_served_route_is_pinned` in that file until it is added. `test_the_gate_matches_the_pin` fails when the gate and the pin differ. `test_every_gate_runs_after_the_project_check` fails when a gate runs before the project check. A route other than `GET` under `/cloud-storage`, `/lookalikes`, `/notes`, `/secrets` or `/surface` must be pinned to `TRIAGE` or `DELETION`, or be listed in `READS_SENT_AS_POST` when it only reads. Otherwise `test_every_result_write_is_triage_or_deletion` fails.

`tests/channels/` has no `__init__.py`. Do not add one. With an `__init__.py` there, pytest loads `tests.channels` in place of the real `channels` package.

`pyproject.toml` has the pytest settings. They are `testpaths = ["tests"]`, `asyncio_mode = "auto"`, `addopts = "-q --strict-markers --strict-config"`, and the seven markers above.

### Test database

The tests do not use the development database. `tests/conftest.py` creates a separate database for each run, named by `POSTGRES_TEST_DB`, default `rengine_test`. The name must end in `_test` and differ from `POSTGRES_DB`. Otherwise the run stops with `POSTGRES_TEST_DB must end in _test: <name>`.

`tests/conftest.py` sets up the test database in these steps:

1. Takes a Postgres advisory lock for the database name.
2. Ends the other connections to the test database, then drops and creates it.
3. Runs `alembic upgrade head` against it.
4. Gives each test one transaction and rolls it back.

The suite needs the `db`, `redis` and `cache` services to be running.

### Run the Python tests

```bash
# the whole suite, as make test runs it
docker compose exec -T api /app/.venv/bin/python -m pytest tests -q

# one directory or one file
docker compose exec -T api /app/.venv/bin/python -m pytest tests/pipeline -q
docker compose exec -T api /app/.venv/bin/python -m pytest tests/grammar/test_promise.py -q
```

Inside `/app`, the deployment tests are skipped with the message `deployment files are not mounted here`. To run them, mount the repository. `make test` does this as its second step:

```bash
docker compose run --rm --no-deps -v "$PWD:/repo:ro" -w /repo api \
  /app/.venv/bin/python -m pytest tests/deploy -q -p no:cacheprovider
```

The mirror tests in `tests/grammar/` check that the frontend configuration matches the backend. They read the frontend configuration from `/app/frontend-config`. The development compose file mounts that path read-only from `frontend/src/lib/config`.

## Frontend tests

`frontend/vitest.config.ts` runs every `src/**/*.test.ts` file in the Node environment. A unit test goes next to the module it tests, for example `src/lib/utilities/dates.test.ts`.

Fourteen tests in `src/lib/` read the source files and fail when a file breaks a project rule. Each one skips `lib/components/ui`. The table lists the files each test reads and what makes it fail.

| Test | Reads | Fails on |
|---|---|---|
| `voice.test.ts` | `.svelte` files | Interface text that breaks the writing rules. See [Product copy rules](https://rengine.wiki/developers/copy-rules.md). |
| `glossary.test.ts` | `.svelte` and `.ts` files, tests excluded | `web host` or `live host`, singular or plural |
| `links.test.ts` | `.svelte` and `.ts` files | A link attribute whose value is anything other than a route, a literal, or `externalHref` and `safeHref` from `utilities/links.ts`. A `window.open` outside `utilities/links.ts`. |
| `type-scale.test.ts` | `.svelte` and `.ts` files | A custom text size such as `text-[13px]` |
| `skeleton.test.ts` | `.svelte` files | `Loading`, `Searching` or `Fetching` text in a place that should have a skeleton, outside the three boot screens. Pulsing text. Table skeletons that are not built from the table columns. |
| `number-format.test.ts` | `.svelte` and `.ts` files, tests excluded | `toLocaleString`, `toLocaleDateString`, `toLocaleTimeString`, `Intl.NumberFormat` or `Intl.DateTimeFormat` with no locale |
| `contrast.test.ts` | `.svelte` and `.ts` files, tests excluded | `text-muted-foreground` with an opacity step, such as `text-muted-foreground/70` |
| `control-size.test.ts` | The pages under `routes/(app)` and the shared toolbars in its `TOOLBARS` list | A `Select.Trigger` without `size="sm"`, an `InputGroup.Root` without `h-7` or `h-8`, a `ToggleGroup.Root` with `size="lg"` |
| `empty-state.test.ts` | `.svelte` files | An `EmptyState` tag with a `border`, `bg-` or `rounded` class |
| `overlay-size.test.ts` | `.svelte` files | A `Sheet.Content` or `Dialog.Content` with no `size`, or with a width class beside the size. A `Dialog.Content` with a `max-h-*` class and `flex-col`. Sheets with `side="bottom"` are skipped. |
| `page-width.test.ts` | The pages under `routes/(app)` and the `.svelte` files under `lib/components` | A `max-w-*` class on a page container, or a page section capped at `max-w-3xl` or wider |
| `monospace.test.ts` | `.svelte` files | A count, time, size, score or amount formatter, such as `formatCount` or `relativeTime`, rendered inside a `font-mono` element |
| `secret-input.test.ts` | `.svelte` files | A `type="password"` attribute, or a `type={...}` expression that contains `'password'`, outside `lib/components/password-field.svelte` |
| `toggle-group-name.test.ts` | `.svelte` files | A `ToggleGroup.Root` tag with no `aria-label` and no `aria-labelledby` attribute |

### Run the frontend checks

Run these commands in `frontend/` on the host:

```bash
cd frontend
npm ci
npm run check                          # svelte-kit sync and svelte-check
npm run lint                           # prettier --check and eslint
npm run test                           # vitest run
npx vitest run src/lib/voice.test.ts   # one file
```

## Burp Suite extension

CI does not test the Burp Suite extension. `clients/burp/test.sh` compiles the extension and its test harnesses with `javac --release 17 -Werror`. Then it runs the offline `ActionsHarness`. The script needs JDK 17 or later and downloads the Montoya API jar on the first run. [Write a connector](https://rengine.wiki/developers/write-a-connector.md) describes the server code that the extension talks to.

## Pre-commit hooks

`.pre-commit-config.yaml` sets up the pre-commit hooks. It runs ruff 0.14.14 (fix, format and check) on the Python packages and prettier on `frontend/`. It also runs the `pre-commit-hooks` v6.0.0 checks for trailing whitespace, end of file, YAML, JSON, files over 1,000 KB, merge conflicts and private keys.

## CI workflows

The workflows are in `.github/workflows/`. On a pull request, `test.yml` runs the tests and `build-pr.yml` checks that the images still build. The other workflows scan the code, and build and publish the release images that [Install reNgine](https://rengine.wiki/pentesters/install.md#images) pulls. The table lists every workflow, what starts it and what it runs.

| File | Name | Starts on | Runs |
|---|---|---|---|
| `test.yml` | Tests | Push and pull request to `master` and `release/*`, and `workflow_call` from `build.yml` | Three jobs, listed below. The workflow gives itself the `contents: read` permission only. |
| `build-pr.yml` | Build Docker images for pull request | Pull request to `master` and `release/*` | Builds the production images and does not push them: api amd64, worker amd64 and arm64, frontend amd64 |
| `build.yml` | Build and Push Docker images | Push to `master`, tags `v*` | Four jobs in a chain, `test`, `build`, `publish` and `release`. On a tag, `test` calls `test.yml` first and `build` waits for it. `build` builds the api, worker and frontend images for amd64 and arm64 on native runners and pushes them to Docker Hub and `ghcr.io`. `publish` writes the multi-architecture manifests. `release` drafts the GitHub release for the tag. Each job has its own `permissions:` block. `test` has `contents: read`, `build` and `publish` have `contents: read` and `packages: write`, and `release` has `contents: write`. Runs only in `yogeshojha/rengine`. |
| `auto-release.yml` | Update Version and Changelog and Readme | Release published | Writes the tag to `VERSION`, adds the release notes at the top of `CHANGELOG.md`, updates the version badge in `README.md`, and commits to the default branch |
| `codeql-analysis.yml` | Code Quality | Push and pull request to `master`, and weekly on Friday at 18:00 UTC | CodeQL for JavaScript and Python, with `contents: read` and `security-events: write` |
| `github-pages-deploy.yml` | Deploy README to GitHub Pages | Push to `master`, manual | Turns `README.md` into HTML and publishes it to the `gh-pages` branch |
| `auto-comment.yml` | Auto Comment | Issue opened, pull request opened or closed | Posts a comment on the issue or pull request. A closed pull request gets a comment only when it was merged. |

`test.yml` runs three jobs:

| Job | Steps |
|---|---|
| `lint` | `uvx ruff@0.14.14 check` and `uvx ruff@0.14.14 format --check` over every Python package |
| `frontend` | Node.js 22: `npm ci`, `npm run lint`, `npm run check`, `npm run test` |
| `pytest` | Writes a temporary `.env` with `DEBUG=true`, builds the api image, starts `db`, `redis` and `cache`, and runs `pytest tests`. Then runs the deployment tests with the repository mounted. If something fails, prints the `db` and `api` logs. At the end, removes the stack and its volumes. |

A new push to the same branch or tag cancels a `test.yml` or `build-pr.yml` run that is still in progress.

## Before a pull request

Check these four things before opening a pull request.

1. `make lint` passes.
2. `make test` passes.
3. `docker compose exec -T api /app/.venv/bin/python -c "import app.main"` returns without error.
4. Every new comment and interface string follows the [product copy rules](https://rengine.wiki/developers/copy-rules.md).

Fork the repository, add the `upstream` remote and pull `upstream master` before starting. [CONTRIBUTING.md](https://github.com/yogeshojha/rengine/blob/master/.github/CONTRIBUTING.md) on GitHub describes these steps. Open an issue before a large change such as a new feature or a refactor. Contributors agree to the [code of conduct](https://github.com/yogeshojha/rengine/blob/master/.github/CODE_OF_CONDUCT.md).

## Where to go next

- [Product copy rules](https://rengine.wiki/developers/copy-rules.md): what the three copy tests look for in interface text.
- [Set up a development environment](https://rengine.wiki/developers/development-environment.md): the stack that the Python suite runs in.
