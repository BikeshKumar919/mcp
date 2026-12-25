# AWS Infrastructure Assistant

[Daily learning log](LEARNING.md) · [Day 01 lab](labs/01-json-rpc/README.md)

Phase 1 teaches the message format underlying MCP. It runs locally with Python 3.12 and has no runtime dependencies. No AWS account, model, HTTP service or MCP SDK is involved.

1. Read [MCP fundamentals](docs/mcp-fundamentals.md).
2. Run [the JSON-RPC lab](labs/01-json-rpc/README.md) and predict which input produces no output.
3. Compare [the handler](labs/01-json-rpc/json_rpc.py) with [the tests](labs/01-json-rpc/test_json_rpc.py).

uv manages the Python environment and locked development dependencies. [pytest](https://pypi.org/project/pytest/9.2.0/) runs the examples as assertions. [Ruff](https://pypi.org/project/ruff/0.17.7/) checks style and formatting. The first sync may need internet access for packages.

## Day 02 · First MCP server

[Run the STDIO lab](labs/02-minimal-mcp-server/README.md) to discover three tools with Inspector and inspect six JSON-RPC exchanges. Python 3.12 and uv run the replay. Node is optional for Inspector.

## Day 03 · Standalone Python client

[Run the client lab](labs/03-stdio-client/README.md) to launch the Day 02 server, inspect tool schemas and choose a tool from the command line. Try discovery with `uv run --locked python labs/03-stdio-client/client.py`.
