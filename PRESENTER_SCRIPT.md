# Presenter script — MCP with / without LLM

Use this as speaker notes during the session.

---

## Opening (2 min)

> "MCP — Model Context Protocol — is often explained only inside AI tools like Cursor or Claude. Today we'll separate two ideas:
>
> 1. **MCP** = a standard protocol to list and call tools  
> 2. **LLM** = an optional component that can *decide* which tool to use  
>
> MCP does **not** require an LLM."

---

## Part A — The MCP server (3 min)

Open: `mcp_server/calculator_server.py`

Talking points:

- Three tools: `add`, `multiply`, `celsius_to_fahrenheit`
- `@mcp.tool()` registers name, description, and JSON schema automatically
- Server runs as a separate process (stdio) — like a microservice for tools
- **Analogy:** MCP server = a menu; each tool = a dish the kitchen can make

---

## Part B — Demo 1: No LLM, direct call (3 min)

Run: `python demo_01_no_llm_direct\run.py`

Talking points:

- Client discovers tools via `list_tools()`
- We **hard-code** `add` with `{a: 7, b: 5}`
- Result comes back through MCP — no model anywhere
- **Compare:** This is like `requests.post("/api/add", json={...})` but standardized

**Ask the room:** "Who decided which function to run?" → **We did.**

---

## Part C — Demo 2: No LLM, rules = function calling (4 min)

Run: `python demo_02_no_llm_rules\run.py`

Open: `parse_to_tool_call()` in `demo_02_no_llm_rules/run.py`

Talking points:

- User types natural language
- **Rules** (regex, keywords) map text → tool name + arguments
- Same MCP server as Demo 1 — only the caller logic changed
- This is how "function calling" worked before LLMs: brittle but explicit

**Compare table on whiteboard:**

```
User text  →  [ DECISION LAYER ]  →  MCP  →  tool
Demo 1:         your code (fixed)
Demo 2:         rules / parser
Demo 3:         Ollama LLM
```

**Ask the room:** "Is MCP doing the thinking?" → **No. MCP only transports the call.**

---

## Part D — Demo 3: Ollama + MCP (5 min)

Prereq: `ollama serve` and model pulled.

Run: `python demo_03_with_ollama\run.py`

Open: loop in `demo_03_with_ollama/run.py` where:

1. MCP tools are converted to Ollama JSON schemas
2. Ollama returns `tool_calls`
3. Client runs `session.call_tool(...)`
4. Result goes back to Ollama for a natural-language answer

Talking points:

- LLM never executes Python on the server — it only **requests** a tool
- MCP is the **hands**; Ollama is the **brain** (optional)
- Same pattern in Cursor: the IDE's agent uses MCP to reach filesystem, docs, etc.

**Ask the room:** "Could we delete Ollama and still use MCP?" → **Yes — Demos 1 and 2 proved it.**

---

## Closing (2 min)

Three takeaways:

1. **MCP ≠ AI** — it's a protocol for tools (resources, prompts, tools)
2. **LLM + MCP** — model plans; MCP executes (separation of concerns)
3. **Portability** — one MCP server can serve scripts, IDEs, and agents

Optional demo: show Cursor MCP settings or Claude Desktop config pointing at a server.

---

## FAQ snippets

**Q: Is MCP just function calling?**  
A: Function calling is the *idea*. MCP is a *standard wire format and lifecycle* so any client can talk to any server.

**Q: Do I need an LLM to build an MCP server?**  
A: No. You need a server process and a client. The LLM is one possible client brain.

**Q: Why stdio?**  
A: Simplest for local demos — parent process spawns server as subprocess. HTTP is fine for remote.

**Q: Which Ollama models support tools?**  
A: Llama 3.1+, Qwen 2.5+, Mistral variants — check Ollama model cards.
