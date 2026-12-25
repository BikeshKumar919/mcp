"""Discover the local Day 02 tools and optionally call one over STDIO."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, MCPError, StdioServerParameters

SERVER = Path(__file__).resolve().parents[1] / "02-minimal-mcp-server" / "server.py"


async def run(name: str | None, arguments: dict) -> bool:
    server = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with Client(server, read_timeout_seconds=10) as client:
        print("Server:", client.server_info.name)
        print("Protocol:", client.protocol_version)
        capabilities = client.server_capabilities
        print(
            "Capabilities:",
            capabilities.model_dump_json(by_alias=True, exclude_none=True),
        )
        if capabilities.tools is None:
            print("Server does not advertise tools", file=sys.stderr)
            return False

        names = set()
        cursor = None
        while True:
            page = await client.list_tools(cursor=cursor)
            for tool in page.tools:
                names.add(tool.name)
                print(f"\n{tool.name} - {tool.description}")
                print("Input:", json.dumps(tool.input_schema))
                print("Output:", json.dumps(tool.output_schema))
            cursor = page.next_cursor
            if cursor is None:
                break

        if name is None:
            return True
        if name not in names:
            print(f"Unknown tool: {name}", file=sys.stderr)
            return False

        result = await client.call_tool(name, arguments)
        if result.is_error:
            print("Tool error:", result.model_dump_json(by_alias=True), file=sys.stderr)
            return False
        print("Result:", json.dumps(result.structured_content))
        return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", nargs="?")
    parser.add_argument("arguments", nargs="?", type=json.loads, default="{}")
    options = parser.parse_args()
    if not isinstance(options.arguments, dict):
        parser.error("arguments must be a JSON object")
    try:
        succeeded = asyncio.run(run(options.tool, options.arguments))
    except MCPError as exc:
        print("MCP error:", exc, file=sys.stderr)
        return 1
    except (OSError, EOFError) as exc:
        print("Transport error:", exc, file=sys.stderr)
        return 1
    return 0 if succeeded else 1


if __name__ == "__main__":
    sys.exit(main())
