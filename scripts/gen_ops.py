"""Write reference/cli.md, installer.md, configuration.md and tool-versions.md from data/repo.json and data/env-notes.json."""

from __future__ import annotations

import re

from gen_common import DOCS, code, front_matter, gen_line, load, sentence, table, upper_first, write

SCRIPT = "scripts/gen_ops.py"

# What each command runs, read from deploy/rengine.
CLI_NOTES = {
    "start": ("`docker compose up -d`", ""),
    "stop": ("`docker compose down`. It removes the containers and the network, and it keeps the volumes.", ""),
    "restart": ("`docker compose down`, then `docker compose up -d`", ""),
    "status": ("`docker compose ps`, then a request to `<PUBLIC_ORIGIN>/api/v1/health/health`. "
               "On an install with its own certificate, it also reads the certificate in `tls/`",
               "`API answering at <origin>`, or `The API did not respond. Check that the api service is running.` "
               "With its own certificate, also `Certificate expires in <n> days.`, or `Certificate expired on <date>.` "
               "followed by `Replace it with: rengine tls set <cert> <key>`, or `The certificate in <dir>/tls was not read.`"),
    "logs": ("`docker compose logs -f --tail 200`, for every service or only for the services you name", ""),
    "scale": ("Writes `WORKER_SCANS_REPLICAS=<n>` to `.env`, then `docker compose up -d worker-scans`", "`error: usage: rengine scale <n>`"),
    "update": ("Downloads the release and pulls its images. Saves a database snapshot. Stops the services that hold a database connection. "
               "Replaces the compose file, the CLI and the backup script. Starts the stack",
               "`Already on <tag>.`, `Updated to <tag>.`, `Running scans: <n>. Stages in flight run again after the update.`"),
    "backup": ("`scripts/backup.sh dump`, into `./backups` or the directory given", ""),
    "restore": ("`scripts/backup.sh restore <archive>`", "`error: usage: rengine restore <archive>`"),
    "reset-password": ("`docker compose exec api /app/.venv/bin/python -m app.reset_password`. It asks for the new password "
                       "inside the api container, or reads it from stdin. The api service must be running",
                       "`Password reset for <user>.`, `Sessions signed out.`, `Two-factor authentication removed.`, "
                       "`No user named <user>.`, `error: the api service is not running. Start it with: rengine start`"),
    "tls show": ("Prints the mode from `TLS_MODE` in `.env`. With its own certificate, it also prints the subject, the issuer, "
                 "the names, the expiry date and the days left of the certificate in `tls/`",
                 "`warning: the certificate does not name <host>.`, "
                 "`warning: the caddy container cannot read <dir>/tls/key.pem. Run rengine tls set again.`"),
    "tls set": ("Checks the certificate and the key, copies them into `tls/` and recreates the `caddy` container alone. "
                "When Caddy does not start with the new pair, it puts the previous pair back",
                "`Certificate replaced. Caddy restarted.`, `Certificate replaced. It is served from the next start.`, "
                "`error: caddy did not load the certificate. The previous certificate is restored. Check the logs: rengine logs caddy`, "
                "`error: this install does not serve its own certificate. Run install.sh and choose Reconfigure to change the mode.`"),
    "tls check": ("Runs the openssl checks of `tls set` and the host check. It does not have Caddy load the pair and copies nothing. "
                  "It runs without an install. The host defaults to the host of `PUBLIC_ORIGIN`",
                  "`Certificate valid for <n> days.`, `warning: the certificate does not name <host> in its subject alternative names.`"),
    "uninstall": ("Asks for confirmation, then `docker compose down --volumes --remove-orphans` and removes the `rengine` link",
                  "`Containers and data volumes are removed. Backups, .env and tls/ stay in <dir>.`"),
    "version": ("Prints `RENGINE_TAG` from `.env`", ""),
}
CLI_PAGES = {
    "update": ("Update and roll back", "../pentesters/update.md"),
    "backup": ("Back up and restore", "../pentesters/backup.md"),
    "restore": ("Back up and restore", "../pentesters/backup.md"),
    "reset-password": ("Reset a password from the server", "../pentesters/users.md#reset-password"),
    "uninstall": ("Uninstall reNgine", "../pentesters/uninstall.md"),
    "status": ("Troubleshooting", "../pentesters/troubleshooting.md"),
    "logs": ("Troubleshooting", "../pentesters/troubleshooting.md"),
    "scale": ("Troubleshooting", "../pentesters/troubleshooting.md"),
    "tls show": ("Own certificate", "../pentesters/install.md#own-certificate"),
    "tls set": ("Replace the certificate", "../pentesters/install.md#replace-the-certificate"),
    "tls check": ("Own certificate", "../pentesters/install.md#own-certificate"),
}


