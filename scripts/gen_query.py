"""Write docs/reference/query/*.md from data/query-schema.json, with data/openapi.json and data/mcp-dimensions.json."""

from __future__ import annotations

import re

from gen_common import (DOCS, code, front_matter, gen_line, join_words, load, no_semicolons, sentence,
                        source_files, strip_source, table, write)

SCRIPT = "scripts/gen_query.py"
DATA = "query-schema.json"
OUT = DOCS / "reference" / "query"
PAGES = {
    "web_assets": "web-assets",
    "endpoints": "endpoints",
    "services": "services",
    "ips": "ips",
    "vulnerabilities": "vulnerabilities",
    "software": "software",
    "secrets": "secrets",
}
API = {
    "web_assets": "/api/v1/subdomains/search",
    "endpoints": "/api/v1/endpoints/search",
    "services": "/api/v1/ports/search",
    "ips": "/api/v1/ips/search",
    "vulnerabilities": "/api/v1/vulnerabilities/search",
    "software": "/api/v1/software/search",
    "secrets": "/api/v1/secrets/search",
}

# "compiled as a substring match" in the data means string_match, which MATCH_TEXT already describes.
NOTE_REWRITES = [
    (r"Declared enum; compiled as a substring match on a port's (.+?)\.", r"It is compared with the \1 of each port."),
    (r"Declared enum; compiled as a substring match on the (.+?)\.", r"It is compared with the \1."),
    (r"Declared enum; compiled as a substring match\.", ""),
    (r"Declared enum \(':' '=' '!=' only\) and compiled as a string match on the port's service name\.", "It is compared with the service name of the port."),
    (r"Declared text \(':' '=' '!=' only\); compiled as a substring match\.", ""),
    (r"^Past-facing\.$", "A relative age counts back from now."),
    (r"^Decimal\.$", "Decimal value."),
    (r"; compiled as a substring match\.", "."),
]


# Plain sentences for the match kinds of build_query_schema.py MATCH, checked against
# shared/services/asset_query/terms.py: (`:` and `=`, `!=`, `~` and `!~`). The regex part is added only
# when the field accepts `~`. The `!=` part goes in the type table only: on a field that reads related
# rows (vuln, cve, port, service, host, ...) `!=` and `!~` return the rows that the positive term does not
# match, in every dimension (walk.py related, compiler.py _no_asset). grammar_page states the rule.
MATCH_TEXT = {
    "string": ("`:` contains the value and `=` equals it, both in any case.",
               "`!=` does not equal it, and also matches rows with no value.",
               "`~` and `!~` take a regular expression, in any case."),
    "folded": ("`:` contains the value and `=` equals it, both in any case.",
               "`!=` does not equal it, and also matches rows with no value.",
               "`~` and `!~` take a regular expression, in any case."),
    "list": ("The field holds a list. `:` finds the value inside any item of the list, in any case. "
             "`=` equals one item, with the same case.",
             "`!=` matches when no item contains the value.",
             "`~` and `!~` take a regular expression, matched against each item, in any case."),
    "number": ("`:` and `=` equal the value, and accept a list and an inclusive `a..b` range. "
               "`>`, `>=`, `<` and `<=` compare.",
               "`!=` also matches rows with no value.", ""),
    "date": ("A calendar date or a relative age. See [Dates]({dates}).", "", ""),
    "ip": ("A CIDR range matches the addresses inside it. A full IPv4 address, or any value after `=`, matches exactly. "
           "Any other value matches as a substring.",
           "`!=` matches the rows that the value does not match.", ""),
    "exact": ("`:` and `=` behave the same and match the whole value, in any case.",
              "`!=` matches the rows that the value does not match.", ""),
    "flag": ("One or more flag names. A list matches any of them. An unknown name is an error.", "", ""),
}
# operators_by_type keys that have no match kind of their own
TYPE_MATCH = {"bytes": "number", "duration": "number"}


def match_text(kind: str, operators: list[str], dates: str, with_ne: bool = False) -> str:
    """The matching sentence of a kind. `with_ne` adds the `!=` rule, which holds for the type table only."""
    base, ne, regex = MATCH_TEXT.get(kind, ("", "", ""))
    parts = [base, ne if with_ne and "!=" in operators else "", regex if "~" in operators else ""]
    return " ".join(p for p in parts if p).replace("{dates}", dates)


