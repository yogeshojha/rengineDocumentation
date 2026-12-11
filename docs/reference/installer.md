---
title: Installer flags
description: "`install.sh` is the script that installs reNgine. This page lists its 19 flags and the one environment variable the installer reads."
sources:
  - install.sh
  - README.md
revised: 2026-12-07
generated: scripts/gen_ops.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_ops.py` and it reads `data/repo.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

Without flags, the installer asks for each setting. With a reachability flag, it runs without asking, for example from a provisioning script. [Install reNgine](../pentesters/install.md) is the step-by-step guide.

Run `install.sh --help` to print this summary:

```text
Usage: install.sh [options]

Run without flags for the guided setup.

Reachability, one of
  --domain <name>       public domain, HTTPS certificate from Let's Encrypt
  --ip [address]        server address, self-signed certificate
  --local               this machine only, no TLS

Own certificate, with --domain or --ip naming the host
  --tls-cert <file>     PEM certificate followed by its chain
  --tls-key <file>      PEM private key without a passphrase

Options
  --ui-port <port>      published UI port, fixed at 443 for Let's Encrypt
  --api-port <port>     publish the API over plain HTTP on 127.0.0.1
  --no-api-port         stop publishing the API port
  --admin-user <name>   first administrator, default rengine
  --admin-email <mail>
  --admin-password-stdin
                        read the administrator password from stdin
  --acme-email <mail>   Let's Encrypt account email
  --dir <path>          install directory
  --tag <tag>           release to install, default the latest
  --image <prefix>      image repository prefix, default yogeshojha/rengine
                        ghcr.io/yogeshojha/rengine holds the same images
  --build               build images from this checkout instead of pulling
  --no-start            write the configuration and stop
  --no-backup           skip the database snapshot taken before an upgrade
  --force               skip the memory, disk and port checks

Environment
  RENGINE_ADMIN_PASSWORD  administrator password, default a generated one
```

The installer checks the host first. It stops if the host has less than 4 GB of memory or 10 GB of free disk. The recommended size is 8 GB of memory and 25 GB of disk. With `--build`, it also stops if memory and swap together come to less than 8 GB. `--force` skips these checks.

## Reachability

Reachability is where the reNgine instance is served. It can be a public domain, the address of the server, or only the server itself. The installer takes one of these flags.

| Flag | What it does |
|---|---|
| `--domain <name>` | Public domain, HTTPS certificate from Let's Encrypt. |
| `--ip [address]` | Server address, self-signed certificate. |
| `--local` | This machine only, no TLS. |

## Own certificate

Pass the two flags together, with `--domain` or `--ip` for the host. See [Own certificate](../pentesters/install.md#own-certificate).

| Flag | What it does |
|---|---|
| `--tls-cert <file>` | PEM certificate followed by its chain. |
| `--tls-key <file>` | PEM private key without a passphrase. |

## Options

These flags set the ports, the first administrator, the install directory, the release and the other details of an install.

| Flag | What it does |
|---|---|
| `--ui-port <port>` | Published UI port, fixed at `443` for Let's Encrypt. |
| `--api-port <port>` | Publish the API over plain HTTP on `127.0.0.1`. |
| `--no-api-port` | Stop publishing the API port. |
| `--admin-user <name>` | First administrator, default rengine. |
| `--admin-email <mail>` | Email of the first administrator. |
| `--admin-password-stdin` | Read the administrator password from stdin. |
| `--acme-email <mail>` | Let's Encrypt account email. |
| `--dir <path>` | Install directory. Default `/opt/rengine` as root, `$HOME/rengine` otherwise. |
| `--tag <tag>` | Release to install, default the latest. |
| `--image <prefix>` | Image repository prefix, default `yogeshojha/rengine`. `ghcr.io/yogeshojha/rengine` holds the same images. |
| `--build` | Build images from this checkout instead of pulling. |
| `--no-start` | Write the configuration and stop. |
| `--no-backup` | Skip the database snapshot taken before an upgrade. |
| `--force` | Skip the memory, disk and port checks. |

## Environment

The installer also reads this from the environment.

| Variable | What it does |
|---|---|
| `RENGINE_ADMIN_PASSWORD` | Administrator password, default a generated one. |