def cli_page(repo: dict) -> str:
    cli = repo["cli"]
    out = front_matter("rengine CLI", "The `rengine` command manages a reNgine install on its server. It starts, stops, updates, backs up and restores reNgine, "
                       f"checks its health, prints its logs and resets a password. This page lists all {len(cli['commands'])} commands and what each one runs.",
                       ["deploy/rengine", "scripts/backup.sh"], SCRIPT, layout="reference")
    out += gen_line(["repo.json"], SCRIPT)
    out += ("The installer puts the command in `bin/rengine` inside the install directory. It also adds a link to it in `/usr/local/bin` or `~/.local/bin`. "
            "The command runs Docker Compose in the install directory, and it needs the `.env` file that the installer wrote. `rengine tls check` runs without `.env`. "
            "If root owns the install directory, run the command with `sudo`. "
            "When a command fails, it prints `error: <message>` and exits with status 1.\n\n")
    out += "Run `rengine` with no command, or `rengine help`, to print this summary:\n\n"
    out += "```text\n" + cli["help"] + "\n```\n\n"
    out += "## Commands\n\n"
    out += "This table lists each command. Each command links to its section.\n\n"
    rows = []
    for c in cli["commands"]:
        usage = f"rengine {c['name']}" + (f" {c['args']}" if c["args"] else "")
        opts = "".join(f" {code(o['flag'])}: {o['description']}." for o in c["options"])
        rows.append([f"[{code(usage)}](#{c['name'].replace(' ', '-')})", sentence(upper_first(c["description"])) + opts])
    out += table(["Command", "What it does"], rows)
    for c in cli["commands"]:
        usage = f"rengine {c['name']}" + (f" {c['args']}" if c["args"] else "")
        out += f"## {c['name']} {{ #{c['name'].replace(' ', '-')} }}\n\n"
        out += f"```bash\n{usage}\n```\n\n"
        out += sentence(upper_first(c["description"])) + "\n\n"
        runs, msgs = CLI_NOTES.get(c["name"], ("", ""))
        if runs:
            out += f"Runs\n:   {sentence(runs)}\n\n"
        for o in c["options"]:
            out += f"`{o['flag']}`\n:   {sentence(upper_first(o['description']))}\n\n"
        if msgs:
            out += f"What it prints\n:   {msgs}\n\n"
        if c["name"] in CLI_PAGES:
            label, link = CLI_PAGES[c["name"]]
            out += f"Guide\n:   [{label}]({link})\n\n"
    return out


