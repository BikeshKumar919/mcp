# Lab 01 · Follow a request ID

Run from the repository root. Use Python 3.12 and uv. If switching from Windows to WSL in the same checkout, use the separate Linux environment below.

## Windows PowerShell

```powershell
uv sync --locked
Get-Content labs/01-json-rpc/examples.jsonl | uv run --locked python labs/01-json-rpc/json_rpc.py
```

## Ubuntu or WSL

```bash
export UV_PROJECT_ENVIRONMENT=.venv-linux
uv sync --locked
uv run --locked python labs/01-json-rpc/json_rpc.py < labs/01-json-rpc/examples.jsonl
```

## Predict the output

Read [the seven inputs](examples.jsonl). Two lines deliberately contain invalid requests, including one incomplete JSON object. Each line stands alone. The first request is

```json
{"jsonrpc":"2.0","id":1,"method":"add","params":{"a":10,"b":20}}
```

The program writes six lines to stdout.

```text
{"jsonrpc": "2.0", "id": 1, "result": 30}
{"jsonrpc": "2.0", "id": "b", "error": {"code": -32601, "message": "Method not found"}}
{"jsonrpc": "2.0", "id": 3, "error": {"code": -32602, "message": "Invalid params"}}
{"jsonrpc": "2.0", "id": null, "error": {"code": -32600, "message": "Invalid Request"}}
{"jsonrpc": "2.0", "id": null, "error": {"code": -32700, "message": "Parse error"}}
{"jsonrpc": "2.0", "id": 0, "result": 0}
```

The second input executes add silently because it omits id. An invalid envelope such as {} still receives an error. A valid notification suppresses even method and argument errors. Explicit null IDs are discouraged in JSON-RPC because they look like unknown IDs in errors. Zero and the empty string are valid IDs.

## Trace the Python

1. The module guard calls main only when running the script directly. Tests can import handle without starting the input loop.
2. Each line from sys.stdin is one message by our local convention. json.loads converts text into Python values. Invalid JSON fails before dispatch (-32700). The version, method, ID and params shape are checked next (-32600).
3. Dispatch accepts only add. Unknown names produce -32601. The method requires exactly two named integers. Wrong arguments produce -32602. Python type hints document intent without enforcing it at runtime. Exact int checks exclude booleans because bool subclasses int.
4. `add(**params)` unpacks the dictionary into named arguments, equivalent to `add(a=10, b=20)`. The reply echoes the request ID and carries exactly one of result or error.
5. `dict | None` means a dictionary or no response. Testing key presence preserves falsy IDs. json.dumps encodes replies and flush=True sends each immediately. EOF ends the loop. There is no network connection or background task to close.

The example is synchronous. It waits for a line and finishes that request before reading another. Adding an event loop would add complexity without concurrent work. The lab supports individual messages, integer/string/null IDs and named integer addition. It omits batches, fractional IDs and production input limits. Use small local examples.

## Experiment

Run `uv run --locked python labs/01-json-rpc/json_rpc.py` interactively and paste each line separately.

```text
{"jsonrpc":"2.0","method":"add","params":{"a":2,"b":3}}
{"jsonrpc":"2.0","id":0,"method":"add","params":{"a":2,"b":3}}
```

Expect silence, then a result of 5 with ID 0. Change 2 to "2" to trigger -32602. Finish with Ctrl+Z then Enter on Windows or Ctrl+D on Ubuntu.

## Verify on either platform

```shell
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
```

Expect 21 passing tests, no lint findings and no formatting changes. The pytest decorator `@pytest.mark.parametrize` repeats a test with different inputs. The monkeypatch fixture temporarily replaces add with a recorder to prove silent execution. The subprocess test exercises real stdin and stdout, including recovery after a broken line.

