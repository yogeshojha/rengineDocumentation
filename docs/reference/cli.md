---
title: rengine CLI
description: "The `rengine` command manages a reNgine install on its server. It starts, stops, updates, backs up and restores reNgine, checks its health, prints its logs and resets a password. This page lists all 15 commands and what each one runs."
sources:
  - deploy/rengine
  - scripts/backup.sh
revised: 2026-12-06
generated: scripts/gen_ops.py
layout: reference
---

A script writes this page from the reNgine 3.0 source code. The script is `scripts/gen_ops.py` and it reads `data/repo.json`. To change the page, edit the script or refresh the data. Do not edit the page by hand.
{ .rn-gen }

The installer puts the command in `bin/rengine` inside the install directory. It also adds a link to it in `/usr/local/bin` or `~/.local/bin`. The command runs Docker Compose in the install directory, and it needs the `.env` file that the installer wrote. `rengine tls check` runs without `.env`. If root owns the install directory, run the command with `sudo`. When a command fails, it prints `error: <message>` and exits with status 1.

Run `rengine` with no command, or `rengine help`, to print this summary:

```text
Usage: rengine <command>

  start          start the stack
  stop           stop the stack
  restart        stop and start the stack
  status         services and API health
  logs [svc]     follow logs, all services or one
  scale <n>      run n scan worker containers
  update [tag]   move to a release, the latest when no tag is given
                 --no-backup skips the database snapshot taken first
  backup         write a backup archive to ./backups
  restore <f>    replace this instance's data with an archive
  reset-password <user>
                 set a new password and sign the user out everywhere
                 --remove-2fa removes two-factor authentication
  tls show       certificate mode, subject, names and days left
  tls set <cert> <key>
                 replace the own certificate and restart caddy alone
  tls check <cert> <key> [host]
                 check a certificate and key without installing them
  uninstall      remove containers and data volumes
  version        installed release
```

## Commands

This table lists each command. Each command links to its section.

