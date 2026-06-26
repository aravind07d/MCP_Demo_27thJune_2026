"""
Minimal MCP server for teaching demos.

Exposes three calculator tools over stdio transport.
Run standalone: python mcp_server/calculator_server.py
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Calculator Demo Server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


@mcp.tool()
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9 / 5) + 32


if __name__ == "__main__":
    mcp.run(transport="stdio")
