---
title: Sign in to the API
description: A script calls the reNgine API with an access key, or signs in with a user account and gets a session in two cookies. This page lists what an access key can call, the sign-in calls, the sign-in limits and the administrator-only operations.
layout: pane
sources:
  - api/app/api/v1/auth.py
  - api/app/api/v1/totp.py
  - api/app/api/deps.py
  - api/app/core/security.py
  - api/app/core/ratelimit.py
  - api/app/core/body_limit.py
  - api/app/core/client_ip.py
  - api/app/config.py
  - api/app/services/totp.py
  - api/app/api/v1/users.py
  - api/app/api/v1/projects.py
  - shared/models/user.py
  - shared/services/project_access.py
  - api/app/utils/validation.py
  - api/app/api/v1/mcp.py
  - api/app/api/v1/connectors.py
  - shared/definitions/auth.py
  - shared/utils/bearer.py
  - mcp/auth.py
  - connectors/auth.py
  - .env.example
  - shared/definitions/access_keys.py
  - shared/models/access_key.py
  - api/app/api/v1/access_keys.py
  - api/app/services/access_keys.py
  - api/app/core/throttle.py
  - api/app/reset_password.py
  - api/app/services/scan_schedule.py
  - shared/services/credential_access.py
  - shared/definitions/api_reference.py
  - tests/api/test_access_keys_routes.py
  - frontend/src/lib/config/access-keys.ts
  - frontend/src/lib/components/access-keys/create-key-dialog.svelte
