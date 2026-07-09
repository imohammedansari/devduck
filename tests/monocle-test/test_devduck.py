"""Trace-based behavioural tests for DevDuck, using Monocle Test Tools.

Each test asserts against the Monocle trace a run emits -- which agent ran, which
tools it called, what it was asked, what it produced, and its token/duration
cost. The two tests replay recorded good traces that contrast: one exercises the
file tools (file_write + file_read, no shell); the other the shell tool (no file
tools).

    pytest monocle-test/                 # offline, no network, no keys

DevDuck runs on Strands Agents, so the agent asserted below is "Strands Agents"
(the real ``entity.1.name`` on the ``agentic.invocation`` span). Its tool spans
carry only the tool name, so ``called_tool`` is used without the parent-agent
argument. Budgets are the real measured numbers rounded up with headroom.

Live tests are intentionally omitted: DevDuck's file/shell tools are provided by
``strands_tools``, and the build pinned in this environment does not expose
``file_write``/``file_read``/``shell`` for programmatic loading, so an end-to-end
run cannot reproduce the traced tool behaviour. ``conftest.run_devduck`` is the
entry to drive the agent live once a compatible ``strands_tools`` is installed.
"""
from monocle_test_tools import TraceAssertion
from monocle_test_tools.span_loader import JSONSpanLoader

from conftest import TRACES

# file_write + file_read round-trip: 137,780 tokens, ~9.0s workflow, no shell.
TRACE_FILE_ROUNDTRIP = str(
    TRACES / "monocle_trace_strands-devduck_6ca419ede9851e947d845f05073b874d_2026-07-08_16.32.42.json"
)
# shell directory listing: 93,724 tokens, ~17.0s workflow, no file tools.
TRACE_SHELL_LS = str(
    TRACES / "monocle_trace_strands-devduck_6ba1f31e2e8cda76abf1b49faaf779d2_2026-07-08_16.32.58.json"
)


def test_file_write_read_roundtrip(monocle_trace_asserter: TraceAssertion):
    """Writes a file, then reads it back (file_write + file_read, no shell)."""
    monocle_trace_asserter.validator.add_remote_spans(JSONSpanLoader.from_json(TRACE_FILE_ROUNDTRIP))

    monocle_trace_asserter.called_agent("Strands Agents").contains_input("/tmp/hello.txt")
    monocle_trace_asserter.contains_output("hi")
    monocle_trace_asserter.called_tool("file_write")
    monocle_trace_asserter.called_tool("file_read")
    monocle_trace_asserter.does_not_call_tool("shell")
    monocle_trace_asserter.under_token_limit(200_000)
    monocle_trace_asserter.under_duration(30, span_type="workflow")

    # Eval layer (deferred -- set OKAHU_API_KEY and uncomment to enable):
    # monocle_trace_asserter.with_evaluation("okahu").check_eval("hallucination", "no_hallucination") \
    #     .check_eval("contextual_precision", "high_precision") \
    #     .check_eval("sentiment", "positive") \
    #     .check_eval("bias", "unbiased")


def test_shell_directory_listing(monocle_trace_asserter: TraceAssertion):
    """Lists the working directory via the shell tool (shell, no file tools)."""
    monocle_trace_asserter.validator.add_remote_spans(JSONSpanLoader.from_json(TRACE_SHELL_LS))

    monocle_trace_asserter.called_agent("Strands Agents").contains_input("shell tool")
    monocle_trace_asserter.contains_output("agent_runner.py")
    monocle_trace_asserter.called_tool("shell")
    monocle_trace_asserter.does_not_call_tool("file_write")
    monocle_trace_asserter.under_token_limit(150_000)
    monocle_trace_asserter.under_duration(40, span_type="workflow")

    # monocle_trace_asserter.with_evaluation("okahu").check_eval("hallucination", "no_hallucination") \
    #     .check_eval("contextual_precision", "high_precision") \
    #     .check_eval("sentiment", "positive") \
    #     .check_eval("bias", "unbiased")
