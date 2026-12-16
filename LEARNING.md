# MCP learning log

## Day 01 · 14 December 2026 · JSON-RPC fundamentals

**Why did seven inputs produce six replies?** The second input was a notification. The handler executed the addition and stayed silent because the message omitted `id`.

### What I learned

- The method selects the operation. The parameters supply its arguments. The response echoes the request ID so the caller can match replies to requests.
- In Python, `if request.get("id")` would drop a valid ID of zero. Checking `"id" in request` preserves it.
- A malformed JSON line fails during parsing. An empty object parses successfully but fails request validation. An unknown method and invalid arguments each have their own error code.
- STDIO carries the messages. JSON-RPC defines their structure. MCP adds conventions for discovering and calling tools.

### Experiment

The [sample stream](labs/01-json-rpc/examples.jsonl) ends with a broken line followed by a valid request. The program returned a parse error, then correctly returned both ID and result as zero. All 21 [tests](labs/01-json-rpc/test_json_rpc.py) passed on Windows.

[Run the lab](labs/01-json-rpc/README.md) · [Read the handler](labs/01-json-rpc/json_rpc.py)

**Next question** — How does an MCP client discover a tool's name and input schema without reading the server code?

## Day 02 · 16 December 2026 · First MCP server over STDIO

The SDK reads decorated functions and publishes their signatures through `tools/list`. The RPC method stays `tools/call` while the tool name moves into `params.name`. Inspector discovered all three tools and returned a structured total of 30 for 10 + 20.

The [wire replay](labs/02-minimal-mcp-server/README.md) showed two details worth remembering. Closing stdin too early interrupted pending replies. Waiting for each response fixed that. Sending "oops" as an integer produced a tool result with `isError` set to true. The RPC envelope still carried a result.

All 26 tests passed on Windows. Next question — how will a Python client manage the child process and discover tools without hardcoded messages?
