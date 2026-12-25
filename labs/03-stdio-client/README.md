# Day 03 · A standalone Python MCP client

Start with [client.py](client.py). The CLI acts as a tiny host. One SDK Client owns a connection to one [Day 02 server](../02-minimal-mcp-server/server.py) process. The server stays a separate program. This lab deliberately uses its file path so changes to the real tool list appear on the next run. Keep both lab directories together.

## Try it

Run from the repository root. The existing lockfile provides Python SDK 2.3.0. No new dependencies, Node, Inspector, credentials or network services are required. The initial sync may fetch packages.

### Windows PowerShell

```powershell
uv sync --locked
$client = 'labs/03-stdio-client/client.py'
uv run --locked python $client
uv run --locked python $client get_server_info
uv run --locked python $client get_current_time
uv run --locked python $client add_numbers '{"a":10,"b":20}'
```

If Windows PowerShell 5.1 strips the JSON quotes, use its stop-parsing token with a literal path.

```powershell
uv --% run --locked python labs/03-stdio-client/client.py add_numbers "{\"a\":10,\"b\":20}"
```

### Ubuntu or WSL

```bash
export UV_PROJECT_ENVIRONMENT=.venv-linux
uv sync --locked
client=labs/03-stdio-client/client.py
uv run --locked python "$client"
uv run --locked python "$client" get_server_info
uv run --locked python "$client" get_current_time
uv run --locked python "$client" add_numbers '{"a":10,"b":20}'
```

Each invocation starts a fresh server. Expect day-02-lab, protocol 2026-07-28, capabilities and the three tool descriptions with input and output schemas. Discovery alone ends there. The other commands also print the server identity and SDK version, a current UTC reading, or `Result: {"total": 30}` respectively.

## Trace one call

```mermaid
sequenceDiagram
    participant H as CLI
    participant C as SDK Client
    participant S as Day 02 child process
    H->>C: Enter async with
    C->>S: Launch Python and send server/discover
    S-->>C: Versions, identity and capabilities
    H->>C: await list_tools
    C->>S: tools/list
    S-->>C: Tools and optional next cursor
    C-->>H: Typed page
    opt Requested name found
        H->>C: await call_tool
        C->>S: tools/call
        S-->>C: Tool result
        C-->>H: Typed result
    end
    H->>C: Leave async with
    C->>S: Close STDIO and clean up child
```

1. **Parse.** argparse reads the optional tool and JSON object. The default is an empty object for zero-argument tools. CLI input never chooses an executable. sys.executable reuses the active interpreter. The path comes from the client's own location.
2. **Start.** Calling an async def function creates a coroutine. asyncio.run starts an event loop, drives that coroutine to completion and closes the loop. No thread per call is needed.
3. **Connect.** async with resembles Java try-with-resources with awaitable setup and cleanup. Entering Client opens pipes and discovers the server automatically. Read the negotiated protocol and capabilities from the client. A capability says the server supports a family of operations. Listing tells us which tools exist.
4. **Discover.** await lets the event loop run other work while the coroutine waits for a response. These calls stay sequential because tool selection depends on discovery. Follow next_cursor until it is None. This server currently returns one page.
5. **Call.** The client checks the requested name against discovery. The SDK handles JSON-RPC IDs, version metadata, encoding and response matching. The lab server validates the arguments. Check is_error before reading structured_content. All three tools declare structured outputs.
6. **Exit.** Returning from inside async with still runs cleanup. A 10-second SDK read timeout bounds individual waits. The client prints for the human terminal. The child server's stdout is a separate pipe reserved for MCP.

Compare the [Day 02 raw messages](../02-minimal-mcp-server/requests.jsonl) with the SDK. Those are reference examples. The client never reads that file.

| Python | Wire equivalent |
| --- | --- |
| Enter Client on this server | server/discover |
| await client.list_tools() | tools/list |
| await client.call_tool("add_numbers", {"a": 10, "b": 20}) | tools/call with name and arguments |
| result.structured_content | result.structuredContent |
| result.is_error | result.isError |

## Experiment with failures

Run these from PowerShell 7 or Bash. Check the exit status immediately with `$LASTEXITCODE` or `echo $?`.

```shell
uv run --locked python labs/03-stdio-client/client.py add_numbers '[]'
uv run --locked python labs/03-stdio-client/client.py missing
uv run --locked python labs/03-stdio-client/client.py add_numbers '{"a":"oops","b":20}'
```

| Exit | Where the request stops |
| --- | --- |
| 2 | argparse rejects the array before launching the server |
| 1 | Client discovers tools and rejects the unknown name before tools/call |
| 1 | Server returns a tool validation failure with isError true |

A top-level protocol error can instead raise MCPError. An unknown name in this CLI exercises the local name check. To see the raw tool error, compare Day 02 request 6.

## Verify on either platform

```shell
uv run --locked pytest -q labs/03-stdio-client
uv run --locked pytest -q
uv run --locked ruff check
uv run --locked ruff format --check
```

Expect seven client tests, 33 total tests and clean Ruff checks. Each [test](test_client.py) launches the real CLI with a subprocess deadline. This costs startup time but checks the same path you run manually.
