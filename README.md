# AWS Infrastructure Assistant

[Daily learning log](LEARNING.md) · [Day 01 lab](labs/01-json-rpc/README.md)

Phase 1 teaches the message format underlying MCP. It runs locally with Python 3.12 and has no runtime dependencies. No AWS account, model, HTTP service or MCP SDK is involved.

1. Read [MCP fundamentals](docs/mcp-fundamentals.md).
2. Run [the JSON-RPC lab](labs/01-json-rpc/README.md) and predict which input produces no output.
3. Compare [the handler](labs/01-json-rpc/json_rpc.py) with [the tests](labs/01-json-rpc/test_json_rpc.py).

uv manages the Python environment and locked development dependencies. [pytest](https://pypi.org/project/pytest/9.2.0/) runs the examples as assertions. [Ruff](https://pypi.org/project/ruff/0.17.7/) checks style and formatting. The first sync may need internet access for packages.

Phase 2 awaits approval. It will introduce an SDK server and Inspector.
