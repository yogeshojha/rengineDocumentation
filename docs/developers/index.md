---
title: Developers
description: The Developers section describes how reNgine works inside, its HTTP API, and how to add stages, tools and connectors. It also has the development setup and the checks a change has to pass.
sources:
  - README.md
  - dev-README.md
  - docker-compose.yml
  - api/app/main.py
revised: 2026-11-09
---
All of reNgine is in one repository. The repository builds three images: a FastAPI api, a Celery worker and a SvelteKit frontend. Shared Python packages contain the models, the scan stages, the MCP server and the connectors. Docker Compose runs everything together. The HTTP API is at `/api/v1` on the same address as the interface, and the interface uses it too.

Starting pages:

- [How reNgine works](architecture.md) describes how a scan runs from launch to results.
- Scripts that read results start with [the HTTP API](api/index.md) and [signing in](api/authentication.md).
- The pages under Extend below describe how to add a stage, a tool wrapper, a connector or another plug-in.
- Work on reNgine itself starts with [set up a development environment](development-environment.md).
- The [Agents](../agents/index.md) section describes how to connect an AI agent over MCP. [Connect your agent](../agents/mcp/connect.md) explains the key, the client configurations and what an agent is allowed to do.

{{ section_index }}
