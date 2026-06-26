"""
DEMO 1 — MCP without an LLM (direct tool call)

Teaching point:
  MCP is a standard protocol for calling tools on another process.
  Your application decides which tool to call. No model is involved.

This is equivalent to calling a REST API or a local Python function —
except the contract (tool name + JSON schema) is standardized by MCP.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.mcp_client import calculator_mcp_session, tool_text


def banner() -> None:
    print("=" * 60)
    print("DEMO 1: MCP without LLM - direct tool call")
    print("=" * 60)
    print()
    print("Flow:  Your script  -->  MCP client  -->  MCP server  -->  tool")
    print("Who picks the tool?  YOUR CODE (hard-coded below).")
    print("LLM involved?        NO")
    print()


async def main() -> None:
    banner()

    async with calculator_mcp_session() as (session, tools):
        print("Tools discovered from MCP server:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        print()

        # The presenter explicitly chooses the tool and arguments.
        tool_name = "add"
        arguments = {"a": 7, "b": 5}

        print(f"Calling MCP tool: {tool_name}({arguments})")
        result = await session.call_tool(tool_name, arguments=arguments)
        print(f"Result: {tool_text(result)}")
        print()
        print("Takeaway: MCP ran a tool. No LLM was needed.")


if __name__ == "__main__":
    asyncio.run(main())
