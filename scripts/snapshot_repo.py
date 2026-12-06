"""Write data/repo.json from files in a reNgine checkout: CLI, installer, configuration and tool versions."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def heredoc(text: str, func: str) -> list[str]:
    m = re.search(func + r"\(\)\s*\{\s*cat <<'EOF'\n(.*?)\nEOF", text, re.S)
    if not m:
        raise SystemExit(f"usage heredoc not found in {func}")
    return m.group(1).splitlines()


def parse_cli(repo: Path) -> dict:
    path = repo / "deploy" / "rengine"
    lines = heredoc(path.read_text(), "usage")
    commands: list[dict] = []
    for line in lines[2:]:
        if not line.strip():
            continue
        m = re.match(r"^  (\S+(?: \S+)*)(?:\s{2,}(.*))?$", line)
        if m and not line.startswith("    "):
            usage, desc = m.group(1), m.group(2) or ""
            name, _, args = usage.partition(" ")
            sub = re.match(r"^([a-z]+)(?: (.*))?$", args)
            if sub:
                name, args = f"{name} {sub.group(1)}", sub.group(2) or ""
            commands.append({"name": name, "args": args, "description": desc, "options": []})
            continue
        m = re.match(r"^\s{4,}(--\S+)\s+(.*)$", line)
        if m and commands:
            commands[-1]["options"].append({"flag": m.group(1), "description": m.group(2)})
        elif commands:
            commands[-1]["description"] = f"{commands[-1]['description']} {line.strip()}".strip()
    return {"source": "deploy/rengine", "usage": lines[0], "help": "\n".join(lines), "commands": commands}


def parse_installer(repo: Path) -> dict:
    path = repo / "install.sh"
    text = path.read_text()
    lines = heredoc(text, "usage")
    groups: list[dict] = []
    current: dict | None = None
    for line in lines[1:]:
        if not line.strip():
            continue
        if not line.startswith(" "):
            current = {"title": line.strip().rstrip(","), "items": []}
            groups.append(current)
            continue
        m = re.match(r"^  ((?:--|[A-Z])\S*)(?: (\[?<?[\w.]+>?\]?))?(?:\s{2,}(.*))?$", line)
        if m and current is not None:
            current["items"].append({"flag": m.group(1), "arg": m.group(2) or "", "description": m.group(3) or ""})
        elif current is not None and current["items"]:
            item = current["items"][-1]
            item["description"] = (item["description"] + "\n" + line.strip()).strip()
    intro = [g for g in groups if g["title"].startswith("Run without")]
    for g in intro:
        groups.remove(g)
    minimum = re.search(r"GB memory found\. (\d+) GB is the minimum, (\d+) GB is recommended", text)
    disk = re.search(r"GB disk free on \$\w+\. (\d+) GB is the minimum, (\d+) GB is recommended", text)
    build = re.search(r"--build needs (\d+) GB of the two together", text)
    home = re.search(r'if \[ "\$\(id -u\)" -eq 0 \]; then RENGINE_HOME="([^"]+)"; else RENGINE_HOME="([^"]+)"; fi', text)
    return {
        "source": "install.sh",
        "usage": lines[0],
        "help": "\n".join(lines),
        "groups": groups,
        "memory_gb": {"minimum": int(minimum.group(1)), "recommended": int(minimum.group(2))} if minimum else None,
        "disk_gb": {"minimum": int(disk.group(1)), "recommended": int(disk.group(2))} if disk else None,
        # memory plus swap that --build needs
        "build_memory_swap_gb": int(build.group(1)) if build else None,
        "dir_default": {"root": home.group(1), "other": home.group(2)} if home else None,
    }


def parse_env(repo: Path) -> dict:
    path = repo / ".env.example"
    sections: list[dict] = []
    current = {"title": "", "variables": []}
    pending: list[str] = []
    banner = False
    for raw in path.read_text().splitlines():
        line = raw.rstrip()
        if re.match(r"^# #{10,}$", line):
            banner = not banner
            if banner:
                pending = []
            continue
        if banner and line.startswith("# "):
            if current["variables"] or current["title"]:
                sections.append(current)
            current = {"title": line[2:].strip(), "variables": []}
            continue
        if not line:
            pending = []
            continue
        if line.startswith("#"):
            pending.append(line.lstrip("# ").strip())
            continue
        m = re.match(r"^([A-Z][A-Z0-9_]*)=(.*)$", line)
        if m:
            current["variables"].append({"name": m.group(1), "default": m.group(2), "comment": " ".join(pending)})
            pending = []
    sections.append(current)
    sections = [s for s in sections if s["variables"]]
    return {"source": ".env.example", "sections": sections, "count": sum(len(s["variables"]) for s in sections)}


def parse_tools(repo: Path) -> dict:
    tools: list[dict] = []
    worker = (repo / "worker" / "Dockerfile").read_text()
    m = re.search(r"go\.dev/dl/go([\d.]+)\.linux", worker)
    if m:
        tools.append({"name": "Go toolchain", "version": m.group(1), "module": "go.dev/dl", "kind": "build", "source": "worker/Dockerfile"})
    uv: dict[str, list[str]] = {}
    for df in ("api/Dockerfile", "worker/Dockerfile"):
        for ver in re.findall(r"^COPY --from=ghcr\.io/astral-sh/uv:([\w.\-]+)", (repo / df).read_text(), re.M):
            uv.setdefault(ver, []).append(df)
    for ver, files in uv.items():
        tools.append({"name": "uv", "version": ver, "module": "ghcr.io/astral-sh/uv", "kind": "build", "source": ", ".join(files)})
    for mod, ver in re.findall(r"go install -v (\S+)@(v[\w.\-]+)", worker):
        name = mod.rstrip("/.").split("/")[-1]
        if name in ("...", "cmd") or mod.endswith("/..."):
            name = mod.split("/")[2]
        if re.fullmatch(r"v\d+", name):
            name = mod.split("/")[2]
        tools.append({"name": name, "version": ver, "module": mod, "kind": "go", "source": "worker/Dockerfile"})
    for name, ver in re.findall(r"ARG ([A-Z]+)_VERSION=(v[\w.\-]+)", worker):
        tools.append({"name": name.lower(), "version": ver, "module": "release binary", "kind": "binary", "source": "worker/Dockerfile"})
    for name, ver in re.findall(r"pip install [^\n]*?([a-z0-9_\-]+)==([\w.]+)", worker):
        tools.append({"name": name, "version": ver, "module": "PyPI", "kind": "python", "source": "worker/Dockerfile"})
    apt = re.search(r"FROM base AS development\n\n#[^\n]*\nRUN apt-get update && apt-get install -y --no-install-recommends \\\n(.*?)&& rm -rf", worker, re.S)
    packages = []
    if apt:
        packages = [p for p in re.split(r"[\s\\]+", apt.group(1)) if p]
    images: list[dict] = []
    for df in sorted(repo.glob("*/Dockerfile*")):
        for base, stage in re.findall(r"^FROM (\S+)(?: AS (\S+))?", df.read_text(), re.M):
            base = base.split("@", 1)[0]
            if ":" in base:
                # Dockerfile.dev builds an image of the development stack only (docker-compose.yml)
                images.append({"image": base, "file": str(df.relative_to(repo)), "stage": stage,
                               "development": df.name.endswith(".dev")})
    compose = (repo / "docker-compose.prod.yml").read_text()
    for img in sorted(set(re.findall(r"image: ([a-z][\w./-]*:[\w.\-]+)(?:@sha256:[0-9a-f]+)?\s*$", compose, re.M))):
        images.append({"image": img, "file": "docker-compose.prod.yml", "stage": "", "development": False})
    return {"tools": tools, "apt_packages": packages, "images": images}


RESULTS = "frontend/src/lib/components/scans/results"
SHORTCUT_TABLES = [
    ("frontend/src/routes/(app)/targets/+page.svelte", "SHORTCUTS", "Targets list"),
    ("frontend/src/lib/components/scans/scan-history-table.svelte", "SHORTCUTS", "Scans list"),
    (f"{RESULTS}/interesting/interesting-table.svelte", "SHORTCUTS", "Exposures table"),
    (f"{RESULTS}/web-assets-table.svelte", "SHORTCUTS", "Web assets table"),
    (f"{RESULTS}/endpoints-table.svelte", "SHORTCUTS", "Endpoints table"),
    (f"{RESULTS}/services-table.svelte", "SHORTCUTS", "Services table"),
    (f"{RESULTS}/ips-table.svelte", "SHORTCUTS", "IP addresses table"),
    (f"{RESULTS}/vulnerabilities-table.svelte", "SHORTCUTS", "Vulnerabilities table"),
    (f"{RESULTS}/software-table.svelte", "SHORTCUTS", "Software table"),
    (f"{RESULTS}/secrets-table.svelte", "SHORTCUTS", "Secrets table"),
    ("frontend/src/lib/config/whats-new.ts", "NEW_KEYS", "What's new, events"),
    ("frontend/src/lib/config/whats-new.ts", "VISUAL_KEYS", "What's new, visual changes"),
    ("frontend/src/routes/(app)/bounty-hub/[platform]/+page.svelte", "SHORTCUTS", "Bounty reports"),
]


def ts_record(text: str, name: str) -> dict:
    m = re.search(name + r": Record<string, string> = \{(.*?)\};", text, re.S)
    return dict(re.findall(r"\[VulnState\.(\w+)\]: '([^']*)'", m.group(1))) if m else {}


def surface_nouns(repo: Path) -> dict:
    """{'WEB_ASSETS': {'noun': 'web asset', 'nounPlural': 'web assets'}, ...} from config/surface.ts."""
    text = (repo / "frontend/src/lib/config/surface.ts").read_text()
    out = {}
    for dim, body in re.findall(r"\[SurfaceDimension\.(\w+)\]: \{(.*?)\n\t\}", text, re.S):
        nouns = dict(re.findall(r"\b(noun|nounPlural): '([^']*)'", body))
        if nouns:
            out[dim] = nouns
    return out


def resolve_template(s: str, text: str, nouns: dict, rel: str) -> str:
    """Fill `${WEB.nounPlural}` and the like from the file's `const WEB = SURFACE[SurfaceDimension.X]`."""
    local = dict(re.findall(r"const (\w+) = SURFACE\[SurfaceDimension\.(\w+)\];", text))

    def sub(m: re.Match) -> str:
        dim = local.get(m.group(1))
        if dim not in nouns or m.group(2) not in nouns[dim]:
            raise SystemExit(f"cannot resolve {m.group(0)} in {rel}")
        return nouns[dim][m.group(2)]

    out = re.sub(r"\$\{(\w+)\.(noun|nounPlural)\}", sub, s)
    if "${" in out:
        raise SystemExit(f"unresolved template in {rel}: {s}")
    return out


