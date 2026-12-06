---
title: About the project
description: The licence, source code, releases, support channels and contribution guide of reNgine.
sources:
  - README.md
  - LICENSE
  - CHANGELOG.md
  - .github/CONTRIBUTING.md
  - .github/CODE_OF_CONDUCT.md
  - .github/SECURITY.md
  - .github/FUNDING.yml
  - .github/ISSUE_TEMPLATE/
  - .github/workflows/build.yml
revised: 2026-11-09
---

reNgine is written by [Yogesh Ojha](https://github.com/yogeshojha) and built on GitHub together with its contributors. The work has been public since May 2020. Release 3.0 is a rewrite, and [Release notes 3.0.0](release-notes.md) lists what it contains.

## Licence

reNgine uses the GNU General Public License, version 3. The full text is in [`LICENSE`](https://github.com/yogeshojha/rengine/blob/master/LICENSE). The scanning tools inside the images are separate projects with their own licences. [Pinned tool versions](tool-versions.md) lists them.

## Source and releases

| Item | Where |
|---|---|
| Source | [github.com/yogeshojha/rengine](https://github.com/yogeshojha/rengine), default branch `master` |
| Releases | [Releases](https://github.com/yogeshojha/rengine/releases), tagged `v<version>`. Each release has `install.sh` attached. |
| Changelog | [`CHANGELOG.md`](https://github.com/yogeshojha/rengine/blob/master/CHANGELOG.md), with one section per release |
| Images | `yogeshojha/rengine-api`, `-worker` and `-frontend` on Docker Hub and under `ghcr.io/yogeshojha/`, for amd64 and arm64 |
| Docs | [github.com/yogeshojha/rengineDocumentation](https://github.com/yogeshojha/rengineDocumentation). Every page links to its source at the bottom. |

Each tag runs the tests, builds the images and drafts the release. `rengine update` moves an instance to the latest release or to a chosen one. See [Update and roll back](../pentesters/update.md).

## Help and bug reports

| For | Go to |
|---|---|
| Questions | The [community Discord](https://discord.gg/azv6fzhNCE). The community maintains it, and there is no guaranteed response time. Do not use the issue tracker for questions. |
| Bugs | Open a GitHub issue with the **Bug** form. Include the details that **About reNgine** copies. See [Report an issue](../pentesters/troubleshooting.md#report-an-issue). |
| Feature requests | Open a GitHub issue with the **Feature request** form. |
| Security vulnerabilities | Use GitHub's private reporting. Never open a public issue. See [Report a vulnerability](../developers/security-reporting.md). |

## Contributing

Code, documentation, bug reports and feature proposals go through issues and pull requests against `master`. [`CONTRIBUTING.md`](https://github.com/yogeshojha/rengine/blob/master/.github/CONTRIBUTING.md) has the steps. Discussion is in the [development channel](https://discord.gg/JuhHdHTtwd) on Discord. The [Contributor Covenant](https://github.com/yogeshojha/rengine/blob/master/.github/CODE_OF_CONDUCT.md) has the rules. Before you open a pull request, [set up a development environment](../developers/development-environment.md) and run `make lint` and `make test`, as [Tests and CI](../developers/tests-and-ci.md#before-a-pull-request) describes.

The sponsor link is in [`FUNDING.yml`](https://github.com/yogeshojha/rengine/blob/master/.github/FUNDING.yml).

## Talks

reNgine has been presented at these events:

- Black Hat Arsenal [Europe 2020](https://www.youtube.com/watch?v=A1oNOIc0h5A), [USA 2021](https://www.youtube.com/watch?v=7uvP6MaQOX0), USA 2022 and Asia 2023
- DEF CON 29 Demo Labs and [HITB Armory](https://cyberweek.ae/2021/hitb-armory/) in 2021
- Open Source Summit 2022

## Where to go next

- [Install reNgine](../pentesters/install.md): the installer for the latest release.
- [Release notes 3.0.0](release-notes.md): the contents of the current release.
