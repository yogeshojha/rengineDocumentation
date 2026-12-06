---
title: Write a connector
description: A connector links a web proxy to reNgine. This page documents the ProxyConnector class, the connector token, the client endpoints and their limits.
layout: pane
sources:
  - connectors/README.md
  - connectors/base.py
  - connectors/registry.py
  - connectors/auth.py
  - connectors/ingest.py
  - connectors/handoff.py
  - connectors/notice.py
  - connectors/burp/connector.py
  - shared/utils/bearer.py
  - shared/definitions/connectors.py
  - shared/models/connector.py
  - shared/services/proxy_sync.py
  - shared/services/credential_access.py
  - shared/services/secret_values.py
  - shared/definitions/features.py
  - api/app/api/v1/connectors.py
  - api/app/services/connector.py
  - frontend/src/lib/types/connector.ts
  - frontend/src/lib/config/connectors.ts
  - binaries/
  - clients/burp/
  - tests/api/test_connectors.py
revised: 2026-12-06
---
reNgine saves the requests browsed in the proxy as endpoints of the target, and sends findings, web assets and endpoints to the proxy.

A connector has two parts. The first is a `ProxyConnector` subclass in its own directory under `connectors/`, which declares the connector and its setup steps. The registry imports the class and stores it under its `kind`. The second is a client that runs inside the proxy and calls the connector endpoints with a connector token. reNgine saves what the client sends as endpoints with source `proxy`. [Burp Suite](../pentesters/burp-suite.md) describes the connector that comes with reNgine.

| Path | Content |
|---|---|
| `connectors/<name>/connector.py` | The `ProxyConnector` subclass |
| `connectors/<name>/__init__.py` | The package marker |
| `connectors/base.py` | `ProxyConnector`, `SetupStep`, `CLIENT_DIR`, `release_key` |
| `connectors/registry.py` | Discovery and validation: `connectors()`, `connector(kind)` |
| `connectors/auth.py` | The token format: `mint`, `PREFIX`, `looks_like_token`, `fingerprint`, `from_header` |
| `connectors/ingest.py` | `prepare()`: merges a batch of proxy items into request shapes |
| `connectors/handoff.py` | The raw requests reNgine sends to the proxy: `from_finding`, `from_asset`, `from_endpoint`, `from_candidate`, built on `build_request`, `body_for` and `restore_headers` |
| `connectors/notice.py` | `notices_for()`: the reasons reNgine flags a shape |
| `shared/definitions/connectors.py` | `ConnectorKind`, connection states, `CandidateState`, source tools, action kinds, notice kinds and the limits `MAX_BATCH`, `MAX_QUEUE`, `MAX_CANDIDATE_SCAN`, `MAX_PENDING_ACTIONS`. `frontend/src/lib/config/connectors.ts` mirrors the action kinds, candidate states and notice labels. |
| `shared/services/proxy_sync.py` | The only code that writes proxy endpoints |
| `binaries/` | Client builds. This directory is mounted read-only into the api at `/app/binaries`. |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Add a connector

The pane shows the Burp Suite connector as an example for each step.