def parse_shortcuts(repo: Path) -> list[dict]:
    vuln = (repo / "frontend/src/lib/config/vulnerabilities.ts").read_text()
    keys, labels = ts_record(vuln, "VULN_STATE_KEYS"), ts_record(vuln, "VULN_STATE_LABELS")
    send = re.search(r"SEND_SHORTCUT = '([^']+)'", (repo / "frontend/src/lib/config/connectors.ts").read_text()).group(1)
    nouns = surface_nouns(repo)
    consts = {
        "SEND_SHORTCUT": send,
        "Object.values(VULN_STATE_KEYS).join(' / ')": " / ".join(keys.values()),
        "Object.values(VULN_STATE_LABELS).join(', ')": ", ".join(labels.values()),
    }
    tables = []
    for rel, const, title in SHORTCUT_TABLES:
        text = (repo / rel).read_text()
        m = re.search(r"\b" + const + r": (?:\[string, string\]|Shortcut)\[\] = \[(.*?)\n\s*\];", text, re.S)
        if not m:
            raise SystemExit(f"shortcut table {const} not found in {rel}")
        rows = []
        for a, b in re.findall(r"\[\s*('[^']*'|`[^`]*`|[^,\]]+),\s*('[^']*'|`[^`]*`|[^\]]+?)\s*\]", m.group(1)):
            pair = []
            for v in (a.strip(), b.strip()):
                if v[:1] == "'":
                    v = v[1:-1]
                elif v[:1] == "`":
                    v = resolve_template(v[1:-1], text, nouns, rel)
                else:
                    v = consts.get(v, v)
                pair.append(v)
            rows.append(pair)
        line = text[: m.start()].count("\n") + 1
        tables.append({"title": title, "source": f"{rel}:{line}", "rows": rows})
    return tables


def source_commit(repo: Path) -> dict | None:
    """The checkout's HEAD: short hash and commit date. The generators stamp the date as `revised`."""
    try:
        out = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%h %cs"],
                             capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return None
    return {"hash": out[0], "date": out[1]} if len(out) == 2 else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=str(ROOT.parent / "rengine"), help="path to a reNgine checkout")
    ap.add_argument("--out", default=str(ROOT / "data" / "repo.json"))
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    data = {
        "generated_by": "scripts/snapshot_repo.py",
        "version": (repo / "VERSION").read_text().strip(),
        "source_commit": source_commit(repo),
        "cli": parse_cli(repo),
        "installer": parse_installer(repo),
        "env": parse_env(repo),
        "tools": parse_tools(repo),
        "shortcuts": parse_shortcuts(repo),
    }
    Path(args.out).write_text(json.dumps(data, indent=1) + "\n")
    print(f"wrote {args.out}: {len(data['cli']['commands'])} commands, "
          f"{sum(len(g['items']) for g in data['installer']['groups'])} installer entries, "
          f"{data['env']['count']} variables, {len(data['tools']['tools'])} tools")


if __name__ == "__main__":
    main()
