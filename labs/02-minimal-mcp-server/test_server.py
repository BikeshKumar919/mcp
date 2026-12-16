import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from importlib.metadata import version
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def results():
    before = datetime.now(UTC)
    run = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("replay.py"))],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=40,
        check=True,
    )
    replies = [json.loads(line) for line in run.stdout.splitlines()]
    assert [r["id"] for r in replies] == list(range(1, 7))
    assert all(r["jsonrpc"] == "2.0" and "error" not in r for r in replies)
    return {r["id"]: r["result"] for r in replies}, before, datetime.now(UTC)


def test_discovery(results):
    messages, _, _ = results
    assert "2026-07-28" in messages[1]["supportedVersions"]
    assert "tools" in messages[1]["capabilities"]
    tools = {tool["name"]: tool for tool in messages[2]["tools"]}
    assert set(tools) == {"add_numbers", "get_server_info", "get_current_time"}
    assert all(t["annotations"]["readOnlyHint"] for t in tools.values())
    schema = tools["add_numbers"]["inputSchema"]
    assert set(schema["required"]) == {"a", "b"}
    assert all(schema["properties"][key]["type"] == "integer" for key in ("a", "b"))
    assert (
        tools["add_numbers"]["outputSchema"]["properties"]["total"]["type"] == "integer"
    )


def test_addition(results):
    messages, _, _ = results
    assert not messages[3]["isError"]
    assert messages[3]["structuredContent"] == {"total": 30}


def test_server_info(results):
    messages, _, _ = results
    assert messages[4]["structuredContent"] == {
        "name": "day-02-lab",
        "sdk_version": version("mcp"),
    }


def test_clock(results):
    messages, before, after = results
    reading = datetime.fromisoformat(messages[5]["structuredContent"]["utc"])
    assert reading.utcoffset() == timedelta(0)
    assert before <= reading <= after


def test_invalid_argument(results):
    messages, _, _ = results
    assert messages[6]["isError"] is True
    assert "structuredContent" not in messages[6]