def installer_page(repo: dict) -> str:
    inst = repo["installer"]
    flags = [i for g in inst["groups"] if g["title"] != "Environment" for i in g["items"]]
    env_vars = [i for g in inst["groups"] if g["title"] == "Environment" for i in g["items"]]
    out = front_matter("Installer flags",
                       "`install.sh` is the script that installs reNgine. "
                       f"This page lists its {len(flags)} flags and "
                       + ("the one environment variable the installer reads." if len(env_vars) == 1
                          else f"the {len(env_vars)} environment variables the installer reads."),
                       ["install.sh", "README.md"], SCRIPT, layout="reference")
    out += gen_line(["repo.json"], SCRIPT)
    out += ("Without flags, the installer asks for each setting. "
            "With a reachability flag, it runs without asking, for example from a provisioning script. "
            "[Install reNgine](../pentesters/install.md) is the step-by-step guide.\n\n")
    out += "Run `install.sh --help` to print this summary:\n\n"
    out += "```text\n" + inst["help"] + "\n```\n\n"
    mem, disk, build = inst.get("memory_gb"), inst.get("disk_gb"), inst.get("build_memory_swap_gb")
    if mem and disk:
        out += (f"The installer checks the host first. It stops if the host has less than {mem['minimum']} GB of memory "
                f"or {disk['minimum']} GB of free disk. The recommended size is {mem['recommended']} GB of memory and {disk['recommended']} GB of disk. "
                + (f"With `--build`, it also stops if memory and swap together come to less than {build} GB. " if build else "")
                + "`--force` skips these checks.\n\n")
    home = inst.get("dir_default")
    for g in inst["groups"]:
        title = g["title"].replace(", one of", "")
        own_cert = title.startswith("Own certificate")
        if own_cert:
            title = "Own certificate"
        out += f"## {title}\n\n"
        if own_cert:
            out += ("Pass the two flags together, with `--domain` or `--ip` for the host. "
                    "See [Own certificate](../pentesters/install.md#own-certificate).\n\n")
        if g["title"].endswith("one of"):
            out += ("Reachability is where the reNgine instance is served. It can be a public domain, the address of the server, "
                    "or only the server itself. The installer takes one of these flags.\n\n")
        elif title == "Options":
            out += "These flags set the ports, the first administrator, the install directory, the release and the other details of an install.\n\n"
        elif title == "Environment":
            out += "The installer also reads this from the environment.\n\n"
        rows = []
        for i in g["items"]:
            desc = i["description"] or ("Email of the first administrator" if i["flag"] == "--admin-email" else "")
            parts = []
            for part in desc.split("\n"):
                part = re.sub(r"(?<![\w`])(--[a-z][\w-]*|[a-z0-9.-]+/[\w./-]+|127\.0\.0\.1|443)(?![\w`])", lambda m: code(m.group(1)), part)
                part = upper_first(part.strip())
                parts.append(part + "." if part and part[-1] not in ".:!?)" else part)
            if i["flag"] == "--dir" and home:
                parts.append(f"Default {code(home['root'])} as root, {code(home['other'])} otherwise.")
            rows.append([code(i["flag"] + (" " + i["arg"] if i["arg"] else "")), " ".join(parts)])
        out += table(["Flag" if title != "Environment" else "Variable", "What it does"], rows)
    return out


def configuration_page(repo: dict, notes: dict) -> str:
    env = repo["env"]
    out = front_matter(
        "Configuration variables",
        f"This page lists the settings that reNgine reads from its environment files. It has the {env['count']} variables of `.env.example` "
        "and the ones an installed instance adds. For each variable it shows what it does and the value the installer writes.",
        [".env.example", "shared/config.py", "api/app/config.py", "install.sh", "docker-compose.prod.yml"], SCRIPT, layout="reference")
    out += gen_line(["repo.json", "env-notes.json"], SCRIPT)
    out += ("An installed instance reads its settings from `.env` and `api.env` in the install directory. The installer writes both files. "
            "`.env.example` in the repository is the template for the development stack. "
            "The services read a changed value after `rengine restart`.\n\n")
    out += ("!!! danger \"SECRET_KEY\"\n    `SECRET_KEY` encrypts the credentials, tokens and two-factor secrets that reNgine stores. "
            "Backup archives contain it. After it is replaced, reNgine can no longer read the stored secrets or the two-factor secrets.\n\n")
    out += ("Each section below matches a section of `.env.example`. **Example value** is the value in `.env.example`. "
            "**Installer** is the value the installer writes. **Effect** is what the variable changes.\n\n")
    v = notes["variables"]
    for sec in env["sections"]:
        title = sec["title"].split(",")[0].split(":")[0]
        out += f"## {title}\n\n"
        if sec["title"] != title:
            note = upper_first(sec["title"][len(title):].lstrip(",: "))
            note = re.sub(r": (docker [^`]+)$", lambda m: f": `{m.group(1)}`", note)
            out += sentence(note) + "\n\n"
        rows = []
        for var in sec["variables"]:
            n = v.get(var["name"], {})
            rows.append([f"{code(var['name'])}", code(var["default"]) if var["default"] else "Empty", n.get("installer", ""), n.get("note", sentence(upper_first(var["comment"])) if var["comment"] else "")])
        out += table(["Variable", "Example value", "Installer", "Effect"], rows)
    out += "## Variables outside .env.example\n\n"
    out += "An installed instance also uses these variables. `.env.example` does not list them.\n\n"
    out += table(["Variable", "Where", "Effect"], [[code(e["name"]), e["where"], e["note"]] for e in notes["extra"]])
    missing = [var["name"] for sec in env["sections"] for var in sec["variables"] if var["name"] not in v]
    if missing:
        raise SystemExit(f"gen_ops: env-notes.json has no note for {missing}")
    return out


