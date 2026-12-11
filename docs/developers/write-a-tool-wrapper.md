---
title: Write a tool wrapper
description: A tool wrapper is a client under tools/ that runs one external tool through CLIToolRunner. This page documents the runner, tool args and measured flags.
layout: pane
sources:
  - tools/runner/executor.py
  - tools/runner/models.py
  - tools/runner/abort.py
  - tools/runner/pacing.py
  - tools/runner/fieldmap.py
  - tools/cdncheck/client.py
  - tools/cdncheck/__init__.py
  - tools/ffuf/client.py
  - tools/ffuf/parser.py
  - tools/wafw00f/client.py
  - tools/hudsonrock/client.py
  - tools/shodan/client.py
  - tools/pyproject.toml
  - worker/Dockerfile
  - stages/cdn_check/stage.py
  - shared/definitions/tools.py
  - shared/services/orchestrator/tracking.py
  - api/app/services/scan_engine/validation.py
  - tests/pipeline/test_content_discovery.py
  - tests/pipeline/test_tool_header_flags.py
  - tests/pipeline/test_tool_args_precedence.py
  - tests/pipeline/test_tool_abort.py
  - tests/pipeline/test_tool_aliases.py
  - tests/pipeline/test_tool_proxy.py
revised: 2026-12-06
---
The wrapper is the only code that has the flags and the output format of its tool. The runner finds the binary, kills the process when the scan stops and records each command on the run. The binaries exist only in the worker image, so a wrapper is called from a [stage](write-a-stage.md) or from a queued [toolbox tool](write-a-toolbox-tool.md).

| Path | What it holds |
|---|---|
| `tools/<tool>/client.py` | The client class. It builds the arguments and runs the binary. |
| `tools/<tool>/parser.py` | One function that turns one output record into a plain `dict`, or `None` |
| `tools/<tool>/models.py`, `service.py` | Typed results and a higher-level service class, for the tools that need them (`dnsx`, `ripestat`, `whois`, `viewdns`) |
| `tools/<tool>/__init__.py` | Re-exports the client and its error |
| `tools/runner/executor.py` | `CLIToolRunner`, `merge_extra_args`, `failure_excerpt`, `tool_path` |
| `tools/runner/models.py` | `OutputFormat`, `ToolResult`, `StreamOutcome`, the `CommandRecorder` protocol |
| `tools/runner/abort.py` | `StageAbortedError` and the abort check that is connected to the running stage |
| `tools/runner/pacing.py` | `Pacer`, which spaces the start of each process at the rate of the stage, for a tool with no rate flag |
| `tools/runner/fieldmap.py` | `F` and `parse_record`, a way to declare which record key goes to which field |
| `tools/data/` | Bundled wordlists: `content.txt`, `subdomains.txt`, `vhosts.txt` |

<div class="rn-split" markdown>
<div class="rn-prose" markdown>

## Wrap a binary

The pane shows `cdncheck` as an example, from the Dockerfile to the stage that calls it. The parsing example is the `ffuf` parser.

