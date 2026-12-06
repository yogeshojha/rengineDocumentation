"""Write reference/http-api.md and developers/api/search-*.md from data/openapi.json, data/route-access.json and data/query-schema.json."""

from __future__ import annotations

import json
import sys

from gen_common import DOCS, code, front_matter, gen_line, load, sentence, table, write

SCRIPT = "scripts/gen_api.py"
METHODS = ("get", "post", "put", "patch", "delete")

SEARCH = {
    "web_assets": ("search-web-assets", "Search web assets", "/api/v1/subdomains/search", "api/app/api/v1/subdomains.py"),
    "endpoints": ("search-endpoints", "Search endpoints", "/api/v1/endpoints/search", "api/app/api/v1/endpoints.py"),
    "services": ("search-services", "Search services", "/api/v1/ports/search", "api/app/api/v1/ports.py"),
    "ips": ("search-ips", "Search IP addresses", "/api/v1/ips/search", "api/app/api/v1/ip_addresses.py"),
    "vulnerabilities": ("search-vulnerabilities", "Search vulnerabilities", "/api/v1/vulnerabilities/search", "api/app/api/v1/vulnerabilities.py"),
    "software": ("search-software", "Search software", "/api/v1/software/search", "api/app/api/v1/software.py"),
    "secrets": ("search-secrets", "Search secrets", "/api/v1/secrets/search", "api/app/api/v1/secrets.py"),
}
QUERY_PAGES = {
    "web_assets": "web-assets", "endpoints": "endpoints", "services": "services", "ips": "ips",
    "vulnerabilities": "vulnerabilities", "software": "software", "secrets": "secrets",
}
HAND_PAGES = {
    ("post", "/api/v1/scans/batch"): "../developers/api/start-scan.md",
    ("get", "/api/v1/scans/{id}"): "../developers/api/get-scan.md",
    ("get", "/api/v1/scans/compare"): "../developers/api/compare-runs.md",
    ("post", "/api/v1/targets"): "../developers/api/create-target.md",
    ("post", "/api/v1/exports"): "../developers/api/export.md",
}
EXAMPLES = {
    "web_assets": ("tech:jenkins is:live", {"name": "ci.example.com", "http_status": 200, "page_title": "Dashboard [Jenkins]",
                                            "tech": ["Jenkins", "Jetty"], "resolved_ips": ["203.0.113.10"]}),
    "endpoints": ("is:param and is:live", {"url": "https://shop.example.com/api/cart?id=", "status_code": 200,
                                           "param_count": 1, "endpoint_class": "api", "sources": ["crawl"]}),
    "services": ("port:22 and is:sensitive", {"ip": "203.0.113.10", "port": 22, "service_name": "ssh",
                                              "product": "OpenSSH", "version": "9.6", "is_sensitive": True}),
    "ips": ("is:open not is:cdn", {"ip": "203.0.113.10", "version": 4, "asn_org": "Example Hosting",
                                  "port_count": 3, "host_count": 2, "is_cdn": False}),
    "vulnerabilities": ("severity:critical or is:kev", {"template_id": "CVE-2024-23897", "severity": "critical",
                                                        "host": "ci.example.com", "is_kev": True, "cve_ids": ["CVE-2024-23897"]}),
    "software": ("severity:critical and is:stated", {"cve": "CVE-2023-25690", "name": "Apache HTTP Server", "version": "2.4.54",
                                                     "severity": "critical", "version_source": "banner", "host": "www.example.com"}),
    "secrets": ("group:cloud and is:exposed", {"kind": "aws_access_key", "group": "cloud", "state": "exposed",
                               "host": "app.example.com", "url": "https://app.example.com/static/app.js"}),
}
COMMON_BODY = {
    "q": "The query, in the query language of the dimension. An empty or null value returns every row in scope.",
    "ids": "Only these row ids.",
    "sort": "Sort key.",
    "order": "`asc` or `desc`.",
    "direction": "`asc` or `desc`.",
    "limit": "Rows per page.",
    "offset": "Rows to skip.",
    "page": "Page number.",
    "size": "Rows per page.",
}
ROUTES = load("route-access.json")
# FEATURES[(method, path)] = (features always needed, features needed for a live lookup only).
# Empty until data/scripts/dump_route_access.py records the feature gates.
FEATURES = {(r["method"].lower(), r["path"]): (r.get("feature_labels") or [], r.get("live_lookup_feature_labels") or [])
            for r in ROUTES}
HAS_FEATURES = any("feature_labels" in r for r in ROUTES)
ACCESS = {
    "user": "Signed-in user",
    "administrator": "Administrator",
    "connector": "Connector token",
    "mcp": "MCP token",
    "none": "None",
}


def resolve(schema: dict, S: dict) -> dict:
    while "$ref" in schema:
        schema = S[schema["$ref"].split("/")[-1]]
    return schema


