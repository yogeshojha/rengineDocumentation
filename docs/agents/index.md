---
title: Agents
description: The Agents section documents the reNgine MCP server, the keys for AI agents, the agent files for the repository and the plain-text copies of these docs.
sources:
  - mcp/README.md
  - mcp/capabilities.py
  - frontend/src/routes/(app)/agents/+page.svelte
revised: 2026-11-08
---

An AI agent, such as Claude or Cursor, connects to reNgine through the MCP (Model Context Protocol) server. A connected agent reads targets and scan results. It plans and starts scans when its key allows it.

The agent needs a key, and an administrator creates that key on the **Agents** page. The key sets [how much the agent can do](mcp/capabilities.md). Launch is the capability that sends traffic. It is off for the whole instance until an administrator allows it.

Start with [Connect your agent](mcp/connect.md). For a coding agent that works in the reNgine repository, see the [agent files](files/agents-md.md).

{{ section_index }}
