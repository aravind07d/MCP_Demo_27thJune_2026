"""
DEMO 2 — MCP without an LLM (rule-based "function calling")

Teaching point:
  Before LLMs, apps used rules/parsers to map user text to function calls.
  MCP still works the same way — it is just the wire format to the tool.

  User text  -->  YOUR rules  -->  MCP tool call  -->  result

Compare with Demo 3 where Ollama replaces the rules block.
"""

from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.mcp_client import calculator_mcp_session, tool_text


def banner() -> None:
    print("=" * 60)
    print("DEMO 2: MCP without LLM - rule-based function calling")
    print("=" * 60)
    print()
    print("Flow:  User text  -->  if/else rules  -->  MCP tool  -->  result")
    print("Who picks the tool?  SIMPLE RULES (regex / keywords).")
    print("LLM involved?        NO")
    print()


def parse_to_tool_call(user_text: str) -> tuple[str, dict] | None:
    """Map natural-ish language to a tool name + arguments using rules only."""
    text = user_text.lower().strip()

    temp_match = re.search(r"convert\s+(-?\d+(?:\.\d+)?)\s*c(?:elsius)?\s+to\s+f", text)
    if temp_match or "celsius" in text and "fahrenheit" in text:
        celsius = float(temp_match.group(1)) if temp_match else 25.0
        return "celsius_to_fahrenheit", {"celsius": celsius}

    numbers = [int(n) for n in re.findall(r"-?\d+", text)]
    if len(numbers) >= 2:
        a, b = numbers[0], numbers[1]
        if any(word in text for word in ("multiply", "times", "product", "*")):
            return "multiply", {"a": a, "b": b}
        if any(word in text for word in ("add", "plus", "sum", "+")):
            return "add", {"a": a, "b": b}

    return None


async def main() -> None:
    banner()

    examples = [
        "What is 7 plus 5?",
        "Multiply 6 times 8",
        "Convert 100 celsius to fahrenheit",
    ]

    async with calculator_mcp_session() as (session, tools):
        print("Available MCP tools:", ", ".join(t.name for t in tools))
        print()

        for user_text in examples:
            print(f'User: "{user_text}"')
            decision = parse_to_tool_call(user_text)
            if decision is None:
                print("Rules could not map this to a tool.")
                print()
                continue

            tool_name, arguments = decision
            print(f"Rules decided: {tool_name}({arguments})")
            result = await session.call_tool(tool_name, arguments=arguments)
            print(f"Answer: {tool_text(result)}")
            print()

        print("Takeaway: This is classic function calling. MCP is only the transport.")


if __name__ == "__main__":
    asyncio.run(main())
