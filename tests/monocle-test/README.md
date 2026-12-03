# DevDuck behavioural tests (Monocle Test Tools)

Trace-based tests that lock in DevDuck's behaviour. Monocle records each run as
a structured trace -- the agent invocation, every tool call, token usage, and
timings -- and each test asserts against that trace: which agent ran, which
tools it called, what it was asked, what it produced, and its token/duration
cost. A later prompt, model, or tool change that regresses the behaviour fails
here.

## Layout

- `test_devduck.py` — the suite: two offline tests that contrast (file tools vs. shell)
- `conftest.py` — Monocle setup, `.env` loading, and `run_devduck()` (the live entry)
- `traces/` — recorded good-trace fixtures the tests replay
- `requirements.txt` — dependencies

## Tests

| Test | Scenario | What it shows |
|---|---|---|
| `test_file_write_read_roundtrip` | Write a file, then read it back | input/output, `file_write`/`file_read`, a `shell` negative, budget |
| `test_shell_directory_listing` | List the working directory via the shell | `shell` tool, a `file_write` negative, budget |

Each test replays a recorded trace with budgets measured from that run (rounded
up with headroom), so a regression that drops a tool, changes the agent, or
blows the budget fails here.

## Run

```bash
pip install -r requirements.txt
pytest monocle-test/                 # offline, no network, no keys
```

## Live runs

`conftest.run_devduck(message)` drives the agent end-to-end under instrumentation
and returns its final text, and DevDuck picks its model provider from the
environment (Bedrock, Anthropic, or OpenAI — e.g. `OPENAI_API_KEY`). Live tests
are not shipped here: DevDuck's `file_write`/`file_read`/`shell` tools come from
`strands_tools`, and the build pinned in this environment does not expose them
for programmatic loading, so an end-to-end run cannot reproduce the traced tool
behaviour. Once a compatible `strands_tools` is installed, a live test can drive
the agent with:

```python
monocle_trace_asserter.validator.test_workflow(
    run_devduck, {"test_input": ("...your task...",)}
)
```

## Add your own test

1. Run DevDuck under Monocle and capture a trace of a run you're happy with
   (Monocle writes trace JSON to `.monocle/` by default).
2. Move it into `traces/` and load it with
   `monocle_trace_asserter.validator.add_remote_spans(JSONSpanLoader.from_json(path))`.
3. Assert with the fluent API — `called_agent(...)`, `called_tool(...)`,
   `contains_input/output(...)`, `under_token_limit(...)`,
   `under_duration(..., span_type="workflow")` — then add it alongside the others.

## Evaluations (optional)

Each test carries a commented-out `check_eval("hallucination", ...)` chain.
Monocle can run evaluation checks against a trace; set `OKAHU_API_KEY` and
uncomment to enable.
