"""Write reference/mcp-tools.md, agents/mcp/tools.md and agents/mcp/server-instructions.md from data/mcp-tools.json."""

from __future__ import annotations

import json

from gen_common import DOCS, code, front_matter, gen_line, load, sentence, table, write

SCRIPT = "scripts/gen_mcp.py"
DATA = "mcp-tools.json"
GROUP_ORDER = ["Orient", "Interrogate", "Explain", "Act"]
CAP_ORDER = ["read", "plan", "write", "launch"]
GROUP_INTRO = {
    "Orient": "These tools list projects, targets, scan engines and scan contexts. "
              "They also describe the query language, show the status of a scan, and show what was scanned for a target.",
    "Interrogate": "These tools read scan results. They search, count and group assets, compare runs "
                   "and report what changed. They also check one CVE, or the mail and DNS posture of a domain.",
    "Explain": "These tools explain one finding in full, or show what the scanner did in a run.",
    "Act": "These tools change data or start work. They plan a scan, add, update or delete targets, and record triage decisions. "
           "They also start, pause, resume or cancel scans and focused rescans.",
}


def reach(tool: dict) -> str:
    return '<span class="rn-tag active">Active</span>' if tool["touches_target"] else '<span class="rn-tag passive">Passive</span>'


def fmt_default(p: dict) -> str:
    if p["required"]:
        return "Required"
    d = p["default"]
    if d is None:
        return "None"
    if isinstance(d, bool):
        return code("true" if d else "false")
    if isinstance(d, (list, dict)):
        return code(json.dumps(d))
    return code(d)


def constraints(p: dict) -> str:
    c = p.get("constraints") or {}
    parts = []
    if "minimum" in c or "maximum" in c:
        parts.append(f"{c.get('minimum', '')} to {c.get('maximum', '')}".strip())
    if "maxItems" in c:
        parts.append(f"At most {c['maxItems']} items")
    if "maxLength" in c:
        parts.append(f"At most {c['maxLength']} characters")
    if "enum" in c:
        parts.append(", ".join(code(v) for v in c["enum"]))
    for k, v in c.items():
        if k not in ("minimum", "maximum", "maxItems", "maxLength", "enum"):
            parts.append(f"{k} {v}")
    return ". ".join(parts)


def tools_sorted(data: dict) -> list[dict]:
    return sorted(data["tools"], key=lambda t: (GROUP_ORDER.index(t["group"]) if t["group"] in GROUP_ORDER else 9, CAP_ORDER.index(t["capability"]), t["name"]))