revised: 2026-12-06
---
An access key is a secret that a script sends in the `Authorization` header. It acts as the user who created it. A user with the **API access** feature creates access keys on the **Profile** page, under **Access keys**, as [Access keys](../../pentesters/access-keys.md) shows. The other way in is a session: `POST /api/v1/auth/login` signs in, and reNgine sets two cookies. One is an access token for the calls. The other is a refresh token that gets a new access token when the old one expires. The sign-in answer does not include the tokens, so the script has to keep the cookies in a cookie jar. An administrator creates the accounts under [Users and two-factor authentication](../../pentesters/users.md).

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Call the API with an access key { #access-keys }

1. **Create a key.** On the **Profile** page, open the **Access keys** tab and select **New key**. Enter a **Name**, choose **Access** and **Expires**, enter the **Current password** of the account, and select **Create key**. reNgine shows the key once, with the sentence `Shown once. Only a hash is stored.` and a first curl request. <span class="rn-ref" data-tab="curl" data-mark="key">Shown in the pane</span>
2. **Send the key.** Put it in every request as `Authorization: Bearer rngkey_…`. The request needs no cookie and no sign-in call. <span class="rn-ref" data-tab="curl" data-mark="key-call">Shown in the pane</span>
3. **Check who the key is.** `GET /api/v1/auth/me` returns the owner of the key. Through a key, `is_superuser` is always `false`. <span class="rn-ref" data-tab="curl" data-mark="key-me">Shown in the pane</span>

The API reference at `/profile/api-reference` lists the operations a key can call, with a curl request for each one. The button **API reference** on the **Access keys** tab opens it. See [Get started with the API](index.md#api-reference).

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Access key</b><span>asm.example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="key">the key, shown once</div>

```text
rngkey_3f9a1c7e5b2d4f6a8c0e1b3d5f7a9c2e4b6d8f0a1c3e5b7d
```

<div class="rn-pane-label" data-mark="key-call">request · web assets that answer 200</div>

```bash
# RENGINE=https://asm.example.com
curl -X POST "$RENGINE/api/v1/subdomains/search?project_id=$PROJECT_ID" \
  -H "Authorization: Bearer $RENGINE_KEY" \
  -H "Content-Type: application/json" \
  -d '{"q": "status:200"}'
```

<div class="rn-pane-label" data-mark="key-me">request · the owner of the key</div>

```bash
curl "$RENGINE/api/v1/auth/me" -H "Authorization: Bearer $RENGINE_KEY"
```
///

/// tab | Python
<div class="rn-pane-label">httpx client with an access key</div>

```python
import os
import httpx

client = httpx.Client(
    base_url="https://asm.example.com/api/v1",
    headers={"Authorization": f"Bearer {os.environ['RENGINE_KEY']}"},
)

r = client.post("/subdomains/search",
                params={"project_id": PROJECT_ID},
                json={"q": "status:200"})
r.raise_for_status()
print(r.json()["total"])
```
///

</div>
</div>

## Access keys { #access-key-rules }

An access key is `rngkey_` followed by 48 hexadecimal characters. reNgine stores only its SHA-256 hash and a display prefix, `rngkey_` followed by the first 8 characters. A key authenticates as its owner. It opens the projects its owner opens, by the same project membership rule as a session. An account can hold at most 20 keys that are not revoked and not expired.

Each key has one of two access levels. The level is set when the key is created and does not change.

| **Access** | API value | What the key can call |
|---|---|---|
| **Read** | `read` | `GET` and `HEAD` operations, and the `POST` operations that only read. reNgine shows the hint `Search, list, export and compare.` |
| **Read and write** | `write` | Every operation a Read key can call, and every other operation a key is allowed to call. reNgine shows the hint `Also targets, scans, triage and notes.` |

A key expires after 30 days, 90 days, 1 year, or never. The labels are **30 days**, **90 days**, **1 year** and **No expiry**, and **90 days** is the default.

### What a Read key calls { #read-key }

These `POST` operations only read, so a Read key can call them. Every other `POST`, and every `PUT`, `PATCH` and `DELETE`, needs Read and write.

| Area | Operations |
|---|---|
| Searches | `POST /api/v1/<dimension>/search` and its `/counts`, `/groups`, `/leads` and `/tabs`, for `subdomains`, `ips`, `ports`, `endpoints` and `vulnerabilities` |
| Other searches | `POST /api/v1/subdomains/search/renders`, `POST /api/v1/vulnerabilities/search/issues`, `POST /api/v1/secrets/search` with `/counts` and `/groups`, `POST /api/v1/software/search` with `/counts`, `POST /api/v1/vuln-templates/search` |
| Timelines | `POST /api/v1/subdomains/timeline`, `/api/v1/subdomains/timeline/renders`, `/api/v1/ports/timeline`, `/api/v1/vulnerabilities/timeline` |
| Endpoint tree | `POST /api/v1/endpoints/tree`, `/tree/hosts`, `/tree/leaves`, `/api/v1/endpoints/gone` |
| Exports | `POST /api/v1/exports` |
| Exposures | `POST /api/v1/interest/project`, `POST /api/v1/interest/scan/{scan_id}` |
| Targets | `POST /api/v1/targets/{target_id}/assets` |
| ViewDNS | `POST /api/v1/tools/viewdns/cached-counts` |

Three `GET` operations need Read and write, because each call spends the ViewDNS quota: `GET /api/v1/tools/viewdns/reverse-ip/{host}`, `GET /api/v1/tools/viewdns/reverse-ns/{nameserver}` and `GET /api/v1/tools/viewdns/reverse-whois`.

### What no key calls { #refused }

reNgine refuses these operations for every access key, Read and write alike, with 403 `Access keys cannot call this endpoint.`

| Area | Operations |
|---|---|
| Administrator operations | Every operation in [Administrator operations](#administrator-operations) |
| Sign-in and account | Everything under `/api/v1/auth`, except `GET /api/v1/auth/me` |
| Access keys | Everything under `/api/v1/access-keys` |
| Provider keys | Everything under `/api/v1/api-keys` |
| Agents | Everything under `/api/v1/mcp` |
| Connectors | Everything under `/api/v1/connectors` |
| Remote control | Everything under `/api/v1/remote-control` |
| Ask and Investigate | Everything under `/api/v1/ask` and `/api/v1/investigate` |
| Event stream | Everything under `/api/v1/events` |
| Exposure judging | `POST /api/v1/interest/scan/{scan_id}/judge`, `POST /api/v1/interest/scan/{scan_id}/suggestions` |
| Reports | `POST /api/v1/reports`, `POST /api/v1/reports/{report_id}/retry` |

So a script creates, lists and revokes access keys with a session, not with a key.

### An administrator's key { #administrator-key }

A key that an administrator creates has no administrator rights. Through the key, the owner is a standard user:

- `GET /api/v1/auth/me` returns `is_superuser` `false`.
- Every administrator operation answers 403 `Access keys cannot call this endpoint.`
- The [credential launch rule](../../pentesters/users.md#credential-launch-rule) applies as for a standard user. The key cannot launch with a scan engine or scan context that another user created with credentials.
- The key opens the projects its owner opens. An administrator's key therefore opens every project.
- `POST /api/v1/projects` works when the owner can create projects, and the project is created as the owner creates it.

A schedule created through a key has `created_with_key` set. Its scans start with the rights of a standard user, even when the owner is an administrator. The flag is also set when the creator of the schedule changes its engine, context or targets through a key. It is cleared when the creator changes them with a session.

### Answers to a key { #key-answers }

These are the answers that are specific to an access key:

| Status | `detail` | When |
|---|---|---|
| 401 | `Access key is invalid, expired or revoked.` | The key is unknown, expired or revoked, or its owner is inactive. The response has the header `WWW-Authenticate: Bearer`. |
| 403 | `Access keys cannot call this endpoint.` | The operation is in [What no key calls](#refused) |
| 403 | `Access key is read-only.` | A Read key called an operation that needs Read and write |
| 403 | `API access is not granted to this account.` | The owner of the key does not hold **API access**. reNgine does not revoke the key. It works again when an administrator grants the feature. |
| 403 | `{Feature} is not granted to this account.` | The owner of the key does not hold the feature the operation needs, such as **Scanning**. See [Features](../../pentesters/users.md#features). |
| 429 | `Too many attempts. Try again in {n} seconds.` | 50 failed key attempts from the client address in 15 minutes |
| 503 | `The rate limiter is unavailable. Check that the redis service is running.` | reNgine cannot reach Redis. A request with a key gets this answer, valid or not. |

Failed key attempts count per client address, in their own counter. When the counter reaches 50, reNgine refuses every key from that address until the 15 minutes end.

### Last use { #last-use }

Each key records when it was last used, the client address and the number of calls. reNgine writes `last_used_at`, `last_used_ip` and `use_count` at most once a minute. The calls in between are counted in Redis and added at the next write.

### Revocation { #key-revocation }

A revoked key stops working at once. These events revoke keys:

| Event | Keys revoked |
|---|---|
| **Revoke** in the row menu of a key, `DELETE /api/v1/access-keys/{key_id}` | That key |
| An administrator revokes a key, `DELETE /api/v1/users/{user_id}/access-keys/{key_id}` | That key |
| Password change, `POST /api/v1/auth/change-password` | Every key of the account |
| Username change, `POST /api/v1/auth/change-username` | Every key of the account |
| Turning two-factor authentication on or off | Every key of the account |
| `rengine reset-password` | Every key of the account |
| Deactivating the account, `PATCH /api/v1/users/{user_id}` with `is_active` `false` | Every key of the account |
| Deleting the account | reNgine deletes the keys with the account |

An expired key stays in the list with the label **Expired** until it is revoked.

### Access key operations { #access-key-operations }

These operations manage keys. They need a session, as the section above says.

| Operation | Who | What it does |
|---|---|---|
| `GET /api/v1/access-keys` | Any user | Lists the keys of the account that are not revoked, newest first |
| `POST /api/v1/access-keys` | A user with **API access** | Creates a key and returns 201 |
| `DELETE /api/v1/access-keys/{key_id}` | Any user | Revokes one key of the account and returns 204 |
| `GET /api/v1/users/{user_id}/access-keys` | An administrator | Lists the keys of another account |
| `DELETE /api/v1/users/{user_id}/access-keys/{key_id}` | An administrator | Revokes one key of another account and returns 204 |

An administrator cannot create a key for another account.

`POST /api/v1/access-keys` takes these fields. The API refuses any other field with 422.

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `name` | body | string, 1 to 80 characters | Yes | | The name of the key. Spaces at the start and end are removed. |
| `access` | body | `read` or `write` | No | `read` | The access level |
| `expires_in_days` | body | `30`, `90`, `365` or null | No | `90` | Days until the key expires. `null` means no expiry. |
| `current_password` | body | string, at most 1,024 characters | Yes | | The password of the account that creates the key |

The list returns `AccessKeyRead` objects with `id`, `name`, `prefix`, `access`, `expires_at`, `expired`, `last_used_at`, `last_used_ip`, `use_count` and `created_at`. The create call returns the same fields and two more: `key`, the full key, and `first_request`, a curl request to `POST /api/v1/subdomains/search` with the query `status:200`. The request and the `curl` of each operation in `GET /api/v1/reference` use the first entry of `CORS_ORIGINS` as the address of the instance. The full key is in this response only.

| Status | `detail` | When |
|---|---|---|
| 400 | `Current password is required.` | `current_password` is empty |
| 403 | `Current password is incorrect.` | The password is wrong. It counts toward the current-password limit in [Sign-in limits](#sign-in-limits). |
| 403 | `API access is not granted to this account.` | The account does not hold **API access** |
| 409 | `An account holds at most 20 access keys.` | The account already holds 20 keys that are not revoked and not expired |
| 404 | `Access key not found.` | The key does not exist, belongs to another account or is already revoked |
| 404 | `User not found.` | The administrator operations, for an unknown account |
| 422 | `msg` `Value error, Enter a name.` | The name is only spaces |
| 422 | `msg` `Value error, Choose an expiry: 30 days, 90 days, 1 year or No expiry.` | `expires_in_days` is not one of the four values |
| 429 | `Too many attempts. Try again in {n} seconds.` | Five wrong passwords within 15 minutes |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Sign in and call the API

1. **Sign in.** Send the username and password to `POST /api/v1/auth/login`. If the account has no two-factor authentication, the answer is `{"mfa_required": false, "mfa_token": null}` and reNgine sets both cookies. <span class="rn-ref" data-tab="curl" data-mark="login">Shown in the pane</span>
2. **Enter the second factor, if the account has one.** For an account with [two-factor authentication](../../pentesters/users.md#log-in-with-the-second-factor), the answer is `{"mfa_required": true, "mfa_token": "<token>"}` and reNgine does not set a cookie yet. Within five minutes, send the `mfa_token` to `POST /api/v1/auth/2fa/login` with a code from the authenticator app or a backup code. That answer sets both cookies. <span class="rn-ref" data-tab="curl" data-mark="mfa">Shown in the pane</span>
3. **Call the API.** Send the `access_token` cookie, or send the same token as `Authorization: Bearer <token>`. When a request has a bearer header, reNgine uses only the header to authenticate it. A bearer value that starts with `rngkey_` is read as an access key. <span class="rn-ref" data-tab="curl" data-mark="call">Shown in the pane</span>
4. **Refresh when the access token expires.** The access token lasts 30 minutes by default. When a call returns 401, send the `refresh_token` cookie to `POST /api/v1/auth/refresh`. The response is 204 with a new pair of cookies. <span class="rn-ref" data-tab="curl" data-mark="refresh">Shown in the pane</span>
5. **Sign out.** `POST /api/v1/auth/logout` revokes every token in the request and clears both cookies. <span class="rn-ref" data-tab="curl" data-mark="logout">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Session</b><span>asm.example.com</span></div>

/// tab | curl
<div class="rn-pane-label" data-mark="login">request · sign in</div>

```bash
# RENGINE=https://asm.example.com
curl -c jar -X POST "$RENGINE/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "rengine", "password": "'"$PASSWORD"'"}'
```

<div class="rn-pane-label">response · 200</div>

```json
{ "mfa_required": false, "mfa_token": null }
```

<div class="rn-pane-label" data-mark="mfa">request · second factor</div>

```bash
curl -c jar -X POST "$RENGINE/api/v1/auth/2fa/login" \
  -H "Content-Type: application/json" \
  -d '{"mfa_token": "'"$MFA_TOKEN"'", "code": "492039"}'
```

<div class="rn-pane-label" data-mark="call">request · call</div>

```bash
curl -b jar "$RENGINE/api/v1/auth/me"
```

<div class="rn-pane-label">response · 200</div>

```json
{
  "id": "4c1e8a2b-7d3f-4b6a-9e05-2f8c1d7a6b3e",
  "username": "rengine",
  "email": "admin@asm.example.com",
  "is_active": true,
  "is_superuser": true,
  "can_create_projects": false,
  "totp_enabled": false,
  "created_at": "2026-10-01T09:12:44.512031Z",
  "updated_at": null,
  "project_ids": ["9b2f6d4e-1c3a-4f5b-8e7d-0a1b2c3d4e5f"],
  "features": ["scans", "scan_setup", "tripwires", "targets", "triage", "delete",
               "secrets", "reporting", "issues", "burp", "toolbox", "api_access"],
  "effective_features": ["scans", "scan_setup", "tripwires", "targets", "triage",
                         "delete", "secrets", "reporting", "issues", "burp", "ai",
                         "toolbox", "remote_control", "api_access"]
}
```

<div class="rn-pane-label" data-mark="refresh">request · refresh</div>

```bash
curl -b jar -c jar -X POST "$RENGINE/api/v1/auth/refresh"
```

<div class="rn-pane-label" data-mark="logout">request · sign out</div>

```bash
curl -b jar -c jar -X POST "$RENGINE/api/v1/auth/logout"
```
///

/// tab | Python
<div class="rn-pane-label">httpx client with a cookie jar</div>

```python
import httpx

client = httpx.Client(base_url="https://asm.example.com/api/v1")

r = client.post("/auth/login",
                json={"username": USERNAME, "password": PASSWORD})
r.raise_for_status()
step = r.json()
if step["mfa_required"]:
    r = client.post("/auth/2fa/login",
                    json={"mfa_token": step["mfa_token"], "code": CODE})
    r.raise_for_status()

def call(method, url, **kwargs):
    r = client.request(method, url, **kwargs)
    if r.status_code == 401:
        client.post("/auth/refresh").raise_for_status()
        r = client.request(method, url, **kwargs)
    r.raise_for_status()
    return r

me = call("GET", "/auth/me").json()
client.post("/auth/logout")
```

<div class="rn-pane-label">bearer header</div>

```python
token = client.cookies["access_token"]
headers = {"Authorization": f"Bearer {token}"}
httpx.get("http://127.0.0.1:8000/api/v1/auth/me", headers=headers)
```
///

</div>
</div>

## Scripts and automation { #automate-without-a-browser }

A script authenticates with an [access key](#access-keys) or with a session. A key needs no sign-in call and no refresh. Two-factor authentication on the account does not apply to it. A key cannot call the operations in [What no key calls](#refused), so a script that needs one of them signs in. The [MCP and connector tokens](#other-tokens) work only on their own endpoints.

This table lists the rules for a script:

| Rule | What to do |
|---|---|
| Key | Create a Read key when the script only searches, lists, exports and compares. Choose an expiry, and keep the key in a secret store. A password change, a username change or a two-factor change on the account revokes every key, as [Revocation](#key-revocation) lists. |
| Account | Give the script its own [standard user](../../pentesters/users.md#privilege-levels) and keep its password in a secret store. A standard user opens only the projects it is a member of, so add the account to the projects the script calls. Leave two-factor authentication off on that account, so that one call sets the cookies. Only the account holder can turn it on or off. |
| Session | Sign in once for each job and keep the cookie jar. A job that runs longer than 30 minutes refreshes when it gets a 401, as the Python tab shows. Each refresh sets a new refresh token that lasts 7 days, so a job that keeps refreshing keeps its session. |
| Lifetime | `ACCESS_TOKEN_EXPIRE_MINUTES` in `api.env` sets how long the access token lasts. A higher value applies to the whole instance, including browser sessions. The code sets no upper limit. |
| Wrong password | Ten failed sign-ins for the same username and client address in 15 minutes lock the script out. See [Sign-in limits](#sign-in-limits). |

## Session tokens

reNgine uses three tokens for sign-in and sessions. The table lists where each one is, how long it lasts and which calls accept it.

| Token | Carried in | Default lifetime | Setting | Accepted by |
|---|---|---|---|---|
| Access | `access_token` cookie | 30 minutes | `ACCESS_TOKEN_EXPIRE_MINUTES` | Every operation that needs authentication, as the cookie or as `Authorization: Bearer` |
| Refresh | `refresh_token` cookie | 7 days | `REFRESH_TOKEN_EXPIRE_DAYS` | `POST /api/v1/auth/refresh`, as the cookie only |
| Second factor | `mfa_token` in the login response | 5 minutes | Fixed | `POST /api/v1/auth/2fa/login`, once |

Both cookies have the attributes in this table.

| Attribute | Value |
|---|---|
| `HttpOnly` | Set |
| `Secure` | Set when `DEBUG` is false |
| `SameSite` | `Lax` |
| `Path` | `/` |
| `Max-Age` | The token lifetime in seconds |

The tokens are JWTs signed with HS256 and `JWT_SECRET_KEY`. Each token contains its type and a unique `jti`. A token sent where reNgine expects another type gets 401 `Invalid token type.` When `JWT_SECRET_KEY` changes, every token that reNgine has already issued stops working. See [Configuration variables](../../reference/configuration.md).

On the plain-HTTP [API port](index.md#call-the-api-directly-on-the-host), httpx does not send the `Secure` cookies back. Send `access_token` as a bearer header there, as the Python tab shows.

## Sign-in requests

This section lists the fields that the two sign-in calls take and return. Neither call needs a session.

`POST /api/v1/auth/login` takes these fields.

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `username` | body | string, at most 50 characters | Yes | | The username of the account. It must match exactly. |
| `password` | body | string, at most 1,024 characters | Yes | | The password of the account |

`POST /api/v1/auth/2fa/login` takes these fields.

| Name | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `mfa_token` | body | string, at most 2,048 characters | Yes | | The `mfa_token` from the login response |
| `code` | body | string, at most 32 characters | Yes | | A six-digit authenticator code or a backup code of the form `xxxx-xxxx` |

Both calls return a `LoginResponse` with these fields.

| Field | Type | Description |
|---|---|---|
| `mfa_required` | boolean | `true` when the account needs a second factor. In that case reNgine sets no cookie. |
| `mfa_token` | string or null | The second-factor token. It is valid for five minutes and works once. |

An authenticator code changes every 30 seconds. reNgine accepts the current code, the one before it and the one after it. Each code works once for an account. A backup code also works once. An account gets ten backup codes when two-factor authentication is turned on.

A request body under `/api/v1/auth/` can be at most 64 KB. A larger body gets 413 `The request body is larger than the 64 KB limit.`

## Refresh

Each refresh replaces both tokens.

| Rule | Behaviour |
|---|---|
| Input | The `refresh_token` cookie. reNgine does not read a bearer header here. |
| Success | 204. New `access_token` and `refresh_token` cookies. |
| Rotation | reNgine revokes the refresh token that was sent. It still works for 30 seconds after its first refresh. |
| Reuse after the 30 seconds | reNgine revokes every token of the account and the call returns 401 `Refresh token has been revoked.` The account is signed out on every client. |

## Sign out

`POST /api/v1/auth/logout` does not need a session. It revokes the `access_token` cookie, the `refresh_token` cookie and a bearer token if the request has one. Each token stays revoked for the rest of its lifetime. The call also clears both cookies and returns `{"message": "Logged out"}`.

## Token revocation { #when-sessions-end }

The events in this table revoke tokens before they expire. [Security model](../../pentesters/security-model.md#token-revocation) describes the same events for the browser session.

| Event | Tokens revoked |
|---|---|
| `POST /api/v1/auth/logout` | The tokens in the request |
| Password change, `POST /api/v1/auth/change-password` | Every token of the account. The client that made the call gets new cookies. |
| Turning on two-factor authentication, `POST /api/v1/auth/2fa/verify` | Every token of the account. The client that made the call gets new cookies. |
| Turning off two-factor authentication, `POST /api/v1/auth/2fa/disable` | Every token of the account. The client that made the call gets new cookies. |
| Changing `is_active`, `is_superuser`, `can_create_projects` or `features` of the account, `PATCH /api/v1/users/{user_id}` | Every token of the account |
| Changing the projects of the account, `PUT /api/v1/users/{user_id}/projects` | Every token of the account |
| Using a refresh token again after the 30 seconds | Every token of the account |

A revoked token gets 401 `Token has been revoked.` An inactive account gets 403 `Account is inactive.`

The events that revoke access keys are listed in [Revocation](#key-revocation). Of the changes an administrator makes with `PATCH /api/v1/users/{user_id}`, only setting `is_active` to `false` revokes the keys of the account.

## Sign-in limits

reNgine counts failed attempts in Redis. When a counter reaches its limit, reNgine refuses more attempts. The time window starts at the first failure.

| Counter | Limit | Window |
|---|---|---|
| Failed sign-ins per username and client address | 10 | 15 minutes |
| Failed sign-ins per client address | 50 | 15 minutes |
| Failed second-factor codes per account | 5 | 5 minutes |
| Failed second-factor codes per account | 30 | 24 hours |
| Failed current-password confirmations per account | 5 | 15 minutes |

- When a counter is at its limit, reNgine refuses the request before it checks the password or code. The answer is 429 `Too many attempts. Try again in {n} seconds.` reNgine leaves out the second sentence when the counter has no time left to report.
- A successful sign-in clears the counter for its username and address.
- Second-factor failures in the web sign-in and in remote control over Telegram count toward the same limit for the account.
- The client address is the address of the client that uvicorn works out through the trusted proxy.
- When reNgine cannot reach Redis, these limiters refuse the request with 503 `The rate limiter is unavailable. Check that the redis service is running.`

The request limit for the whole instance also applies to every operation, except the paths that are exempt from it. See [Errors, limits and counts](errors.md#global-rate-limit).

## Administrator operations

reNgine has two [privilege levels](../../pentesters/users.md#privilege-levels): user and administrator. Only administrators can call 95 of the operations. A user who calls one gets 403 `Administrator access is required.` An access key gets 403 `Access keys cannot call this endpoint.` for each of them, including an administrator's key. [All paths](../../reference/http-api.md) shows who can call each operation.

| Area | Administrator-only operations |
|---|---|
| Users | `GET` and `POST /api/v1/users`, `PATCH` and `DELETE /api/v1/users/{user_id}`, `PUT /api/v1/users/{user_id}/projects`, `GET /api/v1/users/{user_id}/access-keys`, `DELETE /api/v1/users/{user_id}/access-keys/{key_id}` |
| Provider keys | Every operation under `/api/v1/api-keys` |
| MCP | `PATCH /api/v1/mcp/settings`, `GET /api/v1/mcp/calls`, every operation under `/api/v1/mcp/tokens` |
| Remote control | Every operation under `/api/v1/remote-control/channels/{channel}` except `GET .../status` and `GET .../commands` |
| Connectors | `POST /api/v1/connectors`, `PATCH` and `DELETE /api/v1/connectors/{connector_id}`, `POST .../rotate` |
| Out-of-band testing | `PATCH /api/v1/oast`, `POST /api/v1/oast/reset`, `POST /api/v1/oast/test` |
| Check library | `POST /api/v1/vuln-templates/sync`, `POST /api/v1/vuln-templates/upload`, `PATCH` and `DELETE /api/v1/vuln-templates/{template_id}`, `PUT .../source` |
| Threat intelligence and datasets | `PUT /api/v1/threat-intel/auto-sync`, `POST /api/v1/threat-intel/sync`, `POST /api/v1/datasets/{kind}/sync` |
| Bug bounty | `POST /api/v1/bounty-programs/events/seen`, `PUT /api/v1/bounty-programs/settings`, `POST /api/v1/bounty-programs/sync`, `POST /api/v1/bounty-programs/sync-feed`, `POST /api/v1/bounty-programs/{platform}/{handle}/sync` |
| Wordlists | `POST /api/v1/wordlists`, `DELETE /api/v1/wordlists/{wordlist_id}` |
| Reports | `POST /api/v1/reports/themes`, `DELETE /api/v1/reports/themes/{slug}`, `POST /api/v1/reports/fonts`, `DELETE /api/v1/reports/fonts/{slug}`, `PUT /api/v1/reports/defaults` |
| AI | `PATCH /api/v1/ai/settings`, `POST /api/v1/ai/connections`, `PATCH` and `DELETE /api/v1/ai/connections/{connection_id}`, `POST .../use`, `POST .../test`, `POST /api/v1/ai/models`, `POST /api/v1/ai/test`, `DELETE /api/v1/ai/cache` |
| Instance | `PATCH /api/v1/instance-settings`, `GET /api/v1/health/queues`, every operation under `/api/v1/proxies` and `/api/v1/notification-channels` |
| Issue trackers | `POST /api/v1/issue-trackers`, `POST /api/v1/issue-trackers/test`, `PUT /api/v1/issue-trackers/routes`, `DELETE /api/v1/issue-trackers/routes/{route_id}`, `PATCH` and `DELETE /api/v1/issue-trackers/{tracker_id}`, `POST .../test`, `GET .../destinations`, `GET .../issue-types` |
| Onboarding | `PATCH /api/v1/onboarding/progress`, `POST /api/v1/onboarding/complete`, `GET` and `PUT /api/v1/onboarding/ai` |

`POST /api/v1/projects` accepts an administrator or an account with `can_create_projects` set. Any other account gets 403 `This account cannot create projects.` The account that creates a project becomes a member of it. A project created by a standard user gets a slug with a random suffix.

`GET /api/v1/auth/me` and the users operations return `can_create_projects` and `project_ids`, the projects the account is a member of. An administrator opens every project, whatever `project_ids` holds. They also return `features`, the features stored for the account, and `effective_features`, the features the account holds in the current instance mode. An administrator holds every feature the mode offers, whatever `features` holds. The `GET /api/v1/auth/me` example in [Sign in and call the API](#sign-in-and-call-the-api) is from corporate mode. In bug bounty mode, `effective_features` also has `bounty_hub` after `toolbox`.

If a scan engine or scan context contains credentials, only its creator or an administrator can launch a scan with it. Another user gets 403 `Engine {name} carries credentials. Its creator or an administrator can launch with it.`, or the same sentence for a context.

## Other tokens

MCP clients and connectors have their own tokens. These tokens work only on their own endpoints. Every other operation refuses them with 401 `Invalid or expired token.`

| Token | Format | Accepted by |
|---|---|---|
| MCP token | `rngmcp_` followed by 48 hexadecimal characters | `POST /api/v1/mcp` and the stdio transport. See [Control what an agent can do](../../agents/mcp/capabilities.md). |
| Connector token | `rngconn_` followed by 48 hexadecimal characters | `/api/v1/connectors/ingest`, `/actions`, `/targets`, `/notices`, `/findings`, `/scope` and `/host`. See [Burp Suite](../../pentesters/burp-suite.md). |

An [access key](#access-keys) starts with `rngkey_` and works on the rest of the API. The keys saved under `/api/v1/api-keys` are different. reNgine uses them to sign in to third-party data providers.

## Errors

| Status | `detail` | What to do |
|---|---|---|
| 400 | `Current password is required.` | Send `current_password` with a password change, a username change, two-factor setup or a new access key. |
| 401 | `Not authenticated.` | Send an access key, the `access_token` cookie or a bearer header. |
| 401 | `Invalid or expired token.` | Refresh the session, or sign in again. |
| 401 | `Token has been revoked.` | Sign in again. |
| 401 | `Invalid token type.` | Send the access token. |
| 401 | `Invalid token payload.` | The token has no account in it. Sign in again. |
| 401 | `Invalid user ID in token.` | The account identifier in the token is not a UUID. Sign in again. |
| 401 | `User not found.` | The account no longer exists. |
| 401 | `Incorrect username or password.` | Check the username and password. |
| 401 | `Invalid or expired MFA token.` | Sign in again to get a new `mfa_token`. |
| 401 | `MFA token has been used.` | Sign in again to get a new `mfa_token`. |
| 401 | `Invalid verification code.` | Send the current code or an unused backup code. |
| 401 | `The stored two-factor secret is unreadable. Use a backup code.` | Sign in with a backup code. |
| 401 | `Refresh token not found.` | Send the `refresh_token` cookie. |
| 401 | `Invalid or expired refresh token.` | Sign in again. |
| 401 | `Refresh token has been revoked.` | Sign in again. reNgine ended every session of the account. |
| 401 | `Access key is invalid, expired or revoked.` | Create a new access key, or ask an administrator to reactivate the account. |
| 403 | `Account is inactive.` | Ask an administrator to reactivate the account. |
| 403 | `Access keys cannot call this endpoint.` | Call the operation with a session. See [What no key calls](#refused). |
| 403 | `Access key is read-only.` | Use a key with **Read and write**. |
| 403 | `Current password is incorrect.` | Send the current password of the account with the password change, username change, two-factor setup or new access key. |
| 403 | `API access is not granted to this account.` | An administrator grants **API access** in the **Access** dialog. |
| 403 | `{Feature} is not granted to this account.` | An administrator grants the feature in the **Access** dialog. See [Features](../../pentesters/users.md#features). |
| 403 | `Secret values are masked for this account.` | An administrator grants **Secret values** in the **Access** dialog. Grouping secrets by value and downloading an export written unmasked need it. |
| 403 | `Administrator access is required.` | Call with an administrator account. |
| 403 | `This account cannot create projects.` | An administrator turns on **Can create projects** for the account, or creates the project. |
| 413 | `The request body is larger than the 64 KB limit.` | Send a smaller body. |
| 429 | `Too many attempts. Try again in {n} seconds.` | Wait until the time window ends. reNgine leaves out the second sentence when the counter has no time left to report. |
| 503 | `The rate limiter is unavailable. Check that the redis service is running.` | Start the redis service. |

Every 401 response in this table has the header `WWW-Authenticate: Bearer`, except `Invalid verification code.` and `The stored two-factor secret is unreadable. Use a backup code.` from `POST /api/v1/auth/2fa/login`.

`POST /api/v1/auth/change-password` checks the new password against the password rule. If the password fails the rule, the call returns 422 with this `detail`:

```json
[{ "loc": ["body", "new_password"], "msg": "Value error, Password must be at least 10 characters.", "type": "value_error" }]
```

The `msg` is `Value error, Password must be at least 10 characters.` or `Value error, Password is too weak. Use a longer password that is not a common word or pattern.` A password that is weak only because it contains the username or email address gets `Password is too weak. Use a longer password that is not a common word or pattern.` with no prefix. A new password longer than 1,024 characters gets `type` `string_too_long` with `msg` `String should have at most 1024 characters`. [Validation errors](errors.md#validation-errors) explains the list.

## Where to go next

- [Access keys](../../pentesters/access-keys.md): create, list and revoke keys on the **Profile** page.
- [Get started with the API](index.md): the base URL and the conventions that every call follows.
- [Add a target](create-target.md): the first call that most scripts make after they sign in.
- [Errors, limits and counts](errors.md): the request limit that applies in addition to the sign-in counters above.
