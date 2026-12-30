import os
from mcp.server.fastmcp import FastMCP
from .core import gateway

server = FastMCP("portfolio-policy-gateway")
ROLE = os.environ.get("MCP_ROLE", "viewer")


@server.tool()
def list_policy_keys() -> dict:
    """List available synthetic policy keys."""
    return gateway.invoke(ROLE, "list_policy_keys", {})


@server.tool()
def lookup_policy(key: str) -> dict:
    """Read a synthetic policy; analyst role required."""
    return gateway.invoke(ROLE, "lookup_policy", {"key": key})


if __name__ == "__main__":
    server.run(transport="stdio")
