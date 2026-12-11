# Reference

> The reference lists the query fields, stages, MCP tools, API paths, commands and settings of reNgine 3.0. Most of its pages are generated from the reNgine source.

Applies to reNgine 3.0.0. Sources: `shared/definitions/asset_query.py`, `stages/registry.py`, `mcp/registry.py`, `api/app/main.py`, `deploy/rengine`, `install.sh`, `.env.example`. Revised 2026-10-03.

The step-by-step guides are in [Pentesters](https://rengine.wiki/pentesters.md), [Developers](https://rengine.wiki/developers.md) and [Agents](https://rengine.wiki/agents.md).

## Generated pages

These pages are built from snapshots, which are data files taken from the reNgine source. Each page says at the top which snapshot it uses and which script writes it. The commands in `data/README.md` of the documentation repository refresh the snapshots.

| Page | Contents | Count |
|---|---|---|
| [Query language](https://rengine.wiki/reference/query.md) | The grammar, operators, limits and error messages | 7 dimensions |
| [Web assets](https://rengine.wiki/reference/query/web-assets.md), [Endpoints](https://rengine.wiki/reference/query/endpoints.md), [Services](https://rengine.wiki/reference/query/services.md), [IP addresses](https://rengine.wiki/reference/query/ips.md), [Vulnerabilities](https://rengine.wiki/reference/query/vulnerabilities.md), [Software](https://rengine.wiki/reference/query/software.md), [Secrets](https://rengine.wiki/reference/query/secrets.md) | The fields, flags, group keys, sort keys, columns and examples of each dimension | 181 fields, 104 flags |
| [Stages](https://rengine.wiki/reference/stages.md) | What each stage does, its options and defaults, and its tools. Whether it sends traffic and what it does at passive intensity. | 32 stages in 8 steps |
| [Default scan engine](https://rengine.wiki/reference/default-engine.md) | What the built-in engine runs on each type of target, and its YAML | |
| [MCP tools](https://rengine.wiki/reference/mcp-tools.md) | The capability, reach, parameters and return shape of each tool | 26 tools |
| [HTTP API paths](https://rengine.wiki/reference/http-api.md) | The API paths by tag, with the access each requires | 413 paths, 481 operations |
| [Remote control commands](https://rengine.wiki/reference/remote-control-commands.md) | The Telegram commands, their arguments and whether each asks for the authenticator code | 24 commands |
| [Keyboard shortcuts](https://rengine.wiki/reference/keyboard-shortcuts.md) | The shortcuts of each page of the interface | |
| [rengine CLI](https://rengine.wiki/reference/cli.md) | The commands that manage an installed instance from the shell | 15 commands |
| [Installer flags](https://rengine.wiki/reference/installer.md) | The flags that replace the guided questions of the installer | 19 flags |
| [Configuration variables](https://rengine.wiki/reference/configuration.md) | The settings in `.env`, including the variables an install adds | 59 variables |
| [Pinned tool versions](https://rengine.wiki/reference/tool-versions.md) | The version of each scanning tool, runtime and base image | 20 tools |

## Other pages

These pages are written by hand:

| Page | Contents |
|---|---|
| [Glossary](https://rengine.wiki/reference/glossary.md) | The meaning of each reNgine term |
| [Release notes 3.0.0](https://rengine.wiki/reference/release-notes.md) | What reNgine 3.0.0 contains |
| [About the project](https://rengine.wiki/reference/about.md) | The licence, the source, the support channels and the contribution guide |
