"""Shared helpers for connecting to the calculator MCP server."""

from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
SERVER_SCRIPT = ROOT / "mcp_server" / "calculator_server.py"


def server_params() -> StdioServerParameters:
    return StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_SCRIPT)],
    )


def tool_text(result: types.CallToolResult) -> str:
    if result.structuredContent is not None:
        structured = result.structuredContent
        if isinstance(structured, dict) and "result" in structured:
            return str(structured["result"])
        return str(structured)
    if result.content:
        block = result.content[0]
        if isinstance(block, types.TextContent):
            return block.text
    return ""


def mcp_tools_to_ollama_schemas(tools: list[types.Tool]) -> list[dict[str, Any]]:
    """Convert MCP tool definitions into Ollama-compatible JSON schemas."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema,
            },
        }
        for tool in tools
    ]


@asynccontextmanager
async def calculator_mcp_session() -> AsyncIterator[tuple[ClientSession, list[types.Tool]]]:
    async with stdio_client(server_params()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            yield session, tools
