"""Write reference/remote-control-commands.md from data/chat-commands.json and data/chat-help.txt."""

from __future__ import annotations

import re

from gen_common import DATA, DOCS, code, front_matter, gen_line, join_words, load, sentence, table, write

SCRIPT = "scripts/gen_chat.py"
GROUPS = ["Targets", "Scans", "Results", "Lookups", "Chat"]


def help_blocks() -> dict[str, str]:
    text = (DATA / "chat-help.txt").read_text(encoding="utf-8")
    blocks = {}
    for m in re.finditer(r"^===== /help ?(\S*) =====\n(.*?)(?=^=====|\Z)", text, re.S | re.M):
        body = re.split(r"^-----", m.group(2), flags=re.M)[0].strip()
        blocks[m.group(1) or "_index"] = body
    return blocks


def reach(c: dict) -> str:
    return '<span class="rn-tag active">Active</span>' if c["touches_target"] else '<span class="rn-tag passive">Passive</span>'


def page() -> str:
    cmds = load("chat-commands.json")
    helps = help_blocks()
    out = front_matter(
        "Remote control commands",
        f"Remote control has {len(cmds)} Telegram commands. This page lists the arguments of each command, "
        "the capability it needs, and whether it asks for an authenticator code.",
        ["channels/commands.py", "channels/dispatch.py", "channels/stepup.py", "mcp/tools/", "toolbox/"], SCRIPT, layout="reference")
    out += gen_line(["chat-commands.json", "chat-help.txt"], SCRIPT)
    out += ("Remote control runs reNgine commands from a Telegram chat. A command is a message to the bot, such as `/scan example.com`. "
            "An administrator must first pair the Telegram chat with a reNgine account. "
            "[Remote control over Telegram](../pentesters/telegram.md) describes the setup.\n\n")
    out += ("Most commands run an [MCP tool](mcp-tools.md) or a toolbox lookup. "
            "A capability is a permission given to the chat, and a command runs only when the chat has the capability it needs. "
            "A command that needs more than the read capability is marked **Second factor**. "
            "The bot asks for the authenticator code of the account before it runs that command. "
            "If the account has no authenticator set up, the chat can only run read commands.\n\n")
    if any("feature_labels" in c for c in cmds):
        free = [c["name"] for c in cmds if "remote_control" not in (c.get("features") or [])]
        out += ("The account paired with the chat also needs features. "
                f"Every command except {join_words([code('/' + n) for n in free])} needs the **Remote control** feature. "
                "Some commands need another feature as well, listed under **Features**. "
                "[Features](../pentesters/users.md#features) describes them.\n\n")
    out += ("The first argument is written as it is. Any other argument is written as `key=value`, "
            "as in `/scan example.com intensity=passive`.\n\n")
    if "_index" in helps:
        out += "## Help reply { #the-help-reply }\n\nThe bot replies to `/help` with this list.\n\n```text\n" + helps["_index"] + "\n```\n\n"
    out += "## All commands\n\n"
    out += ("This table lists every command. **Runs** shows the MCP tool or toolbox lookup that the command runs. "
            "<span class=\"rn-tag active\">Active</span> means the command sends traffic to the target.\n\n")
    rows = []
    for g in GROUPS:
        for c in [c for c in cmds if c["group_label"] == g]:
            runs = f"[`{c['tool']}`](mcp-tools.md#{c['tool']})" if c["source"] == "mcp" else (f"toolbox `{c['tool']}`" if c["source"] == "toolbox" else "Chat command")
            rows.append([f"[{code('/' + c['name'])}](#{c['name']})", g, c["capability"], reach(c), "Second factor" if c["steps_up"] else "", runs])
    out += table(["Command", "Group", "Capability", "Reach", "Confirmation", "Runs"], rows)
    for g in GROUPS:
        out += f"## {g} {{ #group-{g.lower()} }}\n\n"
        for c in [c for c in cmds if c["group_label"] == g]:
            out += f"### /{c['name']} {{ #{c['name']} }}\n\n"
            out += f"{sentence(c['description'])}\n\n"
            out += f"How to write it\n:   {code(c['usage'] if c['name'] != 'help' else '/help [command]')}\n\n"
            out += f"Capability\n:   `{c['capability']}`\n\n"
            if c.get("feature_labels"):
                out += "Features\n:   " + ", ".join(f"**{f}**" for f in c["feature_labels"]) + "\n\n"
            out += f"Sends traffic to the target\n:   {reach(c)} {'Yes' if c['touches_target'] else 'No'}\n\n"
            if c["steps_up"]:
                out += "Confirmation\n:   Asks for the authenticator code of the account before it runs\n\n"
            if c.get("presets"):
                out += "Fixed arguments\n:   " + ", ".join(f"{code(k)} = {code(v)}" for k, v in c["presets"].items()) + "\n\n"
            if c["arguments"]:
                out += "The command takes these arguments.\n\n"
                rows = [[code(a["name"]), code(a["type"]), "Yes" if a["required"] else "No", code(a["default"]) if a.get("default") not in (None, "") else "",
                         sentence(a["description"]) if a["description"] else ""] for a in c["arguments"]]
                out += table(["Argument", "Type", "Required", "Default", "Description"], rows)
            if c["name"] in helps:
                out += f"The bot replies to `/help {c['name']}` with this text.\n\n"
                out += "```text\n" + helps[c["name"]] + "\n```\n\n"
    return out


def main() -> None:
    changed = write(DOCS / "reference" / "remote-control-commands.md", page())
    print(f"gen_chat: 1 page, {int(changed)} changed")


if __name__ == "__main__":
    main()
