---
title: Pinned tool versions
description: "This page lists the exact version of every scanning tool, runtime and base image in reNgine 3.0.0."
sources:
  - worker/Dockerfile
  - api/Dockerfile
  - frontend/Dockerfile
  - frontend/Dockerfile.dev
  - docker-compose.prod.yml
revised: 2026-12-07
generated: scripts/gen_ops.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_ops.py` and it reads `data/repo.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

A pinned version is fixed in a file and does not change from one build to the next. reNgine pins each version in a Dockerfile or in the compose file. Every install of 3.0.0 runs the same scanning tools.

## Scanning tools

These are the scanning tools in the worker image. Each one is built or installed at the version in this table.

| Tool | Version | Source | Pinned in |
|---|---|---|---|
| `dnsx` | `v1.3.1` | `github.com/projectdiscovery/dnsx/cmd/dnsx` | worker/Dockerfile |
| `subfinder` | `v2.16.0` | `github.com/projectdiscovery/subfinder/v2/cmd/subfinder` | worker/Dockerfile |
| `tlsx` | `v1.4.0` | `github.com/projectdiscovery/tlsx/cmd/tlsx` | worker/Dockerfile |
| `alterx` | `v0.1.0` | `github.com/projectdiscovery/alterx/cmd/alterx` | worker/Dockerfile |
| `assetfinder` | `v0.1.1` | `github.com/tomnomnom/assetfinder` | worker/Dockerfile |
| `github-subdomains` | `v1.2.2` | `github.com/gwen001/github-subdomains` | worker/Dockerfile |
| `amass` | `v4.2.0` | `github.com/owasp-amass/amass/v4/...` | worker/Dockerfile |
| `naabu` | `v2.6.1` | `github.com/projectdiscovery/naabu/v2/cmd/naabu` | worker/Dockerfile |
| `httpx` | `v1.12.0` | `github.com/projectdiscovery/httpx/cmd/httpx` | worker/Dockerfile |
| `cdncheck` | `v1.3.0` | `github.com/projectdiscovery/cdncheck/cmd/cdncheck` | worker/Dockerfile |
| `ffuf` | `v2.3.0` | `github.com/ffuf/ffuf/v2` | worker/Dockerfile |
| `katana` | `v1.7.0` | `github.com/projectdiscovery/katana/cmd/katana` | worker/Dockerfile |
| `urlfinder` | `v0.0.3` | `github.com/projectdiscovery/urlfinder/cmd/urlfinder` | worker/Dockerfile |
| `nuclei` | `v3.11.1` | `github.com/projectdiscovery/nuclei/v3/cmd/nuclei` | worker/Dockerfile |
| `certspotter` | `v0.24.2` | `software.sslmate.com/src/certspotter/cmd/certspotter` | worker/Dockerfile |
| `dalfox` | `v3.2.2` | release binary | worker/Dockerfile |
| `julius` | `v1.4.19` | release binary | worker/Dockerfile |
| `wafw00f` | `2.4.2` | PyPI | worker/Dockerfile |

## Build toolchain

The images use these tools when they are built. Go builds the scanning tools in the worker image. uv installs the Python packages of the api and worker images.

| Tool | Version | Pinned in |
|---|---|---|
| Go toolchain | `1.25.7` | worker/Dockerfile |
| uv | `0.12.13` | api/Dockerfile, worker/Dockerfile |

## System packages

The worker image also installs these packages from the Debian archive of its base image. These packages are not pinned. An image gets the version that is in the archive when it is built. The packages are `chromium`, `libpcap0.8t64`, `libpango-1.0-0`, `libpangoft2-1.0-0`, `libharfbuzz-subset0`, `fontconfig`.

## Base images

This table lists the images that each reNgine image is built on, and the images that the compose file runs directly.

| Image | File | Stage |
|---|---|---|
| `python:3.13-slim` | api/Dockerfile | base |
| `node:22.23-slim` | frontend/Dockerfile | build |
| `node:22.23-slim` | frontend/Dockerfile | production |
| `python:3.13-slim` | worker/Dockerfile | base |
| `caddy:2.11-alpine` | docker-compose.prod.yml |  |
| `postgres:16.15-alpine` | docker-compose.prod.yml |  |
| `redis:8.10-alpine` | docker-compose.prod.yml |  |

`frontend/Dockerfile.dev` builds an image of the development stack on `node:22-slim`. An install does not use it, and that base image is not pinned.