def type_of(schema: dict, S: dict) -> str:
    if "$ref" in schema:
        return schema["$ref"].split("/")[-1]
    if "anyOf" in schema:
        parts = [type_of(s, S) for s in schema["anyOf"]]
        return " or ".join(dict.fromkeys(p for p in parts))
    t = schema.get("type")
    if t == "array":
        return f"array of {type_of(schema.get('items', {}), S)}"
    if t == "string" and schema.get("format"):
        return f"string ({schema['format']})"
    if "enum" in schema:
        return " or ".join(code(v) for v in schema["enum"])
    return t or "object"


def limits_of(schema: dict) -> str:
    parts = []
    for s in [schema] + schema.get("anyOf", []):
        if "maxLength" in s:
            parts.append(f"at most {s['maxLength']:,} characters")
        if "maxItems" in s:
            parts.append(f"at most {s['maxItems']:,} items")
        if "minimum" in s or "maximum" in s:
            lo, hi = s.get("minimum"), s.get("maximum")
            fmt = lambda v: f"{int(v):,}" if isinstance(v, float) and v.is_integer() else str(v)
            parts.append(f"{fmt(lo) if lo is not None else ''} to {fmt(hi) if hi is not None else ''}".strip())
    return ", ".join(dict.fromkeys(parts)).capitalize()


def default_of(schema: dict) -> str:
    if "default" not in schema:
        return ""
    d = schema["default"]
    if isinstance(d, bool):
        return code("true" if d else "false")
    if d is None:
        return code("null")
    if isinstance(d, (list, dict)):
        return code(json.dumps(d))
    return code(d)


def access_map() -> dict:
    out = {}
    for r in ROUTES:
        level = r["access"]
        if level == "none" and r["path"].startswith("/api/v1/connectors"):
            level = "connector"
        if level == "none" and r["path"].startswith("/api/v1/mcp"):
            level = "mcp"
        out[(r["method"].lower(), r["path"])] = level
    return out


def index_page(o: dict, access: dict) -> str:
    paths = o["paths"]
    ops = [(m, p, op) for p, v in paths.items() for m, op in v.items() if m in METHODS]
    tags: dict[str, list] = {}
    for m, p, op in ops:
        for t in op.get("tags", ["untagged"]):
            tags.setdefault(t, []).append((m, p, op))
    out = front_matter(
        "HTTP API paths",
        f"The reNgine HTTP API has {len(ops)} operations on {len(paths)} paths in {len(tags)} tags. "
        "This page lists each operation and the access it needs.",
        ["api/app/main.py", "api/app/api/v1/", "api/app/api/deps.py"], SCRIPT, layout="reference")
    out += gen_line(["openapi.json", "route-access.json"], SCRIPT)
    out += ("Scripts and other programs call reNgine over the HTTP API. "
            "An operation is one method on one path, such as `GET /api/v1/scans/{id}`. "
            "Every path is relative to the address of the reNgine interface.\n\n")
    out += ("The **Access** column shows what reNgine checks before it runs an operation. "
            "It can be a signed-in user, an administrator, a connector token, or nothing. "
            "[Authentication](../developers/api/authentication.md) describes how a script signs in. "
            "[Errors, limits and counts](../developers/api/errors.md) describes error responses and limits.\n\n")
    out += ("The MCP endpoint `POST /api/v1/mcp` is not in the OpenAPI document, so this page does not list it. "
            "A request to it carries an MCP key in the `Authorization` header. "
            "See [Connect your agent](../agents/mcp/connect.md).\n\n")
    if HAS_FEATURES:
        out += ("The **Feature** column names the [feature](../pentesters/users.md#features) a standard user needs. "
                "Without it, the operation answers 403 with `{Feature} is not granted to this account.` "
                "An administrator holds every feature the instance mode offers. "
                "Some checks run inside the operation and are not in the column:\n\n"
                "- `POST /api/v1/toolbox/run` also needs the features of the chosen tool.\n"
                "- `POST /api/v1/scans/batch` needs **Target editing** when `target_values` names a target that does not exist yet.\n"
                "- `PATCH /api/v1/targets/{target_id}` needs **Scanning** when it sets `new_checks`.\n"
                "- `PUT /api/v1/targets/{target_id}/seeds` needs **Deletion** when `replace` is `true`.\n"
                "- `POST /api/v1/tripwires` and `PATCH /api/v1/tripwires/{tripwire_id}` need **Scanning** "
                "when the tripwire has a **Focused scan** action and the save adds or changes one, "
                "changes the condition or the scope, or turns the tripwire on.\n\n")
    out += "This table counts the operations for each kind of access.\n\n"
    counts = {}
    for m, p, _ in ops:
        counts[access.get((m, p), "none")] = counts.get(access.get((m, p), "none"), 0) + 1
    out += table(["Access", "Operations"], [[ACCESS[k], str(v)] for k, v in sorted(counts.items(), key=lambda kv: -kv[1])])
    out += "## Tags\n\n"
    out += ("A tag is a group of operations for the same part of reNgine. "
            "Each tag section lists its operations with a summary and the access each one needs. "
            "A path that has its own page links to that page. The API has these tags.\n\n")
    out += ", ".join(f"[{t}](#{tag_id(t)})" for t in sorted(tags, key=str.lower)) + "\n\n"
    dim_pages = {v[2]: v[0] for v in SEARCH.values()}
    for t in sorted(tags, key=str.lower):
        out += f"## {t} {{ #{tag_id(t)} }}\n\n"
        rows = []
        for m, p, op in sorted(tags[t], key=lambda x: (x[1], METHODS.index(x[0]))):
            path = code(p)
            if m == "post" and p in dim_pages:
                path = f"[{path}](../developers/api/{dim_pages[p]}.md)"
            elif (m, p) in HAND_PAGES:
                path = f"[{path}]({HAND_PAGES[(m, p)]})"
            row = [f"`{m.upper()}`", path, op.get("summary", ""), ACCESS[access.get((m, p), "none")]]
            if HAS_FEATURES:
                row.append(feature_cell(m, p))
            rows.append(row)
        out += table(["Method", "Path", "Summary", "Access"] + (["Feature"] if HAS_FEATURES else []), rows)
    return out