1. Add a member to `ConnectorKind` in `shared/definitions/connectors.py`. Add the same value to the `ConnectorKind` type in `frontend/src/lib/types/connector.ts`. A kind has at most 16 characters. <span class="rn-ref" data-tab="Kind">Shown in the pane</span>
2. Add `connectors/<name>/__init__.py` and `connectors/<name>/connector.py`. <span class="rn-ref" data-tab="Connector class">Shown in the pane</span>
3. Subclass `ProxyConnector` and set `kind`, `title`, `short_title` and `client_pattern`. `client_pattern` is a glob under `binaries/`. Return the setup steps from `setup()`. The setup dialog shows these steps one by one. A step with `control="download"` shows the client download. A step with `control="credentials"` shows the endpoint and token. <span class="rn-ref" data-tab="Connector class">Shown in the pane</span>
4. Put the client build in `binaries/` with a name that matches `client_pattern`. reNgine serves the matching file with the highest release at `GET /api/v1/connectors/client/{kind}`. <span class="rn-ref" data-tab="Connector class">Shown in the pane</span>
5. Write the proxy client. Send the connector token as `Authorization: Bearer`. Post the requests the proxy captured to `/api/v1/connectors/ingest`, in batches of at most 500. Poll `/api/v1/connectors/actions` to get the requests that users send from reNgine. Poll `/api/v1/connectors/notices` to get the reasons reNgine flagged a request for review. Every reply is a flat object or a flat array of flat objects. <span class="rn-ref" data-tab="Proxy calls">Shown in the pane</span>
6. Restart the api. `GET /api/v1/connectors/catalog` returns the entry that the interface shows. <span class="rn-ref" data-tab="Check">Shown in the pane</span>
7. Test the setup steps, and test that reNgine merges the client's items into the expected shapes. <span class="rn-ref" data-tab="Test">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Connector</b><span>connectors/burp/</span></div>

/// tab | Kind
<div class="rn-pane-label">shared/definitions/connectors.py</div>

```python
class ConnectorKind(StrEnum):
    BURP = "burp"

class SetupControl(StrEnum):
    """The control a setup step carries."""

    DOWNLOAD = "download"
    CREDENTIALS = "credentials"
```

<div class="rn-pane-label">frontend/src/lib/types/connector.ts</div>

```typescript
export type ConnectorKind = 'burp';
```
///

/// tab | Connector class
<div class="rn-pane-label">connectors/burp/connector.py</div>

```python
from connectors.base import ProxyConnector, SetupStep
from shared.definitions.connectors import ConnectorKind, SetupControl

class BurpConnector(ProxyConnector):
    kind = ConnectorKind.BURP.value
    title = "Burp Suite"
    short_title = "Burp"
    client_pattern = "rengine-connector-*.jar"

    def setup(self) -> list[SetupStep]:
        return [
            SetupStep(
                title="Download the extension",
                detail="Burp Suite Community or Professional. JRE 17 or later.",
                control=SetupControl.DOWNLOAD.value,
            ),
            SetupStep(
                title="Load it into Burp",
                detail="Extensions, Installed, Add. Extension type Java. "
                "Select the jar.",
            ),
            SetupStep(
                title="Paste the endpoint and the token",
                detail="Open the reNgine tab in Burp. Press Save and test.",
                control=SetupControl.CREDENTIALS.value,
            ),
            SetupStep(
                title="Select the target",
                detail="Select it under Working on. Press Apply scope to Burp. "
                "Tick Send captured requests to reNgine.",
            ),
        ]
```

<div class="rn-pane-label">binaries/</div>

```text
rengine-connector-0.1.0.jar
```
///

/// tab | Proxy calls
<div class="rn-pane-label">ingest</div>

```bash
# TOKEN holds the connector token shown once at creation
curl -X POST "$RENGINE/api/v1/connectors/ingest" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"client": "burp-connector/0.1.0", "items": [
        {"url": "https://www.example.com/admin/", "method": "GET",
         "status_code": 200, "authenticated": true,
         "source_tool": "proxy", "body_params": ["id"]}]}'
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "accepted": 1,
  "novel": 1,
  "dropped": 0,
  "queued": 1,
  "recorded": 1,
  "flagged": [
    { "url": "https://www.example.com/admin/",
      "notices": ["admin"], "status_code": 200 }
  ]
}
```

<div class="rn-pane-label">collect actions</div>

```bash
curl "$RENGINE/api/v1/connectors/actions" -H "Authorization: Bearer $TOKEN"
```

<div class="rn-pane-label">response · 200</div>

```json
[{
  "kind": "organizer",
  "url": "https://www.example.com/api",
  "method": "POST",
  "label": "CVE-2021-44228",
  "request": "POST /api HTTP/1.1\r\nHost: www.example.com\r\n…",
  "response": "HTTP/1.1 200 OK\r\n…",
  "notes": "reNgine · Critical · CVE-2021-44228\n…",
  "color": "red"
}]
```
///

