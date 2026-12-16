"""Phase 2. Run this file as a child process over STDIO."""

from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

NAME = "day-02-lab"
mcp = MCPServer(NAME)
READ_ONLY = ToolAnnotations(readOnlyHint=True)


@dataclass
class Addition:
    total: int


@dataclass
class ServerInfo:
    name: str
    sdk_version: str


@dataclass
class ClockReading:
    utc: str


@mcp.tool(annotations=READ_ONLY)
def add_numbers(a: int, b: int) -> Addition:
    """Add two integers and return their sum."""
    return Addition(total=a + b)


@mcp.tool(annotations=READ_ONLY)
def get_server_info() -> ServerInfo:
    """Return the lab name and installed MCP Python SDK version."""
    return ServerInfo(name=NAME, sdk_version=version("mcp"))


@mcp.tool(annotations=READ_ONLY)
def get_current_time() -> ClockReading:
    """Read the current UTC time in ISO 8601 format."""
    return ClockReading(utc=datetime.now(UTC).isoformat())


if __name__ == "__main__":
    mcp.run(transport="stdio")
