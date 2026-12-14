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