1. Add the tool to `worker/Dockerfile` at a fixed version. There are three ways: a `go install <module>@<version>` line in the `gotools` stage, a release archive checked against a SHA-256 per architecture, or a pinned `pip install`. The build copies the binaries to `/usr/local/bin`. <span class="rn-ref" data-tab="Dockerfile">Shown in the pane</span>
2. Build `worker-default` and recreate the containers. <span class="rn-ref" data-tab="Dockerfile">Shown in the pane</span>
3. Run the tool's own help inside the worker image, and take every flag and its value format from there. Run the tool there to find its exit codes. <span class="rn-ref" data-tab="Dockerfile">Shown in the pane</span>
4. Write the client. Create `CLIToolRunner(<binary>, default_timeout=...)` in the constructor. On `ToolNotFoundError`, raise the tool's own error. Build the arguments in a method and call `run` or `stream_json`. Pass `recorder`, `tool` and `extra_args` through, on the runner or on each call. The command is then recorded in the command log of the run, and the tool args of the engine reach the tool. If the tool has two spellings for a flag, give the runner an `aliases=` map. The runner then drops a tool arg in either spelling when the client already set the flag. <span class="rn-ref" data-tab="Client">Shown in the pane</span>
5. Write the parser as one function that handles one record. It checks each type and limits the length of each string. It returns `None` for anything that is not a result. <span class="rn-ref" data-tab="Parser">Shown in the pane</span>
6. Call the client from a stage. Pass the recorder of the stage, the tool args of the engine, the proxy, the headers and the transport. Turn the tool's error into a warning and a `partial` result. <span class="rn-ref" data-tab="Stage call">Shown in the pane</span>
7. For an engine to add its own flags for the tool, add a `ToolSpec` to `SCAN_TOOLS` in `shared/definitions/tools.py`. In the same file, list the flags that tool args must not set in `DENIED_FLAGS`. <span class="rn-ref" data-tab="Stage call">Shown in the pane</span>
8. Test the parser with recorded output and with the records it must drop. <span class="rn-ref" data-tab="Test">Shown in the pane</span>

</div>
<div class="rn-pane" markdown>
<div class="rn-pane-head"><b>Tool wrapper</b><span>tools/cdncheck/</span></div>

/// tab | Dockerfile
<div class="rn-pane-label">worker/Dockerfile, gotools stage</div>

```dockerfile
RUN --mount=type=cache,target=/cache/build --mount=type=cache,target=/cache/mod \
    go install -v github.com/projectdiscovery/naabu/v2/cmd/naabu@v2.6.1 \
    && go install -v github.com/projectdiscovery/httpx/cmd/httpx@v1.12.0 \
    && go install -v github.com/projectdiscovery/cdncheck/cmd/cdncheck@v1.3.0
```

<div class="rn-pane-label">worker/Dockerfile, development stage</div>

```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium \
    ... \
    && python3 -m pip install --no-cache-dir --break-system-packages wafw00f==2.4.2

COPY --from=gotools /out/bin/ /usr/local/bin/
```

<div class="rn-pane-label">rebuild, then read the flags</div>

```bash
docker compose build worker-default
docker compose up -d
docker compose exec worker-scans cdncheck -h
```
///

/// tab | Client
<div class="rn-pane-label">tools/cdncheck/client.py</div>

```python
from tools.runner import CLIToolRunner, OutputFormat, ToolNotFoundError
from tools.runner.models import CommandRecorder

CDNCHECK_BINARY = "cdncheck"
DEFAULT_TIMEOUT = 120
CDNCHECK_ALIASES: dict[str, str] = {"-j": "-jsonl", "-o": "-output"}

class CdncheckError(Exception):
    """cdncheck is not installed or failed."""

class CdncheckClient:
    def __init__(
        self,
        *,
        recorder: CommandRecorder | None = None,
        extra_args: list[str] | None = None,
    ) -> None:
        self.recorder = recorder
        self.extra_args = extra_args or []
        try:
            self._runner = CLIToolRunner(
                CDNCHECK_BINARY,
                default_timeout=DEFAULT_TIMEOUT,
                aliases=CDNCHECK_ALIASES,
            )
        except ToolNotFoundError as e:
            raise CdncheckError(str(e)) from e

    def check(self, ips: list[str]) -> dict[str, dict]:
        if not ips:
            return {}
        result = self._runner.run(
            args=["-resp"],
            input_data=ips,
            use_stdin=True,
            use_output_file=False,
            output_format=OutputFormat.JSONL,
            json_flag="-jsonl",
            silent=True,
            silent_flag="-silent",
            recorder=self.recorder,
            tool=CDNCHECK_BINARY,
            extra_args=self.extra_args,
        )
        if not result.success and not result.json_records:
            raise CdncheckError(result.error or "cdncheck failed")
        out: dict[str, dict] = {}
        for rec in result.json_records:
            ...
        return out
```