| Command | What it does |
|---|---|
| [`rengine start`](#start) | Start the stack. |
| [`rengine stop`](#stop) | Stop the stack. |
| [`rengine restart`](#restart) | Stop and start the stack. |
| [`rengine status`](#status) | Services and API health. |
| [`rengine logs [svc]`](#logs) | Follow logs, all services or one. |
| [`rengine scale <n>`](#scale) | Run n scan worker containers. |
| [`rengine update [tag]`](#update) | Move to a release, the latest when no tag is given. `--no-backup`: skips the database snapshot taken first. |
| [`rengine backup`](#backup) | Write a backup archive to ./backups. |
| [`rengine restore <f>`](#restore) | Replace this instance's data with an archive. |
| [`rengine reset-password <user>`](#reset-password) | Set a new password and sign the user out everywhere. `--remove-2fa`: removes two-factor authentication. |
| [`rengine tls show`](#tls-show) | Certificate mode, subject, names and days left. |
| [`rengine tls set <cert> <key>`](#tls-set) | Replace the own certificate and restart caddy alone. |
| [`rengine tls check <cert> <key> [host]`](#tls-check) | Check a certificate and key without installing them. |
| [`rengine uninstall`](#uninstall) | Remove containers and data volumes. |
| [`rengine version`](#version) | Installed release. |

## start { #start }

```bash
rengine start
```

Start the stack.

Runs
:   `docker compose up -d`

## stop { #stop }

```bash
rengine stop
```

Stop the stack.

Runs
:   `docker compose down`. It removes the containers and the network, and it keeps the volumes.

## restart { #restart }

```bash
rengine restart
```

Stop and start the stack.

Runs
:   `docker compose down`, then `docker compose up -d`

## status { #status }

```bash
rengine status
```

Services and API health.

Runs
:   `docker compose ps`, then a request to `<PUBLIC_ORIGIN>/api/v1/health/health`. On an install with its own certificate, it also reads the certificate in `tls/`

What it prints
:   `API answering at <origin>`, or `The API did not respond. Check that the api service is running.` With its own certificate, also `Certificate expires in <n> days.`, or `Certificate expired on <date>.` followed by `Replace it with: rengine tls set <cert> <key>`, or `The certificate in <dir>/tls was not read.`

Guide
:   [Troubleshooting](../pentesters/troubleshooting.md)

## logs { #logs }

```bash
rengine logs [svc]
```

Follow logs, all services or one.

Runs
:   `docker compose logs -f --tail 200`, for every service or only for the services you name.

Guide
:   [Troubleshooting](../pentesters/troubleshooting.md)

## scale { #scale }

```bash
rengine scale <n>
```

Run n scan worker containers.

Runs
:   Writes `WORKER_SCANS_REPLICAS=<n>` to `.env`, then `docker compose up -d worker-scans`

What it prints
:   `error: usage: rengine scale <n>`

Guide
:   [Troubleshooting](../pentesters/troubleshooting.md)

## update { #update }

```bash
rengine update [tag]
```

Move to a release, the latest when no tag is given.

Runs
:   Downloads the release and pulls its images. Saves a database snapshot. Stops the services that hold a database connection. Replaces the compose file, the CLI and the backup script. Starts the stack.

`--no-backup`
:   Skips the database snapshot taken first.

What it prints
:   `Already on <tag>.`, `Updated to <tag>.`, `Running scans: <n>. Stages in flight run again after the update.`

Guide
:   [Update and roll back](../pentesters/update.md)

## backup { #backup }

```bash
rengine backup
```

Write a backup archive to ./backups.

Runs
:   `scripts/backup.sh dump`, into `./backups` or the directory given.

Guide
:   [Back up and restore](../pentesters/backup.md)

## restore { #restore }

```bash
rengine restore <f>
```

Replace this instance's data with an archive.

Runs
:   `scripts/backup.sh restore <archive>`

What it prints
:   `error: usage: rengine restore <archive>`

Guide
:   [Back up and restore](../pentesters/backup.md)

## reset-password { #reset-password }

```bash
rengine reset-password <user>
```

Set a new password and sign the user out everywhere.

Runs
:   `docker compose exec api /app/.venv/bin/python -m app.reset_password`. It asks for the new password inside the api container, or reads it from stdin. The api service must be running.

`--remove-2fa`
:   Removes two-factor authentication.

What it prints
:   `Password reset for <user>.`, `Sessions signed out.`, `Two-factor authentication removed.`, `No user named <user>.`, `error: the api service is not running. Start it with: rengine start`

Guide
:   [Reset a password from the server](../pentesters/users.md#reset-password)

## tls show { #tls-show }

```bash
rengine tls show
```

Certificate mode, subject, names and days left.

Runs
:   Prints the mode from `TLS_MODE` in `.env`. With its own certificate, it also prints the subject, the issuer, the names, the expiry date and the days left of the certificate in `tls/`

What it prints
:   `warning: the certificate does not name <host>.`, `warning: the caddy container cannot read <dir>/tls/key.pem. Run rengine tls set again.`

Guide
:   [Own certificate](../pentesters/install.md#own-certificate)

## tls set { #tls-set }

```bash
rengine tls set <cert> <key>
```

Replace the own certificate and restart caddy alone.

Runs
:   Checks the certificate and the key, copies them into `tls/` and recreates the `caddy` container alone. When Caddy does not start with the new pair, it puts the previous pair back.

What it prints
:   `Certificate replaced. Caddy restarted.`, `Certificate replaced. It is served from the next start.`, `error: caddy did not load the certificate. The previous certificate is restored. Check the logs: rengine logs caddy`, `error: this install does not serve its own certificate. Run install.sh and choose Reconfigure to change the mode.`

Guide
:   [Replace the certificate](../pentesters/install.md#replace-the-certificate)

## tls check { #tls-check }

```bash
rengine tls check <cert> <key> [host]
```

Check a certificate and key without installing them.

Runs
:   Runs the openssl checks of `tls set` and the host check. It does not have Caddy load the pair and copies nothing. It runs without an install. The host defaults to the host of `PUBLIC_ORIGIN`

What it prints
:   `Certificate valid for <n> days.`, `warning: the certificate does not name <host> in its subject alternative names.`

Guide
:   [Own certificate](../pentesters/install.md#own-certificate)

## uninstall { #uninstall }

```bash
rengine uninstall
```

Remove containers and data volumes.

Runs
:   Asks for confirmation, then `docker compose down --volumes --remove-orphans` and removes the `rengine` link.

What it prints
:   `Containers and data volumes are removed. Backups, .env and tls/ stay in <dir>.`

Guide
:   [Uninstall reNgine](../pentesters/uninstall.md)

## version { #version }

```bash
rengine version
```

Installed release.

Runs
:   Prints `RENGINE_TAG` from `.env`

