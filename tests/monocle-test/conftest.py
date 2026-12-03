"""Pytest scaffold for the DevDuck Monocle test suite.

Enables Monocle tracing, loads the repo `.env`, and exposes ``run_devduck`` --
the single entry the live tests use to drive the agent under instrumentation.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from monocle_apptrace import setup_monocle_telemetry

HERE = Path(__file__).resolve().parent
TRACES = HERE / "traces"
REPO_ROOT = HERE.parent

# Keep the import side-effect-free: no auto-started background servers, and no
# interactive tool-consent prompts when the agent runs under pytest.
os.environ.setdefault("DEVDUCK_AUTO_START_SERVERS", "false")
os.environ.setdefault("BYPASS_TOOL_CONSENT", "true")

setup_monocle_telemetry(workflow_name="strands-devduck")
load_dotenv(REPO_ROOT / ".env")


def run_devduck(message: str) -> str:
    """Run the DevDuck agent once and return its final response text."""
    from devduck import DevDuck

    duck = DevDuck(auto_start_servers=False)
    return str(duck(message))