def tools_page(repo: dict) -> str:
    t = repo["tools"]
    out = front_matter("Pinned tool versions",
                       "This page lists the exact version of every scanning tool, runtime and base image in reNgine 3.0.0.",
                       ["worker/Dockerfile", "api/Dockerfile", "frontend/Dockerfile", "frontend/Dockerfile.dev", "docker-compose.prod.yml"],
                       SCRIPT, layout="reference")
    out += gen_line(["repo.json"], SCRIPT)
    out += ("A pinned version is fixed in a file and does not change from one build to the next. "
            "reNgine pins each version in a Dockerfile or in the compose file. Every install of 3.0.0 runs the same scanning tools.\n\n")
    out += "## Scanning tools\n\n"
    out += "These are the scanning tools in the worker image. Each one is built or installed at the version in this table.\n\n"
    rows = [[code(x["name"]), code(x["version"]), code(x["module"]) if x["kind"] == "go" else x["module"], x["source"]] for x in t["tools"] if x["kind"] != "build"]
    out += table(["Tool", "Version", "Source", "Pinned in"], rows)
    build = [x for x in t["tools"] if x["kind"] == "build"]
    out += "## Build toolchain\n\n"
    out += "The images use these tools when they are built."
    if any(x["name"] == "Go toolchain" for x in build):
        out += " Go builds the scanning tools in the worker image."
    if any(x["name"] == "uv" for x in build):
        out += " uv installs the Python packages of the api and worker images."
    out += "\n\n"
    out += table(["Tool", "Version", "Pinned in"], [[x["name"], code(x["version"]), x["source"]] for x in build])
    if t.get("apt_packages"):
        out += ("## System packages\n\nThe worker image also installs these packages from the Debian archive of its base image. "
                "These packages are not pinned. An image gets the version that is in the archive when it is built. The packages are "
                + ", ".join(code(p) for p in t["apt_packages"]) + ".\n\n")
    out += "## Base images\n\n"
    out += "This table lists the images that each reNgine image is built on, and the images that the compose file runs directly.\n\n"
    out += table(["Image", "File", "Stage"], [[code(i["image"]), i["file"], i["stage"]] for i in t["images"] if not i.get("development")])
    for i in t["images"]:
        if i.get("development"):
            out += (f"`{i['file']}` builds an image of the development stack on {code(i['image'])}. "
                    "An install does not use it, and that base image is not pinned.\n\n")
    return out


def main() -> None:
    repo = load("repo.json")
    notes = load("env-notes.json")
    ref = DOCS / "reference"
    changed = 0
    changed += write(ref / "cli.md", cli_page(repo))
    changed += write(ref / "installer.md", installer_page(repo))
    changed += write(ref / "configuration.md", configuration_page(repo, notes))
    changed += write(ref / "tool-versions.md", tools_page(repo))
    print(f"gen_ops: 4 pages, {changed} changed")


if __name__ == "__main__":
    main()