def reference_page(data: dict) -> str:
    srv = data["server"]
    out = front_matter(
        "MCP tools",
        f"The reNgine MCP server has {len(data['tools'])} tools. This page lists what each tool does, the capability it needs, "
        "whether it sends traffic to the target, its parameters and what it returns.",
        ["mcp/registry.py", "mcp/tools/", "mcp/capabilities.py"], SCRIPT, layout="reference",
        summary=f"The {len(data['tools'])} reNgine MCP tools, with the capability each one needs, "
                "whether it sends traffic to the target, its parameters and what it returns.")
    out += gen_line([DATA], SCRIPT)
    out += ("An AI agent works with reNgine through the tools of the reNgine MCP server. "
            "A tool is one action the agent can call, such as searching results or starting a scan. "
            "Each tool needs a capability, which is a permission on the token that the agent uses. "
            "An MCP client only sees and calls the tools that its token allows. "
            "[Capabilities and tokens](../agents/mcp/capabilities.md) describes how to set what a token can do.\n\n")
    out += (f"The server is called `{srv['name']}`. Its endpoint is `{srv['endpoint_url_shape']}`, "
            f"and it uses protocol version `{srv['protocol']}`. "
            "A tool that also has a Telegram command lists it under **Telegram command**.\n\n")
    out += "## All tools\n\n"
    out += ("This table lists every tool by group. "
            "**Reach** shows whether a tool sends traffic to the target. Each tool name links to its parameters and what it returns.\n\n")
    rows = []
    for t in tools_sorted(data):
        rows.append([f"[{code(t['name'])}](#{t['name']})", t["group"], t["capability"], reach(t), t["title"]])
    out += table(["Tool", "Group", "Capability", "Reach", "Title"], rows)

    for group in GROUP_ORDER:
        tools = [t for t in tools_sorted(data) if t["group"] == group]
        if not tools:
            continue
        out += f"## {group}\n\n"
        if group in GROUP_INTRO:
            out += GROUP_INTRO[group] + "\n\n"
        for t in tools:
            out += f"### {t['name']} {{ #{t['name']} }}\n\n"
            out += f"{sentence(t['description'])}\n\n"
            out += f"Title\n:   {t['title']}\n\n"
            out += f"Capability\n:   `{t['capability']}`\n\n"
            out += f"Sends traffic to the target\n:   {reach(t)} {sentence(t['traffic_note'])}\n\n"
            hints = []
            if t.get("read_only_hint"):
                hints.append("`readOnlyHint`")
            if t.get("destructive_hint"):
                hints.append("`destructiveHint`")
            if hints:
                out += f"Annotations\n:   {', '.join(hints)}\n\n"
            if t.get("chat_command"):
                out += f"Telegram command\n:   [`/{t['chat_command']}`](remote-control-commands.md#{t['chat_command']})\n\n"
            if t.get("context_tokens"):
                out += f"Context cost\n:   About {t['context_tokens']:,} tokens for its entry in `tools/list`\n\n"
            if t["params"]:
                out += "The tool takes these parameters.\n\n"
                rows = [[code(p["name"]), code(p["type"]), fmt_default(p), constraints(p), sentence(p["description"])] for p in t["params"]]
                out += table(["Parameter", "Type", "Default", "Constraints", "Description"], rows)
            else:
                out += "The tool takes no parameters.\n\n"
            out += f"Returns\n:   {sentence(t['returns'])}\n\n"
            if t.get("examples"):
                out += "These examples show the tool name and then its arguments.\n\n"
                out += "```text\n" + "\n".join(t["examples"]) + "\n```\n\n"
    return out


def overview_page(data: dict) -> str:
    out = front_matter(
        "Tools",
        f"The reNgine MCP server has {len(data['tools'])} tools that an AI agent can call. "
        "This page lists them by the capability a token needs.",
        ["mcp/registry.py", "mcp/tools/", "mcp/capabilities.py"], SCRIPT, layout="pane")
    out += gen_line([DATA], SCRIPT)
    caps = {c["id"]: c for c in data["capabilities"]}
    out += '<div class="rn-split" markdown>\n<div class="rn-prose" markdown>\n\n'
    out += ("A capability is a permission on a token. Each tool needs one capability, "
            "and a token only sees the tools for the capabilities it has. "
            "Every token has Read. The other capabilities are optional for each token. "
            "<span class=\"rn-tag passive\">Passive</span> means a tool sends no traffic to the target. "
            "<span class=\"rn-tag active\">Active</span> means it does.\n\n")
    for cap in CAP_ORDER:
        c = caps[cap]
        tools = [t for t in tools_sorted(data) if t["capability"] == cap]
        if c["always_granted"]:
            ceiling = "Every token has this capability."
        elif c["default_ceiling"]:
            ceiling = "The instance ceiling allows this capability on tokens by default."
        else:
            ceiling = "The instance ceiling does not allow this capability by default. An administrator must allow it before any token can use it."
        out += f"## {c['label']}\n\n{sentence(c['description'])} {ceiling}\n\n"
        rows = [[f"[{code(t['name'])}](../../reference/mcp-tools.md#{t['name']})", reach(t), sentence(t["description"].split(". ")[0])] for t in tools]
        out += table(["Tool", "Reach", "What it does"], rows)
    out += "</div>\n<div class=\"rn-pane\" markdown>\n"
    out += '<div class="rn-pane-head"><b>Tool discovery</b><span>JSON-RPC 2.0</span></div>\n\n'
    out += "/// tab | MCP\n"
    out += '<div class="rn-pane-label">request</div>\n\n'
    out += "```json\n" + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, indent=2) + "\n```\n\n"
    read_tools = [t["name"] for t in tools_sorted(data) if t["capability"] == "read"]
    out += '<div class="rn-pane-label">tools a read-only token sees</div>\n\n'
    out += "```text\n" + "\n".join(read_tools) + "\n```\n"
    out += "///\n\n"
    out += "/// tab | Call\n"
    out += '<div class="rn-pane-label">tools/call</div>\n\n'
    call = {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "resolve_target", "arguments": {"target": "example.com"}}}
    out += "```json\n" + json.dumps(call, indent=2) + "\n```\n"
    out += "///\n\n"
    out += "</div>\n</div>\n\n"
    out += "The [MCP tools reference](../../reference/mcp-tools.md) lists the parameters of each tool and what it returns.\n"
    return out


