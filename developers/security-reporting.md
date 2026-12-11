# Report a vulnerability

> Security vulnerabilities in reNgine are reported in private through GitHub's private vulnerability reporting on the yogeshojha/rengine repository.

Applies to reNgine 3.0.0. Sources: `.github/SECURITY.md`, `README.md`. Revised 2026-12-06.

Reports usually get an answer within 72 hours, and a confirmed vulnerability gets a CVE ID. [Security model](https://rengine.wiki/pentesters/security-model.md) describes how an installed instance protects itself.

## Report a vulnerability

1. Do not write about the vulnerability in a GitHub issue, a forum or any other public place before the fix is released. A bug that is not a vulnerability goes in a public GitHub issue, as described in [Troubleshooting](https://rengine.wiki/pentesters/troubleshooting.md#report-an-issue).
2. Select **Report a vulnerability** on the repository's [Security tab](https://github.com/yogeshojha/rengine/security).
3. Describe the vulnerability. Include:
    - the steps to reproduce it
    - what an attacker could do with it
    - a fix or a way to reduce the risk, if you know one

## After the report

The fix is part of a release, and [Release notes](https://rengine.wiki/reference/release-notes.md) lists each release.

| Item | Policy |
|---|---|
| First answer | Reports are usually answered within 72 hours. |
| Credit | A reporter who discloses responsibly is credited after the fix is released, or stays anonymous on request. |
| CVE | A confirmed vulnerability gets a CVE ID. |
| Supported versions | 3.0.x gets security fixes. 2.x and earlier get no fixes or security updates. |

## Policy files

The policy is in two files in the repository. [Where the code lives](https://rengine.wiki/developers/repository-layout.md) lists both.

| File | Content |
|---|---|
| `.github/SECURITY.md` | The supported versions, the reporting steps, the response time, the credit and CVE policy, and a list of past vulnerabilities by year with the people who reported them |
| `README.md` | The section Reporting Security Vulnerabilities, with the same steps |

## Where to go next

- [Troubleshooting](https://rengine.wiki/pentesters/troubleshooting.md#report-an-issue): report a bug that is not a security vulnerability.
- [Update and roll back](https://rengine.wiki/pentesters/update.md): move an instance to the release that has the fix.