def note_text(raw: str | None) -> str:
    text = strip_source(raw)
    for pattern, repl in NOTE_REWRITES:
        text = re.sub(pattern, repl, text)
    return no_semicolons(text) if text else ""


def field_id(name: str) -> str:
    return "f-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def flag_id(name: str) -> str:
    return "is-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def chip(q: str) -> str:
    return code(q) + "{ .rn-q }"


def stage_link(stage: str, prefix: str = "../stages/") -> str:
    return f"[`{stage}`]({prefix}{stage}.md)"


def dimension_page(dim: dict, schema: dict, api_paths: set, mcp_dims: set) -> str:
    page = PAGES[dim["id"]]
    srcs = source_files(dim.get("registry_source", ""), dim.get("flags_source", ""), dim.get("row_source", ""),
                        dim.get("sort", {}).get("source", ""))
    label = dim["label"]
    has_groups = API[dim["id"]] + "/groups" in api_paths
    verbs = "search, group and sort" if has_groups else "search and sort"
    desc = (f"The {label} dimension holds {dim['noun_plural']}. "
            f"This page lists every field and flag used to {verbs} them, with example queries.")
    out = front_matter(f"{label}", desc, srcs or ["shared/definitions/asset_query.py"], SCRIPT,
                       layout="reference", nav_order=list(PAGES).index(dim["id"]))
    out += gen_line([DATA, "openapi.json", "mcp-dimensions.json"], SCRIPT)

    flag_field = next((f for f in dim["fields"] if f["type"] == "flag"), None)
    prefixes = ["is:"] + ([a + ":" for a in flag_field["aliases"]] if flag_field else [])

    where = ["in the query bar of the table", f"in the HTTP API with `POST {API[dim['id']]}`"]
    if dim["id"] in mcp_dims:
        where.append("from an MCP client with the `query_assets` tool")
    out += (f"A dimension is one type of result in reNgine. "
            f"Each row in the {label} dimension is {dim['row'][0].lower() + dim['row'][1:]} "
            f"The rows can be searched {join_words(where)}. "
            "[Query language](index.md) has the query rules that apply to every dimension.\n\n")

    out += "## About this dimension\n\n"
    out += "This table shows what a row is, which stages add rows, and where the dimension is searched.\n\n"
    rows = [
        ["One row is", sentence(dim["row"])],
        ["Singular and plural", f"{dim['noun']}, {dim['noun_plural']}"],
        ["Identified by", code(dim["identity"])],
        ["Stages that add rows", ", ".join(stage_link(s) for s in dim["producing_stages"]) or "None"],
        ["Stages that cover it", ", ".join(stage_link(s) for s in dim["covering_stages"]) or "None"],
        ["Free-text fields", ", ".join(code(f) for f in dim["free_text_fields"]) or "None"],
        ["Flag prefixes", ", ".join(code(p) for p in prefixes)],
        ["Search API", code("POST " + API[dim["id"]])],
        ["Query bar placeholder", chip(dim["ui_placeholder_hint"])],
    ]
    out += table(["Property", "Value"], rows)
    out += ("Coverage records whether reNgine looked for this type of result on a target. "
            "A dimension is covered for a target when a covering stage succeeded in a run, or when a run added rows to it. "
            "When a dimension is not covered, reNgine shows **Not scanned**, which is different from zero rows.\n\n")

    out += "## Fields\n\n"
    out += ("A field is a searchable property of a row, written as `field:value`. "
            "An alias is another name for a field and works the same way. "
            "Each field links to its operators, its values and an example.\n\n")
    rows = []
    for f in dim["fields"]:
        name = f"[{code(f['name'])}](#{field_id(f['name'])})"
        rows.append([name, ", ".join(code(a) for a in f["aliases"]), f["type"], f["group"], f["description"]])
    out += table(["Field", "Aliases", "Type", "Group", "Description"], rows)

    out += "## Flags\n\n"
    first = dim["flags"][0]["name"] if dim["flags"] else ""
    out += (f"A flag is a yes-or-no property of a row. It is written with {join_words([code(p) for p in prefixes], 'or')}"
            + (f", for example {chip('is:' + first)}" if first else "") + ".\n\n")
    rows = [[f"[{code('is:' + fl['name'])}](#{flag_id(fl['name'])})", fl["description"]] for fl in dim["flags"]]
    out += table(["Flag", "Description"], rows)

    if dim.get("group_by"):
        out += "## Group keys\n\n"
        if has_groups:
            out += ("Rows can be grouped by one of these keys. reNgine then counts the rows that have each value. "
                    "Grouping is in the **Group by** menu of the table and in the `groups` search operation of the HTTP API.\n\n")
        else:
            out += (f"reNgine defines these group keys for {dim['noun_plural']}. "
                    "The table for this dimension has no group menu, and the HTTP API has no `groups` operation for it.\n\n")
        out += table(["Key", "Label", "Groups"], [[code(g["key"]), g["label"], g["description"]] for g in dim["group_by"]])

    sort = dim.get("sort") or {}
    if sort:
        out += "## Sort\n\n"
        out += "This table lists the sort keys and the default order.\n\n"
        api, ui = sort.get("api_default", {}), sort.get("ui_default", {})
        out += table(["Property", "Value"], [
            ["Sort keys", ", ".join(code(k) for k in sort.get("keys", []))],
            ["API default", f"{code(api.get('sort'))} {api.get('order', '')}" if api else ""],
            ["Interface default", f"{code(ui.get('sort'))} {ui.get('order', '')}" if ui else ""],
            ["Tie-break", no_semicolons(sort.get("tiebreak", ""))],
        ])

    out += "## Columns\n\n"
    ui = dim.get("ui_columns") or {}
    views = ui.get("views") or []

    def bold(cols: list[str]) -> str:
        return ", ".join(f"**{c}**" for c in cols)

    def column_rows(v: dict) -> list[list[str]]:
        rows = [["Leading columns", bold(v.get("lead", []))], ["Other columns", bold(v.get("columns", []))],
                ["Optional columns", bold(v.get("optional", []))], ["Shown by default", bold(v.get("default_visible", []))]]
        return [r for r in rows if r[1]]

    out += ("The table always starts with its leading columns. "
            + ("The optional columns can be shown or hidden. " if any(v.get("optional") for v in views + [ui]) else "")
            + "An export of this dimension has the export columns.\n\n")
    export = ["Export columns", ", ".join(code(c) for c in dim.get("export_columns", []))]
    if not views:
        out += table(["Set", "Columns"], column_rows(ui) + [export])
    else:
        first = next((v for v in views if v.get("opens_first")), views[0])
        names = join_words(["**" + v["label"] + "**" for v in views])
        out += f"The table has the views {names}. It opens in **{first['label']}**.\n\n"
        for v in views:
            rows = column_rows(v)
            if not rows:
                if v.get("note"):
                    out += sentence(v["note"]) + "\n\n"
                continue
            out += f"### {v['label']} view\n\n"
            out += table(["Set", "Columns"], rows)
            if v.get("note"):
                out += sentence(v["note"]) + "\n\n"
        out += "### Export\n\n"
        out += table(["Set", "Columns"], [export])

    if dim.get("examples"):
        out += "## Examples\n\n"
        out += "These queries are examples for this dimension.\n\n"
        groups: dict[str, list] = {}
        for ex in dim["examples"]:
            groups.setdefault(ex.get("group") or "Other", []).append(ex)
        for group in dim.get("example_groups") or list(groups):
            if group not in groups:
                continue
            out += f"### {group}\n\n"
            out += table(["Query", "Finds"], [[chip(ex["query"]), ex["description"]] for ex in groups[group]])

    out += "## Field reference\n\n"
    out += "This section lists the type, the operators, the values, an example and the matching rules of each field.\n\n"
    match_kinds = {raw: kind for kind, raw in schema["grammar"]["match_semantics"].items()}
    for f in dim["fields"]:
        out += f"### {f['name']} {{ #{field_id(f['name'])} }}\n\n"
        out += sentence(f["description"]) + "\n\n"
        facts = [("Type", f"`{f['type']}`" + (f", unit `{f['unit']}`" if f.get("unit") else "")), ("Group", f["group"])]
        if f["aliases"]:
            facts.append(("Aliases", ", ".join(code(a) for a in f["aliases"])))
        facts.append(("Operators", " ".join(code(o) for o in f["operators"])))
        if f["values"]:
            if f["type"] == "flag":
                facts.append(("Values", ", ".join(f"[{code(v)}](#{flag_id(v)})" for v in f["values"])))
            else:
                facts.append(("Values", ", ".join(code(v) for v in f["values"])))
        if f.get("example"):
            facts.append(("Example", chip(f["example"])))
        if f.get("free_text"):
            facts.append(("Free text", "Yes. A bare word searches this field"))
        if f.get("sub_field"):
            facts.append(("Sub-fields", code(f["sub_field"])))
        kind = match_kinds.get(f.get("match") or "", "")
        note = " ".join(t for t in (match_text(kind, f["operators"], "index.md#dates"), note_text(f.get("note"))) if t)
        if note:
            facts.append(("Matching", note))
        for k, v in facts:
            out += f"{k}\n:   {v}\n\n"

    out += "## Flag reference\n\n"
    out += "This section describes each flag and the rule a row must meet to match it.\n\n"
    for fl in dim["flags"]:
        out += f"### is:{fl['name']} {{ #{flag_id(fl['name'])} }}\n\n"
        out += f"{sentence(fl['description'])}\n\n"
        out += f"Written as\n:   {', '.join(code(p + fl['name']) for p in prefixes)}\n\n"
        if fl.get("rule"):
            out += f"Matches when\n:   {sentence(no_semicolons(fl['rule']).rstrip('.'))}\n\n"
    return out