def instructions_page(data: dict) -> str:
    srv = data["server"]
    out = front_matter(
        "Server instructions",
        "reNgine sends a short text to every MCP client that connects. The text explains how to use the tools. "
        "This page shows that text and lists the protocol details of the server.",
        ["mcp/server.py", "mcp/protocol.py", "mcp/transport.py", "mcp/stdio.py"], SCRIPT, layout="pane")
    out += gen_line([DATA], SCRIPT)
    out += '<div class="rn-split" markdown>\n<div class="rn-prose" markdown>\n\n'
    out += ("The client receives this text in the `instructions` field of the `initialize` result. "
            "It tells the agent which tool to call first, how to read coverage, and how to treat the data it gets back.\n\n")
    out += "## Instructions\n\n"
    for para in srv["instructions"].split("\n\n"):
        out += "> " + para.strip().replace("\n", " ") + "\n>\n"
    out = out.rstrip(">\n") + "\n\n"
    out += "## Server\n\n"
    out += "This table lists the connection details of the server.\n\n"
    out += table(["Property", "Value"], [
        ["Name", code(srv["name"])],
        ["Endpoint", code(srv["endpoint_url_shape"])],
        ["Protocol version", code(srv["protocol"])],
        ["Accepted versions", ", ".join(code(v) for v in srv["supported_protocols"])],
        ["Methods", ", ".join(code(m) for m in srv["methods"])],
        ["Rate limit", f"{srv['default_rate_limit_per_minute']} calls a minute for each token by default. The limit can be set from 1 to 10,000"],
        ["stdio command", code(srv["stdio_command"])],
    ])
    out += ("If the client asks for one of the accepted versions, the server answers with that version. "
            f"Otherwise it answers with `{srv['protocol']}`.\n\n")
    out += "</div>\n<div class=\"rn-pane\" markdown>\n"
    out += '<div class="rn-pane-head"><b>initialize</b><span>JSON-RPC 2.0</span></div>\n\n'
    out += "/// tab | MCP\n"
    out += '<div class="rn-pane-label">result</div>\n\n'
    result = {"protocolVersion": srv["protocol"], "capabilities": {"tools": {"listChanged": False}},
              "serverInfo": {"name": srv["name"], "version": "3.0.0"}, "instructions": "This is the MCP server for reNgine, …"}
    out += "```json\n" + json.dumps(result, indent=2) + "\n```\n"
    out += "///\n\n"
    out += "</div>\n</div>\n"
    return out


def main() -> None:
    data = load(DATA)
    changed = 0
    changed += write(DOCS / "reference" / "mcp-tools.md", reference_page(data))
    changed += write(DOCS / "agents" / "mcp" / "tools.md", overview_page(data))
    changed += write(DOCS / "agents" / "mcp" / "server-instructions.md", instructions_page(data))
    print(f"gen_mcp: 3 pages, {changed} changed")


if __name__ == "__main__":
    main()
