---
title: Reference
description: The reference lists the query fields, stages, MCP tools, API paths, commands and settings of reNgine 3.0. Most of its pages are generated from the reNgine source.
sources:
  - shared/definitions/asset_query.py
  - stages/registry.py
  - mcp/registry.py
  - api/app/main.py
  - deploy/rengine
  - install.sh
  - .env.example
revised: 2026-10-03
---

The step-by-step guides are in [Pentesters](../pentesters/index.md), [Developers](../developers/index.md) and [Agents](../agents/index.md).

## Generated pages

These pages are built from snapshots, which are data files taken from the reNgine source. Each page says at the top which snapshot it uses and which script writes it. The commands in `data/README.md` of the documentation repository refresh the snapshots.

| Page | Contents | Count |
|---|---|---|
| [Query language](query/index.md) | The grammar, operators, limits and error messages | {{ counts.query_dimensions }} dimensions |
| [Web assets](query/web-assets.md), [Endpoints](query/endpoints.md), [Services](query/services.md), [IP addresses](query/ips.md), [Vulnerabilities](query/vulnerabilities.md), [Software](query/software.md), [Secrets](query/secrets.md) | The fields, flags, group keys, sort keys, columns and examples of each dimension | {{ counts.query_fields }} fields, {{ counts.query_flags }} flags |
| [Stages](stages/index.md) | What each stage does, its options and defaults, and its tools. Whether it sends traffic and what it does at passive intensity. | {{ counts.stages }} stages in {{ counts.steps }} steps |
| [Default scan engine](default-engine.md) | What the built-in engine runs on each type of target, and its YAML | |
| [MCP tools](mcp-tools.md) | The capability, reach, parameters and return shape of each tool | {{ counts.mcp_tools }} tools |
| [HTTP API paths](http-api.md) | The API paths by tag, with the access each requires | {{ counts.api_paths }} paths, {{ counts.api_operations }} operations |
| [Remote control commands](remote-control-commands.md) | The Telegram commands, their arguments and whether each asks for the authenticator code | {{ counts.chat_commands }} commands |
| [Keyboard shortcuts](keyboard-shortcuts.md) | The shortcuts of each page of the interface | |
| [rengine CLI](cli.md) | The commands that manage an installed instance from the shell | {{ counts.cli_commands }} commands |
| [Installer flags](installer.md) | The flags that replace the guided questions of the installer | {{ counts.installer_flags }} flags |
| [Configuration variables](configuration.md) | The settings in `.env`, including the variables an install adds | {{ counts.env_variables }} variables |
| [Pinned tool versions](tool-versions.md) | The version of each scanning tool, runtime and base image | {{ counts.pinned_tools }} tools |

## Other pages

These pages are written by hand:

| Page | Contents |
|---|---|
| [Glossary](glossary.md) | The meaning of each reNgine term |
| [Release notes 3.0.0](release-notes.md) | What reNgine 3.0.0 contains |
| [About the project](about.md) | The licence, the source, the support channels and the contribution guide |
