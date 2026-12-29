"""Pytest fixtures and reporting hooks.

A session-scoped fixture starts the stub device API on an ephemeral port
in a background thread, so the whole suite runs end-to-end offline.
A runtest hook collects every failure into reports/defects.md in a
defect-report format (test, expected vs actual, timestamp) — the same
information a QA engineer would paste into Jira.
"""
import threading
from datetime import datetime
from pathlib import Path

import pytest

from framework.api_client import ApiClient
from stub_service.app import STORE, make_server

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"

_failures = []


@pytest.fixture(scope="session")
def stub_server():
    server = make_server(port=0)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://{host}:{port}"
    server.shutdown()
    server.server_close()


@pytest.fixture()
def api(stub_server):
    STORE.reset()  # every test starts from the known seed data
    return ApiClient(stub_server)


# ---------------------------------------------------------------------------
# Defect-style failure reporting
# ---------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        _failures.append({
            "test": item.nodeid,
            "when": datetime.now().isoformat(timespec="seconds"),
            "detail": str(report.longrepr)[:2000],
        })


def pytest_sessionfinish(session, exitstatus):
    REPORTS_DIR.mkdir(exist_ok=True)
    lines = [
        "# Defect Report",
        "",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        f"Tests collected: {session.testscollected}, "
        f"failed: {len(_failures)}",
        "",
    ]
    if not _failures:
        lines.append("No defects found — all executed tests passed.")
    for i, failure in enumerate(_failures, start=1):
        lines += [
            f"## DEFECT-{i:03d}: {failure['test']}",
            f"- Raised: {failure['when']}",
            f"- Severity: Major (functional failure in automated regression)",
            "",
            "```",
            failure["detail"],
            "```",
            "",
        ]
    (REPORTS_DIR / "defects.md").write_text("\n".join(lines))
