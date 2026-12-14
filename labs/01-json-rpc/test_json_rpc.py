import json
import subprocess
import sys
from pathlib import Path

import json_rpc
import pytest


def call(**changes):
    request = {"jsonrpc": "2.0", "method": "add", "params": {"a": 10, "b": 20}}
    return json.dumps(request | changes)


@pytest.mark.parametrize("request_id", [0, 1, "1", "", None])
def test_echo_id(request_id):
    assert json_rpc.handle(call(id=request_id)) == {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": 30,
    }


@pytest.mark.parametrize(
    "line, code, expected_id",
    [
        ("{", -32700, None),
        ("NaN", -32700, None),
        ("null", -32600, None),
        ("{}", -32600, None),
        (call(id=True), -32600, None),
        (call(jsonrpc="1.0"), -32600, None),
        (call(method=1), -32600, None),
        (call(params=42), -32600, None),
        (call(id=7, method="subtract"), -32601, 7),
        (call(id=7, params={}), -32602, 7),
        (call(id=7, params=[10, 20]), -32602, 7),
        (call(id=7, params={"a": True, "b": 2}), -32602, 7),
        (call(id=7, params={"a": "10", "b": 2}), -32602, 7),
        (call(id=7, params={"a": 1, "b": 2, "c": 3}), -32602, 7),
    ],
)
def test_error(line, code, expected_id):
    reply = json_rpc.handle(line)
    assert set(reply) == {"jsonrpc", "id", "error"}
    assert reply["jsonrpc"] == "2.0"
    assert reply["id"] == expected_id
    assert reply["error"]["code"] == code
    assert reply["error"]["message"]


def test_notifications_execute_silently(monkeypatch):
    calls = []
    monkeypatch.setattr(json_rpc, "add", lambda a, b: calls.append((a, b)))
    assert json_rpc.handle(call()) is None
    assert calls == [(10, 20)]
    assert json_rpc.handle(call(method="unknown")) is None
    assert json_rpc.handle(call(params={})) is None


def test_stream_recovers_and_preserves_ids():
    lines = [call(id="first"), "{", call(), call(id=0, params={"a": -2, "b": 2})]
    process = subprocess.run(
        [sys.executable, str(Path(json_rpc.__file__))],
        input="\n".join(lines),
        text=True,
        capture_output=True,
        check=True,
        timeout=5,
    )
    replies = [json.loads(line) for line in process.stdout.splitlines()]
    assert [reply["id"] for reply in replies] == ["first", None, 0]
    assert replies[1]["error"]["code"] == -32700
    assert replies[2]["result"] == 0