/// tab | Check
<div class="rn-pane-label">restart and print the registry</div>

```bash
docker compose restart api
docker compose exec -T api /app/.venv/bin/python -c \
  "from connectors.registry import connectors; print(sorted(connectors()))"
```

<div class="rn-pane-label">catalog</div>

```bash
# RENGINE=https://asm.example.com; jar holds the session from POST /api/v1/auth/login
curl -b jar "$RENGINE/api/v1/connectors/catalog"
```

<div class="rn-pane-label">response · 200</div>

```json
[{
  "kind": "burp",
  "title": "Burp Suite",
  "short_title": "Burp",
  "client_file": "rengine-connector-0.1.0.jar",
  "steps": [
    { "title": "Download the extension",
      "detail": "Burp Suite Community or Professional. JRE 17 or later.",
      "control": "download" },
    …
  ],
  "download_url": "/api/v1/connectors/client/burp"
}]
```
///

/// tab | Test
<div class="rn-pane-label">tests/api/test_connectors.py, shortened</div>

```python
import pytest

from connectors.ingest import prepare
from connectors.registry import connector as connector_for
from shared.models.connector import IngestItem

pytestmark = pytest.mark.api

def _item(url: str, **kw) -> IngestItem:
    return IngestItem(url=url, status_code=kw.pop("status", 200), **kw)

def test_catalog_carries_setup_steps():
    steps = connector_for("burp").spec()["steps"]
    assert steps[0]["title"] == "Download the extension"
    assert all(s["detail"] for s in steps)

def test_identifiers_fold_into_one_shape():
    batch = prepare(
        [
            _item("https://www.example.com/api/users/1234"),
            _item("https://www.example.com/api/users/9999"),
        ],
        include_static=False,
        ingest_tools=[],
    )
    assert len(batch.prepared) == 1
    assert batch.prepared[0].shape == "/api/users/{id}"
```
///

</div>
</div>

## Connector class { #the-connector-class }

The class must set `kind` and `title`. Everything else is optional.

| Attribute | Meaning |
|---|---|
| `kind` | A `ConnectorKind` value. Required. reNgine uses it as the key of the connector in the catalog and as the `kind` of a connection. |
| `title` | The product name. Required. A new connection gets this name by default. |
| `short_title` | The short name. Defaults to `title`. |
| `client_pattern` | A glob under `binaries/`. If it is empty, there is no client download. |
| `setup()` | The list of `SetupStep(title, detail, control)` shown in the setup dialog |
| `client_file` | Property. The file in `binaries/` that matches `client_pattern` and has the highest release numbers. |
| `spec()` | The catalog entry: `kind`, `title`, `short_title`, `client_file`, `steps` |

reNgine comes with one connector, Burp Suite. Its client is a Montoya extension built from `clients/burp/`. The `connectors` package is mounted into the api image only.

A connector is not registered by hand. The registry looks at every directory under `connectors/` whose name does not start with `_` or `.`. For each one, it imports `connectors.<dir>` and `connectors.<dir>.connector`. It then creates each concrete `ProxyConnector` subclass, checks it and stores it under its `kind`.

The registry rejects a class that is declared wrong with one of these messages.

| Registration message | Cause |
|---|---|
| ``<class> must set `kind`.`` or ``<class> must set `title`.`` | The attribute is empty |
| `<class> declares unknown kind '<kind>'.` | `kind` is not a `ConnectorKind` value |

In both cases the registry raises `ConnectorRegistrationError`. If the module fails to import, the registry skips it and logs `plugin module skipped`.

## Connector token { #the-token }

The client authenticates with a connector token. A project has one connection per kind (`uq_connector_project_kind`). Administrators create, change, rotate and delete connections.