def grammar_page(schema: dict) -> str:
    g = schema["grammar"]
    srcs = list(g["source"].values())
    out = front_matter(
        "Query language",
        "This page describes the reNgine query language. It has the rules for fields, operators, connectors, lists, ranges, "
        "regular expressions, dates and free text. It also lists the limits and the error messages.",
        srcs, SCRIPT, layout="reference")
    out += gen_line([DATA], SCRIPT)
    out += ("A query is a line of text that selects results, such as `tech:nginx is:live`. "
            "reNgine accepts a query in three places.\n\n"
            "- The query bar of every result table.\n"
            "- The `q` field of the search operations of the HTTP API.\n"
            "- The `query` argument of the MCP tool `query_assets`.\n\n"
            "The rules are the same in all three. [Search the attack surface](../../pentesters/query.md) is the step-by-step introduction.\n\n")

    out += "## Dimensions\n\n"
    out += ("A dimension is one of the seven types of result. Each dimension has its own fields and flags, listed on its page.\n\n")
    rows = []
    for dim in schema["dimensions"]:
        rows.append([f"[{dim['label']}]({PAGES[dim['id']]}.md)", sentence(dim["row"]), len(dim["fields"]), len(dim["flags"]), code("POST " + API[dim["id"]])])
    out += table(["Dimension", "One row", "Fields", "Flags", "Search API"], rows)

    out += "## Terms\n\n"
    out += ("A query is a list of terms. A term is `field<operator>value`, a flag such as `is:live`, or a bare word. "
            "A bare word is a word on its own, with no field name. "
            "A row must match both of two terms that are next to each other. This table has examples of common queries.\n\n")
    out += table(["Query", "Matches"], [
        [code("status:200") + "{ .rn-q }", "Rows whose status equals 200"],
        [code("tech:nginx is:live") + "{ .rn-q }", "Live rows whose technology contains nginx"],
        [code("is:live and (status:403 or status:401)") + "{ .rn-q }", "Live rows that answer 403 or 401"],
        [code('title:"sign in"') + "{ .rn-q }", "Rows whose title contains the phrase sign in"],
        [code("tech:[nginx,apache]") + "{ .rn-q }", "Rows whose technology contains either value"],
        [code("status:200..399") + "{ .rn-q }", "Rows with a status from 200 to 399, both included"],
        [code("not is:cdn") + "{ .rn-q }", "Rows that are not served through a CDN"],
        [code("jenkins") + "{ .rn-q }", "Rows where any free-text field contains jenkins"],
    ])

    out += "## Operators\n\n"
    out += "The operator sets how reNgine compares a field with the value.\n\n"
    out += table(["Operator", "Meaning"], [[code(o["symbol"]), o["description"]] for o in g["operators"]])
    out += "### Operators by type\n\n"
    out += ("The operators that a field accepts depend on its type. Each dimension page gives the type of its fields. "
            "This table lists the operators of each type and how they match.\n\n")
    def type_match(t: str, ops: list[str]) -> str:
        kind = t if t in g["match_semantics"] else TYPE_MATCH.get(t, "")
        return match_text(kind, ops, "#dates", with_ne=True) or "Depends on the field. See the field reference of its dimension."

    out += table(["Type", "Operators", "Matching"], [
        [code(t), " ".join(code(o) for o in ops), type_match(t, ops)] for t, ops in g["operators_by_type"].items()])
    out += ("Some fields hold a list of values. On such a field, `:` finds the value inside any item of the list, in any case, "
            "and `=` equals one item, with the same case. "
            "Some fields read related rows. For example, `vuln` reads the findings of a web asset, "
            "and `port` reads the ports of its addresses. "
            "The HTTP response fields of a web asset, such as `path`, `header` and `tls.version`, "
            "read every response stored for the host. "
            "On a field that reads related rows, `!=` returns the rows that `=` does not match, "
            "and `!~` returns the rows that `~` does not match. "
            "When the field also holds a list, as `cve` does, `!=` returns the rows that `:` does not match. "
            "A row with no related row matches. "
            "`vuln!=critical` finds the web assets with no critical finding, including the web assets with no finding. "
            "The rule is the same in every dimension. "
            "The field reference of each dimension page gives the matching rules of each field.\n\n")

    out += "## Connectors\n\n"
    out += "Connectors combine terms. They require both terms, accept either term, exclude rows, or group parts of a query.\n\n"
    def symbols(text: str) -> str:
        text = re.sub(r"(?<=\s)([-!])(?=\s)", lambda m: code(m.group(1)), text)
        return re.sub(r"\b(is:live and \(status:403 or status:401\)|tech:\[nginx,apache\]|status:200\.\.399)", lambda m: code(m.group(1)) + "{ .rn-q }", text)

    out += table(["Syntax", "Meaning"], [[code(c["symbol"]), symbols(c["description"])] for c in g["connectors"]])
    out += "These words and symbols mean the same thing.\n\n"
    out += table(["Word", "Same as"], [[code(k), code(v)] for k, v in g["connector_words"].items()])
    def prec(p: str) -> str:
        head, _, rest = p.partition(" (")
        words = " or ".join(code(w.strip()) for w in head.split(" / "))
        return words + (f" ({rest}" if rest else "")

    out += ("When a query mixes connectors, reNgine applies them in this order: "
            + ", then ".join(prec(p) for p in g["precedence"]) + ". Parentheses group terms another way.\n\n")
    out += ("To exclude rows, write " + join_words([code(n.split(" (")[0]) for n in g["negation"]], "or")
            + ". `!=` and `!~` are operators. reNgine does not read the `!` in them as `not`.\n\n")

    out += "## Values\n\n"
    out += "This table has the rules for the value in a term.\n\n"
    out += table(["Topic", "Rule"], [
        ["Quoting", g["quoting"]],
        ["Lists", sentence(no_semicolons(g["lists"]).rstrip("."))],
        ["Ranges", sentence(g["ranges"])],
        ["Wildcards", g["wildcards"]],
        ["Status classes", "Status fields also accept " + ", ".join(code(v) for v in g["status_classes"]["values"]) + "."],
        ["Presence words", "True: " + ", ".join(code(w) for w in g["presence_words"]["true"]) + ". False: " + ", ".join(code(w) for w in g["presence_words"]["false"]) + "."],
        # terms.py json_array_match (`=` is has_any), endpoint_compiler.py _dir_match (LIKE on dir_path)
        ["Case", "Field names, connectors and flags ignore upper and lower case. Values do too, with two exceptions. "
                 "`=` on a field that holds a list matches one item of the list exactly, with the same case. "
                 "To find an item in any case, use `:`, for example " + code("tech:nginx") + ". "
                 "The `dir` field of endpoints keeps the case of the path."],
    ])

    out += "### Units\n\n"
    out += ("Size and time fields accept a unit after the number, for example "
            + code("size:>1mb") + "{ .rn-q } or " + code("time:>500ms") + "{ .rn-q } on web assets.\n\n")
    out += table(["Kind", "Units"], [
        ["Bytes", ", ".join(f"{code(k)} = {v:,}" for k, v in g["units"]["bytes"].items())],
        ["Duration", ", ".join(f"{code(k)} = {v:g} s" for k, v in g["units"]["duration_seconds"].items())],
    ])

    d = g["dates"]
    out += "### Dates\n\n"
    out += ("A date field accepts a relative age, an absolute date or a word. "
            "For example, " + code("discovered:<7d") + "{ .rn-q } finds web assets recorded in the last 7 days.\n\n")
    out += table(["Form", "Meaning"], [
        ["Relative age", "A number and a unit: " + ", ".join(code(u) for u in d["relative_units_seconds"]) + f". {sentence(no_semicolons(d['past_fields']))}"],
        ["Future dates", sentence(d["future_fields"])],
        ["Absolute", ", ".join(code(f) for f in d["absolute_formats"][:3]) + f" and ISO 8601. {sentence(d['absolute'])}"],
        ["Words", ", ".join(code(w) for w in d["words"]) + ". Both mean the current moment."],
        ["Time zone", sentence(d["timezone"])],
    ])

    r = g["regex"]
    out += "### Regular expressions\n\n"
    out += (f"`~` and `!~` match a field against a PostgreSQL regular expression "
            f"and ignore upper and lower case. They work on string fields only. A pattern can be up to {r['max_length']} characters. "
            "reNgine checks that the pattern is valid before it runs the query. Put quotes around a pattern that contains whitespace, `(` or `)`.\n\n")

    ft = g["free_text"]
    out += "## Free text\n\n"
    out += ("Free text is a search without a field name. "
            "reNgine looks for the bare word or the quoted phrase in every free-text field of the dimension, the same way `:` does. "
            "A row matches when any of those fields matches. Each dimension page lists its free-text fields. "
            f"A query can hold up to {ft['max_terms']} free-text words. "
            "When `name` in `name:value` is not a field, reNgine reads the term as one free-text word. "
            "The query bar then shows **\"name\" is not a field, searched as text**.\n\n")

    lim = g["limits"]
    out += "## Limits\n\n"
    out += "Every query must stay within these limits.\n\n"
    out += table(["Limit", "Value"], [
        ["Query length", f"{lim['max_query_length']:,} characters"],
        ["Terms and connectors", f"{lim['max_query_nodes']} parts"],
        ["Free-text words", str(lim["max_free_terms"])],
        ["Regular expression length", f"{lim['max_regex_length']} characters"],
        ["Largest number", f"{lim['max_number']:,}"],
        ["Count cap", f"{lim['count_cap']:,} rows. When a count reaches the cap, reNgine reports `total_capped: true`."],
        ["Groups returned", str(lim["max_groups"])],
        ["Statement timeout", lim["statement_timeout"]],
        ["Queries in one count request", str(lim["count_request_max_queries"])],
    ])

    e = g["errors"]
    out += "## Errors\n\n"
    out += ("When reNgine cannot read a query, it reports what is wrong and where. "
            "The HTTP API returns HTTP 200 with an `error` object and no rows. "
            "The object has `message`, `hint`, `start` and `end`. `start` and `end` are the positions of the problem in the query. "
            "`end` is exclusive, so it points to the first character after the problem. "
            "In the interface, the query bar underlines that part of the query. "
            "This table lists each message and its hint.\n\n")
    rows = []
    for msg in e["parser_messages"]:
        m, _, h = msg.partition(" / ")
        rows.append([m, h])
    out += table(["Message", "Hint"], rows)
    out += "### Database errors\n\n"
    out += ("A query can be valid and still fail in the database, for example when the search times out. "
            "reNgine then returns one of these messages.\n\n")
    out += table(["SQLSTATE", "Message", "Hint"], [[code(k), v[0], v[1] or ""] for k, v in e["database_messages"].items()])
    return out


def main() -> None:
    schema = load(DATA)
    api_paths = set(load("openapi.json")["paths"])
    mcp_dims = set(load("mcp-dimensions.json")["dimension_keys"])
    changed = 0
    changed += write(OUT / "index.md", grammar_page(schema))
    for dim in schema["dimensions"]:
        changed += write(OUT / f"{PAGES[dim['id']]}.md", dimension_page(dim, schema, api_paths, mcp_dims))
    print(f"gen_query: {len(schema['dimensions']) + 1} pages, {changed} changed")


if __name__ == "__main__":
    main()
