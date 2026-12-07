---
title: Query language
description: "This page describes the reNgine query language. It has the rules for fields, operators, connectors, lists, ranges, regular expressions, dates and free text. It also lists the limits and the error messages."
sources:
  - shared/definitions/asset_query.py
  - shared/services/asset_query/parser.py
  - shared/services/asset_query/values.py
  - shared/services/asset_query/terms.py
revised: 2026-12-07
generated: scripts/gen_query.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_query.py` and it reads `data/query-schema.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

A query is a line of text that selects results, such as `tech:nginx is:live`. reNgine accepts a query in three places.

- The query bar of every result table.
- The `q` field of the search operations of the HTTP API.
- The `query` argument of the MCP tool `query_assets`.

The rules are the same in all three. [Search the attack surface](../../pentesters/query.md) is the step-by-step introduction.

## Dimensions

A dimension is one of the seven types of result. Each dimension has its own fields and flags, listed on its page.

| Dimension | One row | Fields | Flags | Search API |
|---|---|---|---|---|
| [Web assets](web-assets.md) | One hostname recorded by one scan (a subdomains row), with the HTTP response probed on it. | 52 | 18 | `POST /api/v1/subdomains/search` |
| [Endpoints](endpoints.md) | One URL (host, path and parameter shape) recorded by one scan (an endpoints row). | 27 | 20 | `POST /api/v1/endpoints/search` |
| [Services](services.md) | One open port on one address recorded by one scan (a ports row), joined to the address, its hostnames and the HTTP response on that port. | 22 | 14 | `POST /api/v1/ports/search` |
| [IP addresses](ips.md) | One distinct IP address across the scans in scope, folded from resolved hostnames, ports, HTTP assets and ip_addresses rows. One row serves every target that shares the address. | 18 | 13 | `POST /api/v1/ips/search` |
| [Vulnerabilities](vulnerabilities.md) | One finding: one check that fired at one location in one scan (a vulnerabilities row, unique per scan and fingerprint). | 31 | 19 | `POST /api/v1/vulnerabilities/search` |
| [Software](software.md) | One software CVE: one published CVE inferred for one software name and version on one asset in one scan (a software_cves row). | 19 | 14 | `POST /api/v1/software/search` |
| [Secrets](secrets.md) | One distinct value a detector matched in a stored response, per scan (a secrets row), with its sightings. | 12 | 6 | `POST /api/v1/secrets/search` |

## Terms

A query is a list of terms. A term is `field<operator>value`, a flag such as `is:live`, or a bare word. A bare word is a word on its own, with no field name. A row must match both of two terms that are next to each other. This table has examples of common queries.

| Query | Matches |
|---|---|
| `status:200`{ .rn-q } | Rows whose status equals 200 |
| `tech:nginx is:live`{ .rn-q } | Live rows whose technology contains nginx |
| `is:live and (status:403 or status:401)`{ .rn-q } | Live rows that answer 403 or 401 |
| `title:"sign in"`{ .rn-q } | Rows whose title contains the phrase sign in |
| `tech:[nginx,apache]`{ .rn-q } | Rows whose technology contains either value |
| `status:200..399`{ .rn-q } | Rows with a status from 200 to 399, both included |
| `not is:cdn`{ .rn-q } | Rows that are not served through a CDN |
| `jenkins`{ .rn-q } | Rows where any free-text field contains jenkins |

## Operators

The operator sets how reNgine compares a field with the value.

| Operator | Meaning |
|---|---|
| `:` | Contains, or equals for numbers and flags |
| `=` | Exact match |
| `!=` | Not equal |
| `>` | Greater than |
| `>=` | Greater than or equal |
| `<` | Less than |
| `<=` | Less than or equal |
| `~` | Matches regular expression |
| `!~` | Does not match regular expression |

### Operators by type

The operators that a field accepts depend on its type. Each dimension page gives the type of its fields. This table lists the operators of each type and how they match.

