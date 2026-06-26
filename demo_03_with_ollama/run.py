"""
DEMO 3 — MCP with a local LLM (Ollama)

Teaching point:
  The LLM decides WHICH tool to call and with WHAT arguments.
  MCP still executes the tool — the model does not run the code directly.

  User text  -->  Ollama (tool choice)  -->  MCP client  -->  MCP server

Prerequisites:
  1. Ollama running:  ollama serve
  2. A tool-capable model pulled, e.g.:
       ollama pull llama3.2
     or:
       ollama pull qwen2.5:7b
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.mcp_client import (
    calculator_mcp_session,
    mcp_tools_to_ollama_schemas,
    tool_text,
)

DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:latest")


def banner(model: str) -> None:
    print("=" * 60)
    print("DEMO 3: MCP + local LLM (Ollama)")
    print("=" * 60)
    print()
    print("Flow:  User text  -->  Ollama  -->  MCP tool call  -->  Ollama answer")
    print(f"Model: {model}")
    print("Who picks the tool?  THE LLM.")
    print("LLM involved?        YES (local via Ollama)")
    print()


async def run_with_ollama(session, tools, user_text: str, model: str) -> None:
    try:
        from ollama import chat
    except ImportError as exc:
        raise SystemExit("Install ollama: pip install ollama") from exc

    ollama_tools = mcp_tools_to_ollama_schemas(tools)
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant with calculator tools. "
                "Use a tool when math or unit conversion is needed."
            ),
        },
        {"role": "user", "content": user_text},
    ]

    print(f'User: "{user_text}"')
    response = chat(model=model, messages=messages, tools=ollama_tools)
    assistant_message = response.message
    messages.append(assistant_message)

    if not assistant_message.tool_calls:
        print(f"Ollama answered directly (no tool): {assistant_message.content}")
        print()
        return

    for call in assistant_message.tool_calls:
        tool_name = call.function.name
        arguments = call.function.arguments
        if isinstance(arguments, str):
            arguments = json.loads(arguments)

        print(f"Ollama chose MCP tool: {tool_name}({arguments})")
        mcp_result = await session.call_tool(tool_name, arguments=arguments)
        tool_output = tool_text(mcp_result)
        print(f"MCP tool returned: {tool_output}")

        messages.append(
            {
                "role": "tool",
                "tool_name": tool_name,
                "content": tool_output,
            }
        )

    final = chat(model=model, messages=messages, tools=ollama_tools)
    print(f"Ollama final answer: {final.message.content}")
    print()


async def main() -> None:
    model = DEFAULT_MODEL
    banner(model)

    examples = [
        "What is 7 plus 5?",
        "Can you multiply 6 and 8 for me?",
        "Convert 100 degrees celsius to fahrenheit",
    ]

    async with calculator_mcp_session() as (session, tools):
        print("MCP tools exposed to Ollama:")
        for tool in tools:
            print(f"  - {tool.name}")
        print()

        for user_text in examples:
            try:
                await run_with_ollama(session, tools, user_text, model)
            except Exception as exc:
                print(f"Ollama demo failed: {exc}")
                print("Make sure Ollama is running (ollama serve) and the model is pulled.")
                break

        print("Takeaway: LLM chooses the tool; MCP runs it. MCP does not require an LLM.")


if __name__ == "__main__":
    asyncio.run(main())