<div class="rn-pane-label">tools/ffuf/client.py, a streaming call</div>

```python
with self._runner.stream_json(
    args=args,
    json_flag="-json",
    silent=True,
    silent_flag="-s",
    timeout=budget + _BUDGET_SLACK,
    recorder=self.recorder,
    tool=FFUF_BINARY,
    extra_args=self.extra_args,
) as stream:
    yield stream
```
///

/// tab | Parser
<div class="rn-pane-label">tools/ffuf/parser.py</div>

```python
from typing import Any

_MAX_URL = 2000

def parse_ffuf_record(record: dict[str, Any]) -> dict[str, Any] | None:
    """One ffuf NDJSON hit."""
    url = record.get("url")
    status = record.get("status")
    if not isinstance(url, str) or not url or len(url) > _MAX_URL:
        return None
    if not isinstance(status, int):
        return None
    redirect = record.get("redirectlocation") or None
    return {
        "url": url,
        "status_code": status,
        "content_length": _number(record.get("length")),
        "words": _number(record.get("words")),
        "lines": _number(record.get("lines")),
        "content_type": (record.get("content-type") or None),
        "redirect_location": redirect if isinstance(redirect, str) else None,
        "host": record.get("host") or None,
    }

def _number(value) -> int | None:
    return value if isinstance(value, int) else None
```
///

/// tab | Stage call
<div class="rn-pane-label">stages/cdn_check/stage.py</div>

```python
try:
    data = CdncheckClient(
        recorder=self.ctx.recorder,
        extra_args=self.ctx.resolved.tool_args("cdncheck"),
    ).check(ips[:_MAX_IPS])
except CdncheckError as exc:
    logger.warning("cdncheck unavailable, skipping CDN attribution")
    return StageResult(
        counts={"addresses": len(ips)},
        warnings=[str(exc)],
        partial=True,
    )
```

<div class="rn-pane-label">shared/definitions/tools.py</div>

```python
SCAN_TOOLS: tuple[ToolSpec, ...] = (
    ...
    ToolSpec(
        name="cdncheck",
        label="cdncheck",
        phase="CDN Attribution",
        example="-resp",
    ),
)

DENIED_FLAGS: dict[str, frozenset[str]] = {
    ...
    "cdncheck": frozenset({"o", "output"}),
}
```
///

/// tab | Test
<div class="rn-pane-label">tests/pipeline/test_content_discovery.py, shortened</div>

```python
import pytest

from tools.ffuf.parser import parse_ffuf_record

pytestmark = pytest.mark.pipeline

def _hit(**over) -> dict:
    return {
        "url": "https://a.example.com/admin",
        "status": 302,
        "length": 358,
        "redirectlocation": "https://a.example.com/login",
        "host": "a.example.com",
        **over,
    }

def test_a_hit_becomes_an_observation():
    parsed = parse_ffuf_record(_hit())
    assert parsed["status_code"] == 302
    assert parsed["redirect_location"] == "https://a.example.com/login"

@pytest.mark.parametrize(
    "record",
    [
        {},
        {"url": "https://a.example.com/x"},
        {"url": "https://a.example.com/x", "status": "200"},
        {"url": "x" * 3000, "status": 200},
    ],
)
def test_anything_that_is_not_a_hit_is_dropped(record: dict):
    assert parse_ffuf_record(record) is None
```
///

</div>
</div>

## CLIToolRunner

`CLIToolRunner` is the class that runs a binary for a client. `tools/` is installed into the api and worker images as the dependency-only project `rengine-tools`. The tool binaries exist only in the worker image, under `/usr/local/bin`. The constructor finds the binary once and stores the defaults for calls that do not pass their own value.