| Type | Operators | Matching |
|---|---|---|
| `string` | `:` `=` `!=` `~` `!~` | `:` contains the value and `=` equals it, both in any case. `!=` does not equal it, and also matches rows with no value. `~` and `!~` take a regular expression, in any case. |
| `enum` | `:` `=` `!=` | Depends on the field. See the field reference of its dimension. |
| `number` | `:` `=` `!=` `>` `>=` `<` `<=` | `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare. `!=` also matches rows with no value. |
| `bytes` | `:` `=` `!=` `>` `>=` `<` `<=` | `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare. `!=` also matches rows with no value. |
| `duration` | `:` `=` `!=` `>` `>=` `<` `<=` | `:` and `=` equal the value, and accept a list and an inclusive `a..b` range. `>`, `>=`, `<` and `<=` compare. `!=` also matches rows with no value. |
| `date` | `:` `=` `!=` `>` `>=` `<` `<=` | A calendar date or a relative age. See [Dates](#dates). |
| `ip` | `:` `=` `!=` | A CIDR range matches the addresses inside it. A full IPv4 address, or any value after `=`, matches exactly. Any other value matches as a substring. `!=` matches the rows that the value does not match. |
| `text` | `:` `=` `!=` | Depends on the field. See the field reference of its dimension. |
| `flag` | `:` | One or more flag names. A list matches any of them. An unknown name is an error. |

Some fields hold a list of values. On such a field, `:` finds the value inside any item of the list, in any case, and `=` equals one item, with the same case. Some fields read related rows. For example, `vuln` reads the findings of a web asset, and `port` reads the ports of its addresses. The HTTP response fields of a web asset, such as `path`, `header` and `tls.version`, read every response stored for the host. On a field that reads related rows, `!=` returns the rows that `=` does not match, and `!~` returns the rows that `~` does not match. When the field also holds a list, as `cve` does, `!=` returns the rows that `:` does not match. A row with no related row matches. `vuln!=critical` finds the web assets with no critical finding, including the web assets with no finding. The rule is the same in every dimension. The field reference of each dimension page gives the matching rules of each field.

## Connectors

Connectors combine terms. They require both terms, accept either term, exclude rows, or group parts of a query.

| Syntax | Meaning |
|---|---|
| `and` | Both sides must match. Two terms side by side mean and. |
| `or` | Either side may match. |
| `not` | Excludes what follows. A leading `-` or `!` does the same. |
| `( )` | Groups part of a query, as in `is:live and (status:403 or status:401)`{ .rn-q }. |
| `" "` | Treats the value as one literal phrase. |
| `[a,b]` | Any of the listed values, as in `tech:[nginx,apache]`{ .rn-q }. |
| `a..b` | Inclusive range, as in `status:200..399`{ .rn-q }. |

These words and symbols mean the same thing.

| Word | Same as |
|---|---|
| `and` | `AND` |
| `&&` | `AND` |
| `or` | `OR` |
| <code>&#124;&#124;</code> | `OR` |
| `not` | `NOT` |

When a query mixes connectors, reNgine applies them in this order: `not` or `-` or `!`, then `and` (explicit, or two terms side by side), then `or`. Parentheses group terms another way.

To exclude rows, write `not <term>`, `-<term>` or `!<term>`. `!=` and `!~` are operators. reNgine does not read the `!` in them as `not`.

## Values

This table has the rules for the value in a term.

| Topic | Rule |
|---|---|
| Quoting | A value in double quotes is one literal. Inside quotes, backslash escapes the next character (\" for a quote). Whitespace, ( and ) end an unquoted token. |
| Lists | field:[a,b,c] matches any listed value. Items may be quoted. An empty list is an error. |
| Ranges | a..b inclusive, on number, bytes and duration fields with ':' '=' or '!='. |
| Wildcards | None. *, % and _ are literal characters. |
| Status classes | Status fields also accept `2xx`, `3xx`, `4xx`, `5xx`, `none`. |
| Presence words | True: `1`, `any`, `present`, `true`, `yes`. False: `0`, `absent`, `false`, `no`, `none`. |
| Case | Field names, connectors and flags ignore upper and lower case. Values do too, with two exceptions. `=` on a field that holds a list matches one item of the list exactly, with the same case. To find an item in any case, use `:`, for example `tech:nginx`. The `dir` field of endpoints keeps the case of the path. |

### Units

Size and time fields accept a unit after the number, for example `size:>1mb`{ .rn-q } or `time:>500ms`{ .rn-q } on web assets.

| Kind | Units |
|---|---|
| Bytes | `b` = 1, `kb` = 1,024, `k` = 1,024, `mb` = 1,048,576, `m` = 1,048,576, `gb` = 1,073,741,824 |
| Duration | `ms` = 0.001 s, `s` = 1 s, `m` = 60 s, `h` = 3600 s |

### Dates

A date field accepts a relative age, an absolute date or a word. For example, `discovered:<7d`{ .rn-q } finds web assets recorded in the last 7 days.

| Form | Meaning |
|---|---|
| Relative age | A number and a unit: `m`, `h`, `d`, `w`, `mo`, `y`. Relative age counts back from now: field:<7d and field:7d are within the last 7 days, field:>30d is older than 30 days. |
| Future dates | cert.expires counts forward from now: cert.expires:<30d is before now + 30 days. |
| Absolute | `%Y-%m-%d`, `%Y/%m/%d`, `%d-%m-%Y` and ISO 8601. field:2026-01-15 is that day (24 hours from the given instant); > >= < <= compare with the instant. |
| Words | `now`, `today`. Both mean the current moment. |
| Time zone | UTC when the value carries none. |

### Regular expressions

`~` and `!~` match a field against a PostgreSQL regular expression and ignore upper and lower case. They work on string fields only. A pattern can be up to 200 characters. reNgine checks that the pattern is valid before it runs the query. Put quotes around a pattern that contains whitespace, `(` or `)`.

## Free text

Free text is a search without a field name. reNgine looks for the bare word or the quoted phrase in every free-text field of the dimension, the same way `:` does. A row matches when any of those fields matches. Each dimension page lists its free-text fields. A query can hold up to 8 free-text words. When `name` in `name:value` is not a field, reNgine reads the term as one free-text word. The query bar then shows **"name" is not a field, searched as text**.

## Limits

Every query must stay within these limits.

| Limit | Value |
|---|---|
| Query length | 2,000 characters |
| Terms and connectors | 40 parts |
| Free-text words | 8 |
| Regular expression length | 200 characters |
| Largest number | 2,147,483,647 |
| Count cap | 10,000 rows. When a count reaches the cap, reNgine reports `total_capped: true`. |
| Groups returned | 50 |
| Statement timeout | 20s |
| Queries in one count request | 32 |

## Errors

When reNgine cannot read a query, it reports what is wrong and where. The HTTP API returns HTTP 200 with an `error` object and no rows. The object has `message`, `hint`, `start` and `end`. `start` and `end` are the positions of the problem in the query. `end` is exclusive, so it points to the first character after the problem. In the interface, the query bar underlines that part of the query. This table lists each message and its hint.

| Message | Hint |
|---|---|
| The query is too long. |  |
| The query has too many parts. |  |
| Too many free-text words. | Use at most 8, or narrow with a field. |
| Unknown field '<name>'. | Press ? for the full field list. |
| <field> does not support <op>. | Accepts: <ops> |
| This filter needs a value. | Quote the value if it contains a space or a bracket. |
| This list is empty. | Name at least one value. |
| Unclosed quote. | Close it with a quote. |
| Unclosed list. | Close it with ]. |
| Unclosed group. | Close it with ). |
| Unexpected '<token>'. |  |
| The query ends early. |  |
| '<token>' has no operand. |  |
| The regular expression is too long. |  |
| '<value>' is not a valid regular expression. | <re.error text> |
| Unknown flag '<name>'. | Try one of: <flags> |
| Unknown hygiene check '<name>'. | Try one of: <values> |
| Unknown posture check '<name>'. | Try one of: <values> |
| '<value>' is not a valid number. |  |
| '<value>' is not a number. |  |
| '<value>' is not a valid date. |  |
| '<value>' is not a valid AS number. |  |
| '<value>' is not a valid rendered page hash. |  |
| '<value>' is out of range. |  |
| Field '<name>' cannot be searched. |  |

### Database errors

A query can be valid and still fail in the database, for example when the search times out. reNgine then returns one of these messages.

| SQLSTATE | Message | Hint |
|---|---|---|
| `2201B` | Invalid regular expression. | PostgreSQL regular expression syntax applies. |
| `2201G` | Invalid regular expression. |  |
| `57014` | The search timed out. | Add a field filter. |
| `22003` | A number is out of range. |  |
| `22P02` | A value has the wrong type. |  |
| `54000` | A search term is too long to index. |  |

