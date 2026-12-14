# Where JSON-RPC fits in MCP

Imagine two applications that both need to list EC2 instances. Each could learn a custom REST endpoint and its response format. With MCP, both can discover the server's tool descriptions and schemas through the same protocol. They still need permission to execute the tool.

```mermaid
flowchart LR
    subgraph Host
        H[Application policy and orchestration] --> C[MCP client]
    end
    C <-->|JSON-RPC over a transport| S[MCP server]
    S --> T[Tool implementation]
```

The host chooses which operations to allow. A logical client communicates with one server. A transport carries bytes, for example through process pipes or HTTP connections. A server can expose tools to run, resources to read and prompts to retrieve. Neither side requires a model.

An LLM's function call is a proposal. An agent loop can decide what to do next after each result. A host can also call a tool directly in response to a button click. The server must enforce its own access rules in either case.

## Follow the layers

| Layer | Question | Example |
| --- | --- | --- |
| JSON | How do we encode a value? | An object containing two integers |
| JSON-RPC | What operation and which reply? | Method add, ID 1 |
| MCP | How does a client discover and call tools? | tools/list, then tools/call |
| Transport | How do bytes travel? | STDIO pipes or Streamable HTTP |

The lab implements a small part of [JSON-RPC 2.0](https://www.jsonrpc.org/specification). Its custom method `add` has no discovery, MCP metadata, tool schema or MCP result format. Connecting Inspector to this script would fail discovery. In a real MCP call, the method is `tools/call` and the tool name belongs inside params.

The [2026-07-28 protocol](https://modelcontextprotocol.io/specification/2026-07-28/changelog) supports server/discover and carries version and capability metadata per request. The [older lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) starts with initialize and notifications/initialized. The official SDK will handle protocol details in later labs.

An unknown RPC method produces a JSON-RPC error. A recognized MCP tool can instead report an execution failure inside a successful RPC result using isError. A successful inventory with zero instances is still a successful tool result. These cases need different handling.