| Item | Value |
|---|---|
| Format | `rngconn_` followed by 48 hexadecimal characters |
| Stored | reNgine stores a SHA-256 hash and the display prefix, which is `rngconn_` and 8 characters |
| Shown | Once, by `POST /api/v1/connectors` and `POST /api/v1/connectors/{id}/rotate` |
| Header | `Authorization: Bearer <token>`. reNgine also accepts the token alone, without `Bearer`. |
| Validity | The token works while the administrator who created the connection is active and is still an administrator |
| Failed attempts | 20 in 15 minutes per client address, then `429` |

`connectors/auth.py` defines the format with `TokenFormat("rngconn_")` from `shared/utils/bearer.py`. The MCP token uses the same format with `rngmcp_`, and an access key with `rngkey_`. [Sign in to the API](api/authentication.md#other-tokens) describes these tokens next to user sessions.

## Client endpoints { #endpoints-your-client-calls }

These endpoints authenticate with the connector token. When a connection that is not paused makes a call, reNgine marks it as connected for 15 seconds, so a polling client stays shown as connected.

| Method and path | What it does |
|---|---|
| `POST /api/v1/connectors/ingest` | Saves a batch of captured requests |
| `GET /api/v1/connectors/actions` | Returns the pending hand-offs. A hand-off is a request that a user sent from reNgine to the proxy. reNgine delivers each action once. |
| `GET /api/v1/connectors/notices` | Returns the pending notices. reNgine delivers each notice once. |
| `GET /api/v1/connectors/targets` | Returns the options for the target picker in the proxy |
| `GET /api/v1/connectors/scope?target_id=` or `?program_id=` | Returns the scope rules that the proxy applies to its own target scope |
| `GET /api/v1/connectors/host?host=` | Returns what reNgine has stored about a host name |
| `POST /api/v1/connectors/findings` | Saves a finding reported from the proxy |

reNgine refuses a call with one of these messages.

| Message | Status | Cause |
|---|---|---|
| `Unknown connector token.` | 401 | The token does not match any connection |
| `The connector is paused.` | 403 | The connection is paused |
| `Too many attempts. Try again in <n> seconds.` | 429 | One address sent 20 failed tokens in 15 minutes |
| `Pass exactly one of target_id or program_id.` | 400 | The call to `/scope` had neither parameter, or both |

## Send captured requests

The client posts captured requests to `/api/v1/connectors/ingest`. reNgine saves them as endpoints with source `proxy`. It saves one endpoint per shape. A shape is a request path where the parts that change, such as ids, are replaced by placeholders. Each item describes one request.

| Field of an item | Limit |
|---|---|
| `url` | 2,000 characters. Required. |
| `method` | 16 characters. Default `GET`. |
| `status_code`, `content_length` | Integers |
| `content_type` | 120 characters |
| `title` | 500 characters |
| `authenticated` | Boolean |
| `source_tool` | `proxy`, `repeater` or `other`. Only `proxy` and `repeater` are recorded. |
| `body_params` | 40 names |
| `request_sample` | 4,000 characters. The request line and headers, with credential values masked. reNgine keeps it when the connection's `capture_bodies` is on. |
| `observed_at` | A timestamp |

A batch is `{"client", "target_id", "program_id", "items"}` with at most 500 items. reNgine refuses unknown fields. reNgine handles each batch in the six steps below. The Record step uses the covering scan of a target, which [How data is stored](data-model.md#runs-and-the-project-view) defines.

| Step | What happens |
|---|---|
| Shape | `shape_for` replaces identifier segments with a placeholder. `/api/users/1234` and `/api/users/9999` both become `/api/users/{id}`. |
| Merge | `prepare()` merges items that have the same signature. The signature is the scheme, host, port, path shape and parameter names. |
| Scope | reNgine matches each host name to a target. If a host name is outside every target, reNgine records it as unassigned and attaches it when a target for it appears. With `only_known_hosts` on, reNgine drops it. |
| Known | A shape is known when a scan recorded the same host name and shape. Parameters that no scan saw raise `new_params`. reNgine raises `unseen_by_scans` only when a settled census scan covers the target. |
| Record | `shared/services/proxy_sync.py` writes each shape into the target's covering scan as an endpoint with source `proxy`. A target with no census scan gets a `Browsing · <connection>` run. |
| Notice | `connectors/notice.py` works out the reasons a shape needs review |

The reply has these fields.

| Result field | What it counts |
|---|---|
| `accepted` | Shapes reNgine kept from the batch |
| `novel` | Shapes this connection had not seen before |
| `dropped` | Items reNgine rejected, plus shapes dropped by `only_known_hosts` |
| `queued` | Shapes of the connection that are in state `new` |
| `recorded` | Endpoint rows reNgine wrote |
| `flagged` | Up to 20 shapes that have a `sensitive`, `admin`, `server_error` or `out_of_scope` notice |

## Requests sent to the proxy

A user sends a finding, web asset, endpoint or browsed shape to the proxy from the interface. `POST /api/v1/connectors/{id}/handoff` builds one raw request for each one and queues it as an action. The sender needs the **Burp Suite** feature. Without it, the endpoint answers `403` with `Burp Suite is not granted to this account.` When the sender does not hold **Secret values**, reNgine replaces secret values with `••••••••` in `request`, `response` and `notes`. It masks the values that scans of the project found on the host, and the other secrets that reNgine's detectors find in the text. [Features](../pentesters/users.md#features) lists the features.

Each action has these fields.

| Field | Content |
|---|---|
| `kind` | `repeater`, `intruder`, `organizer` or `sitemap` |
| `url`, `method`, `label` | The URL and method of the request, and its label |
| `request` | Raw HTTP with CRLF line endings, at most 64,000 characters |
| `response` | The stored response, at most 100,000 characters. reNgine sends a decoded body without `Transfer-Encoding` and `Content-Encoding`, with its own `Content-Length` and `charset=utf-8`. For a binary response it sends the headers only. |
| `notes` | The finding's note, for Organizer and the site map |
| `color` | A Burp highlight name: `red` for critical, `orange` for high, `yellow` for medium, `blue` for low, `gray` for info and unknown |

A poll returns at most 50 actions, oldest first. reNgine deletes an action if the client does not collect it within 60 minutes. A connection can have at most 200 pending actions. After that, the sender gets `The action queue holds 200. Wait for the proxy to collect them.`

`handoff.py` builds each request with three helpers:

- `build_request(method, url, body=, content_type=)` is for a URL that reNgine has no stored request for. It writes an HTTP/1.1 request line, `Host`, the reNgine `User-Agent` and `Accept: */*`.
- `body_for(params, samples, skip, content_type)` writes a body template for the parameters that are not in the URL. For an endpoint, the body is always form-encoded and uses the sample values stored with the endpoint. For a browsed shape, the body is JSON, multipart or XML when the `Content-Type` of its recorded request sample says so, and form-encoded otherwise. The values in that body are empty.
- `restore_headers(request, headers)` puts a run's own header values back where the stored request has the mask.

reNgine masks credential headers. The stored request of a finding or an endpoint has `••••••••` in place of each credential header value, and reNgine queues the action with that mask. When the connection's `restore_credentials` is on, `take_actions` unseals the headers of the run that sent the request. It calls `restore_headers` when the client collects the action, so the real values are put back only at collection.

A hand-off keeps the run id for this restore only when the sender is an administrator or the user who created the run. This applies to every run stored with header values, also when the sender created the run's scan context and scan engine (`_restorable` in `api/app/services/connector.py`). This is stricter than the [credential launch rule](../pentesters/users.md#credential-launch-rule). For every other sender, reNgine queues the action without a run id and the mask stays in place.

## Candidates { #review-what-the-proxy-browsed }

Every shape the proxy sent is a candidate, a row on the connector page that the user queues for a scan or ignores. The endpoints below take a signed-in session and `project_id`. They do not take the connector token. Setting a state and dismissing a domain need the **Triage** feature. `/scan` needs **Scanning**. `/discovered/add` needs **Target editing**. Without the feature, the endpoint answers `403` with `<Feature> is not granted to this account.`

| Method and path | What it does |
|---|---|
| `GET /api/v1/connectors/{id}/candidates` | A page of shapes with `rows`, `total`, `counts` per state and `hosts`. Filters: `state`, `host`, `notice`, `flagged`, `search` and `page` from 1 to 10,000. |
| `POST /api/v1/connectors/{id}/candidates/state` | Body `{"ids", "state"}`, at most 5,000 ids. Sets the state and returns `{"changed": n}`. An unknown state answers `400` with `Unknown state '<state>'.` |
| `POST /api/v1/connectors/{id}/scan` | Body `{"ids"}`, optional. Starts one focused scan per target for the chosen shapes in state `new`, and returns the runs. |
| `GET /api/v1/connectors/{id}/discovered` | Registrable domains that the proxy reached and that no target covers. Each one comes with its reason, hostnames and request count. |
| `POST /api/v1/connectors/{id}/discovered/add` | Body `{"domain"}`. Adds the domain as a target and attaches its shapes. Returns `target_id`, `target_value` and `attached`. |
| `POST /api/v1/connectors/{id}/discovered/dismiss` | Body `{"domain"}`. Hides the domain from the list. |

A candidate has one of the `CandidateState` values: `new`, `queued`, `scanned` or `ignored`. The scan endpoint works in these steps:

1. It reads at most `MAX_QUEUE` (5,000) shapes in state `new`.
2. While the connection's `scan_safe_methods_only` is on, it drops the shapes that have recorded methods and none of them is `GET`, `HEAD` or `OPTIONS`.
3. It drops the shapes whose host a bug bounty program of the project lists as out of scope, and the shapes that have the `out_of_scope` notice. When every chosen shape is dropped this way, the endpoint answers `400` with `<host> is out of scope for <program>.` or `<host> is out of scope.`
4. It groups the shapes by the target that their host belongs to.
5. It seeds at most `MAX_CANDIDATE_SCAN` (200) shapes into each target's run.

The shapes it seeds move to `queued` with the run's id. Each run is a focused run. [Focused rescans](../pentesters/focused-rescans.md#where-focused-runs-come-from) lists it with the other kinds of focused run. When there is nothing to scan, the endpoint answers `400` with `No queued shape belongs to a target in this project.`

## Connection states

Each connection is in one of these states. The state depends on when the client last called and when traffic last arrived.

| State | Condition |
|---|---|
| `paused` | The connection is paused |
| `live` | A request arrived in the last 2 minutes |
| `connected` | The client called an endpoint in the last 15 seconds |
| `stale` | Traffic arrived once, but not in the last 2 minutes, and the client is not polling |
| `idle` | No traffic has arrived |

## Burp client behaviour { #how-the-burp-client-behaves }

[Burp Suite](../pentesters/burp-suite.md#the-rengine-tab-in-burp) shows the settings tab of the extension.

The Burp extension keeps a batch and sends it again after a timeout, a `429` or a `5xx`. It waits from 2 to 30 seconds between tries. The extension does not retry a `4xx`. A `2xx` reply counts as delivered only when it contains `accepted`. The extension gives Burp UTF-8 bytes. It follows the scheme of the endpoint. Over TLS it uses HTTP/2 and falls back to HTTP/1.1. Over plain HTTP it uses HTTP/1.1.

## Where to go next

- [Sign in to the API](api/authentication.md#other-tokens): how connector tokens relate to sessions and MCP tokens.
- [Search endpoints](api/search-endpoints.md): the `source:proxy` endpoints a client saved.
- [Tests and CI](tests-and-ci.md#burp-suite-extension): how the Burp extension is tested.
