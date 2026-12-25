"""Exercise the actual CLI and child process, including their exit status."""

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

CLIENT = Path(__file__).with_name("client.py")


def invoke(*args):
    return subprocess.run(
        [sys.executable, str(CLIENT), *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )


def result(*args):
    process = invoke(*args)
    assert process.returncode == 0, process.stderr
    return json.loads(process.stdout.split("Result: ")[1])


def test_discovery_without_execution():
    process = invoke()
    assert process.returncode == 0, process.stderr
    assert "Protocol: 2026-07-28" in process.stdout
    assert '"tools":' in process.stdout
    for name in ["add_numbers", "get_server_info", "get_current_time"]:
        assert name in process.stdout
    assert '"required": ["a", "b"]' in process.stdout
    assert "Result:" not in process.stdout


def test_add():
    assert result("add_numbers", '{"a":-8,"b":11}') == {"total": 3}


def test_server_info():
    assert result("get_server_info")["name"] == "day-02-lab"


def test_time():
    assert datetime.fromisoformat(
        result("get_current_time")["utc"]
    ).utcoffset() == timedelta(0)


def test_invalid_tool():
    process = invoke("missing")
    assert process.returncode == 1
    assert "Unknown tool: missing" in process.stderr


def test_server_validation():
    process = invoke("add_numbers", '{"a":"oops","b":1}')
    assert process.returncode == 1
    assert "Tool error:" in process.stderr
    assert '"isError":true' in process.stderr


def test_bad_input_before_discovery():
    process = invoke("add_numbers", "[]")
    assert process.returncode == 2
    assert "JSON object" in process.stderr
    assert not process.stdout
