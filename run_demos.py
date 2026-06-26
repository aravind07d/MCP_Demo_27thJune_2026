"""
Run any demo from one menu (useful during live sessions).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DEMOS = {
    "1": ("MCP without LLM — direct call", ROOT / "demo_01_no_llm_direct" / "run.py"),
    "2": ("MCP without LLM — rules (function calling)", ROOT / "demo_02_no_llm_rules" / "run.py"),
    "3": ("MCP + Ollama (local LLM)", ROOT / "demo_03_with_ollama" / "run.py"),
}


def main() -> None:
    print()
    print("MCP Teaching Demos")
    print("-" * 40)
    for key, (label, _) in DEMOS.items():
        print(f"  {key}. {label}")
    print("  q. Quit")
    print()

    choice = input("Select demo: ").strip().lower()
    if choice in ("q", "quit", "exit"):
        return

    if choice not in DEMOS:
        print("Invalid choice.")
        sys.exit(1)

    _, script = DEMOS[choice]
    subprocess.run([sys.executable, str(script)], check=False)


if __name__ == "__main__":
    main()