| Parameter | Default | What it does |
|---|---|---|
| `binary` | required | The name of the executable. The runner looks it up when it is created. |
| `default_timeout` | `300` | How many seconds a call can run when it passes no `timeout` |
| `recorder` | `None` | The command log that every call records to, unless the call passes its own |
| `tool` | `None` | The tool name recorded with each command, unless the call passes its own |
| `extra_args` | `None` | Engine tool args that the runner merges into every call, unless the call passes its own |
| `aliases` | `None` | Pairs of the two spellings of a flag, such as `{"-H": "-headers"}` for katana or `{"-silent": "-s"}` for ffuf. `merge_extra_args` treats both as the same flag. It also drops a tool arg that sets the input, output, JSON or silent flag of the call. It reads one leading dash and two leading dashes as the same, so `--list` and `-list` match. The clients of `httpx`, `katana`, `nuclei`, `tlsx`, `julius`, `dalfox`, `ffuf`, `naabu`, `dnsx`, `cdncheck` and `urlfinder` pass an alias map. |

## CLIToolRunner.run

`run` runs the binary once, waits for it to finish and returns a `ToolResult`. It takes these parameters.

| Parameter | Default | What it does |
|---|---|---|
| `args` | `None` | The client's own arguments |
| `input_data` | `None` | A list of lines or a string. The runner writes it to a temporary file and passes the file with `input_flag`. With `use_stdin=True`, it sends the data on stdin. |
| `input_flag` | `-l` | The flag for the input file |
| `use_stdin` | `False` | Send `input_data` on stdin |
| `use_output_file` | `True` | Pass a temporary file with `output_flag` and read the output from it. When the file is empty, the runner reads stdout. |
| `output_flag` | `-o` | The flag for the output file |
| `output_format` | `OutputFormat.PLAIN` | `PLAIN` returns `output_lines`. `JSONL` returns `json_records` and adds `json_flag`. |
| `json_flag` | `-json` | Added only with `OutputFormat.JSONL` |
| `silent`, `silent_flag` | `True`, `-silent` | Add the silent flag |
| `timeout` | the runner's `default_timeout` | How many seconds pass before the runner kills the process |
| `env` | `None` | Variables to add to the environment |
| `recorder`, `tool` | the runner's | The command log, and the tool name recorded with the command |
| `extra_args` | the runner's | Engine tool args, which `merge_extra_args` merges |
| `should_stop` | the abort check of the stage | The runner calls it every 2 seconds while the tool runs |

`stream_json` returns records while the tool is still running. It takes the same input, JSON, silent, timeout, environment, recorder and tool arguments as `run`, plus `idle_timeout` and `stderr_sink`. It yields a `StreamOutcome`. The `records` iterator of the outcome reads stdout, one JSON object per line. After the block, the outcome holds `return_code`, `timed_out`, `stopped`, `record_count` and `stderr`.

The `ToolResult` that `run` returns has these fields.

| `ToolResult` field | What it holds |
|---|---|
| `success` | Whether the exit code is 0 |
| `exit_code` | The exit code. It is `-1` on a timeout. |
| `stdout`, `stderr` | The raw output |
| `output_lines` | The lines that are not empty, for `PLAIN` |
| `json_records` | The parsed objects, for `JSONL`. The runner skips lines that are not JSON objects. |
| `duration_seconds` | How long the run took, in wall time |
| `command` | The command line |
| `error` | The failure message, or `None` |
| `timed_out` | Whether the runner killed the process at `timeout`. The runner still parses the output written before the kill. |

## Runner behaviour { #what-the-runner-does-for-you }

