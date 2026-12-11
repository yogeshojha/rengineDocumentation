# Agents

> The Agents section documents the reNgine MCP server, the keys for AI agents, the agent files for the repository and the plain-text copies of these docs.

Applies to reNgine 3.0.0. Sources: `mcp/README.md`, `mcp/capabilities.py`, `frontend/src/routes/(app)/agents/+page.svelte`. Revised 2026-11-08.

An AI agent, such as Claude or Cursor, connects to reNgine through the MCP (Model Context Protocol) server. A connected agent reads targets and scan results. It plans and starts scans when its key allows it.

The agent needs a key, and an administrator creates that key on the **Agents** page. The key sets [how much the agent can do](https://rengine.wiki/agents/mcp/capabilities.md). Launch is the capability that sends traffic. It is off for the whole instance until an administrator allows it.

Start with [Connect your agent](https://rengine.wiki/agents/mcp/connect.md). For a coding agent that works in the reNgine repository, see the [agent files](https://rengine.wiki/agents/files/agents-md.md).

## MCP server

| Page | Covers |
|---|---|
| [Connect your agent](https://rengine.wiki/agents/mcp/connect.md) | An agent connects to the reNgine MCP server with a key from the **Agents** page. reNgine writes the configuration for Claude Code, Claude Desktop, Cursor, VS Code and other MCP clients. |
| [Control what an agent can do](https://rengine.wiki/agents/mcp/capabilities.md) | A key sets what an agent can read and change in reNgine, which projects it can use and when it expires. Administrators create, edit and turn off keys on the **Agents** page. |
| [Tools](https://rengine.wiki/agents/mcp/tools.md) | The reNgine MCP server has 26 tools that an AI agent can call. This page lists them by the capability a key needs. |
| [Server instructions](https://rengine.wiki/agents/mcp/server-instructions.md) | reNgine sends a short text to every MCP client that connects. The text explains how to use the tools. This page shows that text and lists the protocol details of the server. |
| [Limits and errors](https://rengine.wiki/agents/mcp/limits.md) | The MCP server returns every tool result in one form and limits rows, queries and requests. This page lists the result fields, the limits and the errors. |
| [Secrets in agent answers](https://rengine.wiki/agents/mcp/secrets.md) | reNgine does not return secret values to agents over MCP, in Telegram or in Ask. An agent gets the count, kind and location of the secrets, and the server masks credentials in every other answer. |
| [Triage a target](https://rengine.wiki/agents/mcp/recipe-triage.md) | Five MCP calls check what a scan covered, list the findings to review, explain one finding and save a review decision. The calls send no traffic to the target. |
| [Track what changed](https://rengine.wiki/agents/mcp/recipe-changes.md) | what_changed reports new rows across a project, compare_runs compares two runs of one target, and query_assets with is:new lists the new rows of one run. |
| [Plan and launch a scan](https://rengine.wiki/agents/mcp/recipe-launch.md) | plan_scan lists the stages a scan would run and sends no traffic. start_scan starts the scan and sends traffic, so an administrator has to allow the launch capability first. |

## Agent files

| Page | Covers |
|---|---|
| [AGENTS.md](https://rengine.wiki/agents/files/agents-md.md) | AGENTS.md is a file of instructions for coding agents that work on the reNgine repository. It lists the layout, the commands, the checks and the conventions. It goes at the root of a reNgine checkout. |
| [CLAUDE.md](https://rengine.wiki/agents/files/claude-md.md) | CLAUDE.md is the file that Claude Code loads when a session starts in a reNgine checkout. It imports AGENTS.md and adds notes for Claude Code. It goes next to AGENTS.md. |
| [Claude Code skill](https://rengine.wiki/agents/files/skill.md) | The rengine skill is a file of instructions for Claude Code. It states which MCP tool to call first, how to read counts and coverage, and when to ask before a scan starts. |

## Machine-readable docs

| Page | Covers |
|---|---|
| [Give these docs to your agent](https://rengine.wiki/agents/machine-readable.md) | Every page of this site is also published as plain Markdown. `/llms.txt` is the index of all pages and `/llms-full.txt` has every page in one file. |
