# Day 02 · Discover and call a tool

How can another program call a Python function without importing its source? Compare the [server](server.py) with [Day 01](../01-json-rpc/json_rpc.py). Inspector learns the contract from the SDK over pipes.

```mermaid
sequenceDiagram
    participant I as Inspector or replay
    participant S as SDK in server.py
    participant F as Python function
    I->>S: Launch child process
    I->>S: server/discover (modern replay)
    S-->>I: Versions and capabilities
    I->>S: tools/list
    S-->>I: Names, descriptions, input and output schemas
    I->>S: tools/call with name and arguments
    S->>F: Validate and invoke add_numbers(10, 20)
    F-->>S: Addition(total=30)
    S-->>I: Tool result with structuredContent
    I->>S: Close stdin after replies
```

## Read the server

- Python executes the module top to bottom. Creating MCPServer builds the registry. Each `@mcp.tool(...)` decorator registers the function below it at import time. A decorator receives a function as a Python object. The SDK reads its name, docstring, parameters and return annotation.
- `@dataclass` generates an initializer for each result type, similar to the convenience of a Java record. The fields define an object shape for outputSchema. The SDK handles validation and serialization. Read-only hints describe intent and grant no permissions.
- The main guard starts STDIO only when launched directly. The SDK runs the asynchronous message loop internally. These short functions use ordinary def and return immediately. There is no need to introduce async functions or manage an event loop here.
- The SDK handles discovery, dispatch, request IDs and response encoding. Keep print statements off the server's stdout. No network listener, credentials, AWS or LLM are required.

## Run from the repository root

Python 3.12 and uv are sufficient for replay. The first sync fetches locked dependencies including the [official SDK 2.3.0](https://pypi.org/project/mcp/2.3.0/). After sync the lab runs offline.

### PowerShell

```powershell
uv sync --locked
uv run --locked python labs/02-minimal-mcp-server/replay.py
```

### Ubuntu or WSL

```bash
export UV_PROJECT_ENVIRONMENT=.venv-linux
uv sync --locked
uv run --locked python labs/02-minimal-mcp-server/replay.py
```

To start only the server on either platform, run `uv run --locked python labs/02-minimal-mcp-server/server.py`. It waits silently for newline-delimited JSON. Paste one line from [requests.jsonl](requests.jsonl) and wait for the reply. End with Ctrl+Z then Enter in Windows PowerShell or Ctrl+D in Ubuntu. Inspector and replay each start their own process.

## Inspect the wire

[Replay](replay.py) sends six fixed lines, one at a time. It prints outgoing lines with > to stderr and keeps stdout for raw replies. It flushes each write, waits for one line, then closes stdin after the last reply. Closing immediately can interrupt outstanding work. A 30-second timer stops a stuck child. This exercise assumes one reply per line and no interleaved notifications. The standalone SDK client belongs to Phase 3.

| ID | Method | Expected observation |
| --- | --- | --- |
| 1 | server/discover | supportedVersions includes 2026-07-28 and capabilities includes tools |
| 2 | tools/list | Three names. Find the two required integer arguments and the total output field |
| 3 | tools/call | add_numbers returns total 30 |
| 4 | tools/call | get_server_info returns day-02-lab and SDK version 2.3.0 |
| 5 | tools/call | get_current_time returns an ISO 8601 timestamp with UTC offset +00:00 |
| 6 | tools/call | The string "oops" fails integer validation. An expected diagnostic appears on stderr |

Actual request and response for ID 3 from the modern replay, with whitespace adjusted.

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {}
    },
    "name": "add_numbers",
    "arguments": {
      "a": 10,
      "b": 20
    }
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "{\n  \"total\": 30\n}",
        "type": "text"
      }
    ],
    "isError": false,
    "resultType": "complete",
    "structuredContent": {
      "total": 30
    },
    "_meta": {
      "io.modelcontextprotocol/serverInfo": {
        "name": "day-02-lab",
        "version": ""
      }
    }
  }
}
```

Compare ID 6 with Day 01. The RPC method tools/call was understood. This SDK reports the invalid argument inside result with isError true. A JSON-RPC failure instead has a top-level error. Use structuredContent for programmatic access. The text block also serves text consumers.

## Inspector

Use the [official Inspector](https://github.com/modelcontextprotocol/inspector) CLI for repeatable checks. Node is only needed for Inspector. These one-time setup commands install a compatible Node and Inspector in ignored cache directories. They require npm and internet access. On Windows npm may warn about the system Node version during installation. The CLI commands below use the local Node.

### PowerShell on this machine

The install step has already been completed here.

```powershell
npm.cmd install --prefix .uv-cache/inspector --no-audit --no-fund node@24.22.1 @modelcontextprotocol/inspector@2.19.0
```

```powershell
$env:Path="$PWD\.uv-cache\inspector\node_modules\node\bin;$env:Path"
$inspector=".uv-cache/inspector/node_modules/@modelcontextprotocol/inspector/clients/launcher/build/index.js"
$server="labs/02-minimal-mcp-server/server.py"
node $inspector --cli .venv/Scripts/python.exe $server --method tools/list
node $inspector --cli .venv/Scripts/python.exe $server --method tools/call --tool-name add_numbers --tool-arg a=10 --tool-arg b=20
node $inspector --cli .venv/Scripts/python.exe $server --method tools/call --tool-name get_server_info
node $inspector --cli .venv/Scripts/python.exe $server --method tools/call --tool-name get_current_time
```

### Ubuntu or WSL

```bash
npm install --prefix .uv-cache/inspector-linux --no-audit --no-fund node@24.22.1 @modelcontextprotocol/inspector@2.19.0
export PATH="$PWD/.uv-cache/inspector-linux/node_modules/node/bin:$PATH"
inspector=.uv-cache/inspector-linux/node_modules/@modelcontextprotocol/inspector/clients/launcher/build/index.js
server=labs/02-minimal-mcp-server/server.py
node "$inspector" --cli .venv-linux/bin/python "$server" --method tools/list
node "$inspector" --cli .venv-linux/bin/python "$server" --method tools/call --tool-name add_numbers --tool-arg a=10 --tool-arg b=20
```

Inspector displays the result object. Expect the three tools and a sum of 30. For the optional interactive UI omit --cli and the method flags, keeping the interpreter and server arguments. Use only the local session and keep its access URL private.

## Verify on either platform

```shell
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
```

Expect 26 tests across both labs and clean Ruff checks. The module-scoped pytest fixture runs one replay for five tests. Try changing the two integers in a manually pasted request and predict the response before sending it.