The runner handles the tasks in this table for every client. [Follow a scan](api/get-scan.md#commands) describes how to read the command log of a run.

| Task | What the runner does |
|---|---|
| Binary lookup | It looks in `/usr/local/bin` first, then in `PATH`, when the runner is created |
| Environment | It uses the worker's environment without `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `POSTGRES_PASSWORD`, `FLOWER_PASSWORD` and `REDIS_PASSWORD` |
| Process | It starts the process in its own session. On a timeout or a halt, it kills the whole process group. |
| Halt | When the scan is paused or cancelled, it kills the tool. `run` raises `StageAbortedError`. `stream_json` sets `stopped` on the outcome and returns. The stage runner records the halt when the stage's `run()` returns. |
| Decoding | It decodes stdout and stderr with `errors="replace"` |
| Logging | It logs the command with credentials masked |
| Command log | With a recorder, it records each command on the run with its tool name, masked command line, return code, output up to 200,000 characters, error and duration. It also sends `command_started` and `command_finished`. |

On a failure, the runner raises or returns one of these messages.

| Message | Raised or returned when |
|---|---|
| `Binary '<binary>' not found in PATH. Install it in the worker image.` | `ToolNotFoundError`, when the runner is created |
| `<binary> exited with code <n>: <excerpt>` | `ToolResult.error`, on a non-zero exit |
| `<binary> timed out after <n> seconds` | `ToolResult.error`, on a timeout |
| `<binary> stopped: the scan was halted` | Recorded on the command when the scan is halted |
| `Unexpected error running <binary>: <error>` | `ToolExecutionError`, on any other failure |

The excerpt in the exit message comes from stderr. When stderr has nothing useful, it comes from stdout, but only when stdout is at most 2,000 characters long. The runner picks the lines in this order:

1. Lines tagged `FTL` or `FATAL`.
2. Lines tagged `ERR` or `ERROR`.
3. Lines that read like errors.
4. Otherwise, the last three lines.

The runner removes banner lines and JSON lines, and cuts the excerpt at 500 characters.

## Tool args

Tool args are flags that an administrator adds for one tool in a scan engine, under [Add tool arguments](../pentesters/scan-engines.md#tool-arguments). An engine stores them per tool in `tool_options`. reNgine handles them in two steps:

1. `ResolvedScanConfig.tool_args(<tool>)` splits them as shell arguments. It returns an empty list when they contain a denied flag.
2. `merge_extra_args` then drops every flag the client already set. When the client passes an alias map such as `HTTPX_ALIASES`, it drops the flag in either spelling. It also drops the input, output, JSON and silent flags of the runner.

Tool args add flags and never set a flag a second time.

reNgine refuses tool args with one of these messages.

| Message | Cause |
|---|---|
| `'<tool>' does not take custom arguments. Tools that do: <tools>.` | The tool has no `ToolSpec` in `SCAN_TOOLS` |
| `<tool> options may not exceed 1000 characters.` | The argument string is longer than `MAX_TOOL_OPTION_LEN` |
| `<tool> options carry a masked value. Enter the value again.` | The string contains a masked value |
| `<tool> options must not contain control characters.` | The string contains a control character |
| `<tool> options are not valid shell arguments: <error>` | The string cannot be split as shell arguments |
| `<tool> does not take <flag>.` | The string contains a flag that is in `DENIED_FLAGS` |
| `Tool arguments require administrator access.` | A user who is not an administrator changes them |

## Measured flags { #measured-flags }

The table lists flag behaviour per tool. Each row was checked against the tool in the worker image. [Pinned tool versions](../reference/tool-versions.md) lists the versions. The proxy that some rows mention comes from the [scan context](../pentesters/scan-contexts.md#proxy).

| Tool | Behaviour |
|---|---|
| naabu, dnsx | `-timeout` takes a Go duration such as `3s`. It does not take milliseconds. |
| httpx, katana, nuclei, tlsx, subfinder, urlfinder | `-timeout` takes whole seconds as an integer |
| urlfinder | It has no `-t`. If you pass one, it exits with code 2. |
| urlfinder | `-timeout` applies to each archive request. The client passes 180 seconds (`REQUEST_SECONDS`). At 15 seconds, the Wayback answer for `*.vulnweb.com/*` did not arrive, and the run stored 0 URLs. `-stats` prints the table of sources only without `-silent`. The archive source reads it and names each archive with errors and no result on its coverage row. |
| amass v4 | It prints a relationship graph and does not print a list of host names. `enum -passive` does not exit early. It is not in the default tool set. |
| httpx | The stream probe is limited by idle time: `timeout=0` with `idle_timeout`. dnsx follows the same rule. |
| dnsx | It answers every `-axfr` query with an object. A transfer has `chain` entries with `all` records. No stage limits its rate. |
| tlsx | It writes its records and does not exit. A budget limits how long it runs. `-proxy` takes socks5 only, as a full URL. |
| ffuf | One process per site. In `-json` mode `input.FUZZ` is base64. The client reads the word from `url`. |
| nuclei | The client does not pass `-silent`. `-dast` loads only fuzzing templates, and without it no fuzzing templates load. An `-input-mode` other than `list` turns `-dast` on. |
| dalfox v3 | A release binary. It reads URLs on stdin with `--input-type pipe`. It exits 1 when it reports findings and 2 on an error. `--format jsonl` ends with a `findings_count` line. |
| alterx | It reads seeds on stdin. `-l <file>` answers `no input found`. |
| julius | It ignores `-f` without a positional target. Send targets on stdin with `-`. It has no proxy flag and reads `HTTPS_PROXY`. |
| naabu | `-proxy` takes socks5 only, as `host:port`, with `-proxy-auth user:pass`. `-passive` is an HTTPS call to Shodan and follows the proxy environment. |
| wafw00f | It takes headers as a file, `-H <path>`, with one `Name: Value` per line. It drops a header whose value contains a colon. It has no rate flag and no thread flag. The client splits the web assets into shards of about one second of the rate, at most 25 web assets each. It starts each process through `Pacer` and counts 14 requests per web asset. |

The flag that sends a custom header is different for each tool, so each client keeps its own flag as `HEADER_FLAG`. `tests/pipeline/test_tool_header_flags.py` checks the values in this table that are marked Yes:

| Client | `HEADER_FLAG` | Checked by the test |
|---|---|---|
| httpx, nuclei | `-header` | Yes |
| katana | `-headers` | Yes |
| ffuf, julius | `-H` | Yes |
| wafw00f | `-H`, followed by the path of the header file | No |
| dalfox | `--headers` | No |

`wafw00f` and `dalfox` define their flag only in the client. Check them again when either tool moves to a new version.

## Wrappers without a binary

Some wrappers do not run a binary. `crtsh`, `ripestat`, `viewdns`, `hudsonrock` and `shodan` are HTTP clients built on `get_sync_client` or `get_async_client` from `shared/http.py`. `whois` sends RDAP queries through the `whoisit` library. For a TLD with no RDAP server, it asks the registry's WHOIS server on port 43 (`tools/whois/providers/port43.py`), through the tunnel of `tools/banner/proxy.py` when a proxy is set. `banner` opens raw sockets and handles SOCKS5 and HTTP CONNECT itself (`tools/banner/proxy.py`).

## Tests

These tests check the runner and the existing wrappers.

| Test | What it checks |
|---|---|
| `tests/pipeline/test_tool_args_precedence.py` | `merge_extra_args` drops repeated flags, both spellings and the reserved flags |
| `tests/pipeline/test_tool_header_flags.py` | Each client sends the header flag that its tool defines |
| `tests/pipeline/test_tool_abort.py` | Exit codes, stdin, timeouts and the kill on halt |
| `tests/pipeline/test_tool_aliases.py` | Each alias map matches the help of the tool in the worker image and holds the measured pairs. The katana and tlsx runners are created with their alias map. An alias in tool args does not replace the proxy or the rate the client set. |
| `tests/pipeline/test_tool_proxy.py` | The socks5 address and credential flags of naabu, a proxy that naabu cannot use, the private header file of wafw00f, and RDAP over a socks5 proxy |
| `tests/pipeline/test_content_discovery.py`, `test_dalfox.py`, `test_zone_transfer.py` | The parsers, with recorded output |

## Where to go next

- [Pinned tool versions](../reference/tool-versions.md): the version of every binary in the worker image.
- [Scan engines and intensity](../pentesters/scan-engines.md#tool-arguments): how an administrator passes tool args to a wrapper.
- [Follow a scan](api/get-scan.md#commands): the commands that a wrapper recorded on a run.
