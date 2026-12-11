# CLAUDE.md

> CLAUDE.md is the file that Claude Code loads when a session starts in a reNgine checkout. It imports AGENTS.md and adds notes for Claude Code. It goes next to AGENTS.md.

Applies to reNgine 3.0.0. Sources: `.gitignore`, `Makefile`, `mcp/clients.py`. Revised 2026-11-09.

Claude Code reads `AGENTS.md` directly only when there is no `CLAUDE.md`. The first line of `CLAUDE.md` imports `AGENTS.md`. The rest of the file has notes for Claude Code only. They say how to run commands without a terminal, how to connect to an instance over MCP, and where the [`rengine` skill](https://rengine.wiki/agents/files/skill.md) is.

## Location

| Item | Value |
|---|---|
| File name | `CLAUDE.md` |
| Location | The root of a reNgine checkout, next to [AGENTS.md](https://rengine.wiki/agents/files/agents-md.md) |
| Version control | Git does not track it. The repository's `.gitignore` lists `CLAUDE.md`. |
| First line | `@AGENTS.md`. Claude Code imports the file next to it. |

An `@path` line is an import. When a session starts, Claude Code replaces the line with the content of that file. Claude Code looks for a relative path from the folder of the file that has the import. An imported file can import other files, up to four levels deep. Claude Code does not import a path that is inside a code span or a code block.

## Files Claude Code reads

| Files at the checkout root | Claude Code reads |
|---|---|
| `AGENTS.md` only | `AGENTS.md`, from Claude Code 2.1.277 |
| `AGENTS.md` and this `CLAUDE.md` | `CLAUDE.md`, with the content of `AGENTS.md` added once by the import |
| `AGENTS.md` and a `CLAUDE.md` without the import | `CLAUDE.md` only |

If the checkout already has a `CLAUDE.md`, keep it and add the line `@AGENTS.md` at the top of it. Do not use this file. `/context` lists the files a session loaded under **Memory files**.

## Install

1. Download <https://rengine.wiki/agent-files/CLAUDE.md>, or copy the file with the copy button on the block below.
2. Save it as `CLAUDE.md` at the root of your checkout, next to `AGENTS.md`.
3. Start a Claude Code session in the checkout. Run `/context` to check which files the session loaded.

Connecting the session to a running instance needs a key. See [Connect your agent](https://rengine.wiki/agents/mcp/connect.md).

## The file

The whole file follows.

````markdown
@AGENTS.md

## Claude Code

These notes add to AGENTS.md for Claude Code sessions in this repository.

- Your Bash tool runs commands without a terminal. Pass `-T` to `docker compose exec`.
- `make db-reset` reads a confirmation from the terminal and stops without one, so it does not run from your Bash tool. It runs from a terminal only: ask the user to run it.
- To query a running instance from your session, add its MCP server with the key from **Connect an agent** on the **Agents** page:

  ```bash
  claude mcp add --transport http rengine <interface origin>/api/v1/mcp --header "Authorization: Bearer <key>"
  ```

- To operate an instance over MCP, use the `rengine` skill. It holds the rules for counts, coverage and launches: https://rengine.wiki/agents/files/skill/
````

## Where to go next

- [Connect your agent](https://rengine.wiki/agents/mcp/connect.md): the key that the `claude mcp add` command needs.