def feature_cell(m: str, p: str) -> str:
    always, live = FEATURES.get((m, p), ([], []))
    parts = [", ".join(always)] if always else []
    if live:
        parts.append(", ".join(live) + " for a live lookup (`cached_only` false)")
    return ". ".join(parts) or "None"


def tag_id(t: str) -> str:
    return "tag-" + "".join(c if c.isalnum() else "-" for c in t.lower()).strip("-")


def search_page(dim_id: str, dim: dict, o: dict, access: dict) -> str:
    slug, title, path, src = SEARCH[dim_id]
    S = o["components"]["schemas"]
    op = o["paths"][path]["post"]
    body_name = op["requestBody"]["content"]["application/json"]["schema"]["$ref"].split("/")[-1]
    body = S[body_name]
    result_ref = op["responses"]["200"]["content"]["application/json"]["schema"]
    result_name = result_ref["$ref"].split("/")[-1]
    result = S[result_name]
    row_name = result["properties"]["items"]["items"]["$ref"].split("/")[-1]
    row = S[row_name]
    query, example_row = EXAMPLES[dim_id]
    missing = [k for k in example_row if k not in row["properties"]]
    if missing:
        sys.exit(f"gen_api: example fields {missing} are not in {row_name}")

    desc = (f"`POST {path}` searches {dim['noun_plural']} with a query. It returns the matching rows and their count. "
            f"The {dim['label']} table of the reNgine interface uses the same operation.")
    out = front_matter(title, desc, [src, "shared/definitions/asset_query.py", f"shared/services/surface_query/"],
                       SCRIPT, layout="pane", endpoint=f"POST {path}")
    out += gen_line(["openapi.json", "query-schema.json"], SCRIPT)
    out += '<div class="rn-split" markdown>\n<div class="rn-prose" markdown>\n\n'

    out += "## Query parameters\n\n"
    out += "These parameters go in the URL. They set the project, runs and targets that reNgine searches.\n\n"
    rows = []
    for p in op.get("parameters", []):
        sch = p.get("schema", {})
        rows.append([code(p["name"]), type_of(sch, S), "Yes" if p.get("required") else "No", sentence(p.get("description") or sch.get("description") or "")])
    out += table(["Name", "Type", "Required", "Description"], rows)
    who = {"user": "Any signed-in user can call this operation. A standard user searches only the projects it is a member of. "
                   "A `project_id` or `scan_id` of another project answers 404.",
           "administrator": "Only an administrator can call this operation."}.get(
        access.get(("post", path), "user"), "Access: " + ACCESS[access.get(("post", path), "user")].lower() + ".")
    if dim_id == "secrets":
        who += " Without the **Secret values** feature, the values in the rows are masked."
    out += ("`project_id` limits the search to one project. `scan_id` limits it to one run. "
            "`target_id` limits it to one target and can be repeated for several targets. " + who + "\n\n")

    out += (f"## Request body\n\nThe body is JSON of type `{body_name}`. `q` holds the query. "
            "Most of the other fields are filters that the interface sets from its controls. reNgine applies them together with `q`.")
    out += " reNgine refuses a body that has a field not listed here, with HTTP 422.\n\n" if body.get("additionalProperties") is False else "\n\n"
    rows = []
    for name, sch in body["properties"].items():
        d = COMMON_BODY.get(name, "A filter that the interface sets from its controls. reNgine applies it together with `q`." if name not in ("new",) else "Only rows that are new in the run.")
        if name == "q":
            d = f"The query, in the [{dim['label'].lower()} query language](../../reference/query/{QUERY_PAGES[dim_id]}.md). An empty or null value returns every row in scope."
        if name == "sort" and dim.get("sort", {}).get("keys"):
            d = "Sort key: " + ", ".join(code(k) for k in dim["sort"]["keys"]) + "."
        rows.append([code(name), type_of(sch, S), default_of(sch), limits_of(sch), d])
    out += table(["Field", "Type", "Default", "Limits", "Description"], rows)

    out += "## Response\n\n"
    out += f"The response is a `{result_name}`.\n\n"
    rrows = []
    for name, sch in result["properties"].items():
        d = {
            "items": f"The rows. Each one is a `{row_name}`.",
            "total": "How many rows match, up to the count cap.",
            "total_capped": "`true` when the count stopped at the cap. The real total is then this number or more.",
            "error": "Set when reNgine cannot read the query. `items` is then empty.",
            "page": "The page returned.",
            "size": "Rows per page.",
        }.get(name, "")
        rrows.append([code(name), type_of(sch, S), d])
    out += table(["Field", "Type", "Description"], rrows)
    out += ("When reNgine cannot read the query, the response is still HTTP 200. The `error` field is then set to `{message, hint, start, end}`. "
            "`start` and `end` are the positions of the problem in the query. "
            "A body that is not valid returns HTTP 422.\n\n")

    out += f"### Row fields\n\nEach row in `items` is a `{row_name}` with {len(row['properties'])} fields.\n\n"
    out += table(["Field", "Type"], [[code(n), type_of(s, S)] for n, s in row["properties"].items()])

    related = sorted(p for p in o["paths"] if p.startswith(path + "/"))
    if related:
        out += "## Related operations\n\n"
        out += "These operations start with the same path.\n\n"
        out += table(["Operation", "Summary"], [[code("POST " + p), o["paths"][p]["post"]["summary"]] for p in related if "post" in o["paths"][p]])

    out += "</div>\n<div class=\"rn-pane\" markdown>\n"
    out += f'<div class="rn-pane-head"><b>Request</b><span>POST</span></div>\n\n'
    body_example = {"q": query}
    page_keys = ("limit", "size")
    for k in page_keys:
        if k in body["properties"]:
            body_example[k] = 50
            break
    out += "/// tab | curl\n"
    out += "```bash\n"
    out += "# RENGINE=https://asm.example.com; jar holds the session\n"
    out += "curl -b jar -X POST \\\n"
    out += f"  \"$RENGINE{path}?project_id=$PROJECT\" \\\n"
    out += "  -H \"Content-Type: application/json\" \\\n"
    out += f"  -d '{json.dumps(body_example)}'\n"
    out += "```\n///\n\n"
    out += "/// tab | Python\n"
    out += "```python\nimport httpx\n\n"
    out += "with httpx.Client(base_url=\"https://asm.example.com\") as client:\n"
    out += "    client.post(\"/api/v1/auth/login\",\n                json={\"username\": user, \"password\": password})\n"
    out += f"    r = client.post(\"{path}\",\n"
    out += "                    params={\"project_id\": project},\n"
    out += f"                    json={json.dumps(body_example)})\n"
    out += "    page = r.json()\n```\n///\n\n"
    out += "/// tab | MCP\n" if dim_id != "software" else ""
    if dim_id != "software":
        args = {"target": "example.com", "dimension": dim_id, "query": query}
        out += "```json\n" + json.dumps({"name": "query_assets", "arguments": args}, indent=2) + "\n```\n///\n\n"
    resp = {"items": [example_row], "total": 3, "total_capped": False, "error": None}
    if "page" in result["properties"]:
        resp = {"items": [example_row], "total": 3, "total_capped": False, "page": 1, "size": 50, "error": None}
    out += '<div class="rn-pane-label">response · 200, one row shown, fields abridged</div>\n\n'
    out += "```json\n" + json.dumps(resp, indent=2) + "\n```\n\n"
    out += "</div>\n</div>\n"
    return out


def main() -> None:
    o = load("openapi.json")
    schema = load("query-schema.json")
    access = access_map()
    dims = {d["id"]: d for d in schema["dimensions"]}
    changed = write(DOCS / "reference" / "http-api.md", index_page(o, access))
    for dim_id, (slug, *_rest) in SEARCH.items():
        changed += write(DOCS / "developers" / "api" / f"{slug}.md", search_page(dim_id, dims[dim_id], o, access))
    print(f"gen_api: {1 + len(SEARCH)} pages, {changed} changed")


if __name__ == "__main__":
    main()
