# MCP Teaching Demo — MCP with and without an LLM

A **minimal** hands-on demo to explain Model Context Protocol (MCP) to learners.

## The one sentence to remember

**MCP is a standard way to expose and call tools. An LLM is optional — it can decide *which* tool to call, but MCP itself is just the protocol.**

## What is in this repo?

| Folder | What it shows | LLM? |
|--------|---------------|------|
| `mcp_server/` | Tiny calculator MCP server (add, multiply, temperature) | No |
| `demo_01_no_llm_direct/` | Your code calls a tool by name | No |
| `demo_02_no_llm_rules/` | Rules map user text → tool call (classic function calling) | No |
| `demo_03_with_ollama/` | Ollama picks the tool; MCP executes it | Yes (local) |

## Architecture (show this diagram in class)

```mermaid
flowchart LR
    subgraph noLLM ["Without LLM (Demos 1 & 2)"]
        App1[Your App / Rules]
        MCP1[MCP Client]
        Srv1[MCP Server]
        App1 -->|"you choose tool + args"| MCP1 --> Srv1
    end

    subgraph withLLM ["With LLM (Demo 3)"]
        User[User question]
        Ollama[Ollama local LLM]
        MCP2[MCP Client]
        Srv2[MCP Server]
        User --> Ollama
        Ollama -->|"model chooses tool + args"| MCP2 --> Srv2
        Srv2 --> MCP2 --> Ollama
        Ollama --> User
    end
```

### Do you need to start the MCP server in a terminal?

**No — not for these demos.**

Each demo uses **stdio transport**. When you run e.g. `python demo_01_no_llm_direct\run.py`, the MCP client **automatically spawns** `calculator_server.py` as a child process, talks to it over stdin/stdout pipes, and stops it when the demo ends.

```text
You run demo script
       |
       v
MCP Client (stdio)  --spawns-->  python mcp_server/calculator_server.py
       |                                    |
       |<---- MCP messages over pipes ----->|
       v
Demo ends  -->  server process stops
```

| Scenario | Who starts the server? |
|----------|------------------------|
| These demos (stdio) | **Client auto-starts it** (`shared/mcp_client.py`) |
| Cursor / Claude Desktop | **IDE auto-starts it** from MCP config |
| HTTP transport (optional extension) | **You** run the server on a port; client connects via URL |

You only need a separate terminal for **Ollama** in Demo 3 (`ollama serve`), not for the MCP server.

### Three files, three roles

```text
+------------------+     +-------------------+     +----------------------+
|  demo_*/run.py   |     | shared/mcp_client |     | calculator_server.py |
|  (application)   |---->| (client helper)   |---->| (MCP server)         |
|                  |     |                   |     |                      |
| WHO picks the    |     | HOW to connect    |     | WHAT tools exist     |
| tool to call     |     | and call tools    |     | and run them         |
+------------------+     +-------------------+     +----------------------+
   Demo 1: your code         spawns server            add(), multiply(), ...
   Demo 2: rules
   Demo 3: Ollama
```

| File | Role |
|------|------|
| `mcp_server/calculator_server.py` | **Server** — defines tools with `@mcp.tool()` and executes them |
| `shared/mcp_client.py` | **Client helper** — spawns server, opens session, lists tools, formats results |
| `demo_*/run.py` | **Decision layer** — your code, rules, or Ollama chooses which tool to call |

### What `shared/mcp_client.py` does

| Function | Purpose |
|----------|---------|
| `server_params()` | Tells the client how to launch the server (`python calculator_server.py`) |
| `calculator_mcp_session()` | Connects to the server, runs MCP handshake, returns `session` + tool list |
| `tool_text()` | Turns MCP tool results into a simple string for printing (e.g. `12`) |
| `mcp_tools_to_ollama_schemas()` | Converts MCP tool schemas into Ollama format (Demo 3 only) |

Demos stay small because they import this shared connector instead of repeating connection code.

## Demo 1 vs Demo 2 — exact differences

Both demos use the **same MCP server**, the **same** `calculator_mcp_session()`, and **no LLM**. The only difference is **who decides which tool to call and with what arguments**.

### Side-by-side

| | **Demo 1** (`demo_01_no_llm_direct`) | **Demo 2** (`demo_02_no_llm_rules`) |
|---|--------------------------------------|-------------------------------------|
| **Teaching goal** | MCP works with zero intelligence | "Function calling" before LLMs |
| **Input** | None — values hard-coded in source | Natural-language strings |
| **Decision logic** | You write `tool_name` and `arguments` directly | `parse_to_tool_call()` — regex + keywords |
| **Number of tool calls** | 1 | 3 (loop over example questions) |
| **Extra code** | None | `parse_to_tool_call()` (~20 lines) |
| **LLM?** | No | No |
| **MCP layer** | `session.call_tool()` + `tool_text()` | **Identical** |

### Flow comparison

```text
DEMO 1                              DEMO 2
------                              ------

(no user input)                     "What is 7 plus 5?"
       |                                    |
       v                                    v
tool_name = "add"                   parse_to_tool_call()
arguments = {a: 7, b: 5}                  |
       |                            regex: 7, 5 + "plus"
       |                                  |
       |                            ("add", {a: 7, b: 5})
       |                                    |
       +----------------+-------------------+
                        v
              session.call_tool(...)     <-- SAME from here
                        v
              calculator_server.py       <-- SAME server
                        v
                     result: 12
```

### What is the same vs different

| Layer | Demo 1 | Demo 2 | Same? |
|-------|--------|--------|-------|
| MCP server | `calculator_server.py` | `calculator_server.py` | Yes |
| Client helper | `shared/mcp_client.py` | `shared/mcp_client.py` | Yes |
| Tool call | `session.call_tool(name, args)` | `session.call_tool(name, args)` | Yes |
| Decision layer | Hard-coded in `main()` | Rules in `parse_to_tool_call()` | **No** |

### Concrete example: "What is 7 plus 5?"

| Demo | How it reaches `add(7, 5)` |
|------|----------------------------|
| **Demo 1** | Does **not** use this question. Code already says `tool_name = "add"` and `arguments = {"a": 7, "b": 5}`. |
| **Demo 2** | Rules extract numbers `7`, `5`, see keyword `"plus"` → return `("add", {"a": 7, "b": 5})`. |

After that, both demos execute the **exact same MCP call**.

### Analogy for learners

| Demo | Real-world analogy |
|------|-------------------|
| **Demo 1** | Calling a REST API when you already know the endpoint and JSON body |
| **Demo 2** | A simple chatbot with `if/else` that maps user text to an API call |
| **Demo 3** | Same as Demo 2, but Ollama replaces the `if/else` block |

**Demo 3** only swaps `parse_to_tool_call()` for **Ollama** — the MCP layer stays unchanged.


| Concept | Who decides the tool? | What MCP adds |
|---------|----------------------|---------------|
| Plain function call | Your code | Nothing — you call `add(7, 5)` directly |
| Function calling (API style) | Your rules or an LLM | A JSON schema + name; still app-specific |
| **MCP** | Anyone (you, rules, or LLM) | **Standard protocol** — same server works in Cursor, Claude, custom apps |
| **MCP + Ollama** | Local LLM | LLM plans; MCP executes in a separate process |

**Key teaching moment:** Demo 2 and Demo 3 call the **same** MCP server. Only the *decision layer* changes (rules vs Ollama).

## Setup

```powershell
cd c:\Aravind\Knowledge\AI\27thJune_Demo_MCP
python -m pip install -r requirements.txt
```

For Demo 3 only:

```powershell
ollama serve
ollama pull llama3.2
# optional: set a different model
$env:OLLAMA_MODEL = "qwen2.5:7b"
```

## Run the demos (recommended order)

```powershell
# 1 — Direct MCP call (no intelligence)
python demo_01_no_llm_direct\run.py

# 2 — Rules instead of LLM (function-calling analogy)
python demo_02_no_llm_rules\run.py

# 3 — Ollama chooses tools; MCP runs them
python demo_03_with_ollama\run.py

# Or use the menu
python run_demos.py
```

## Suggested 15-minute live script

1. **Show the server** (`mcp_server/calculator_server.py`) — three `@mcp.tool()` functions.  
   Say: *"This is the capability. MCP advertises it with a standard schema."*

2. **Run Demo 1** — point at the hard-coded `add(7, 5)`.  
   Say: *"No AI. I chose the tool. MCP is like a universal remote for tools."*

3. **Run Demo 2** — same server, but regex/rules pick the tool.  
   Say: *"This is what we did before LLMs — function calling with hand-written logic."*

4. **Run Demo 3** — Ollama reads tool list from MCP and chooses.  
   Say: *"The LLM is the planner. MCP is the executor. You can use MCP in CI, scripts, or IDEs without any model."*

5. **Close** — open Cursor MCP settings or mention Claude Desktop: same server, different hosts.

## Files to open in the IDE while presenting

- `mcp_server/calculator_server.py` — what tools are
- `shared/mcp_client.py` — how clients connect (stdio)
- `demo_02_no_llm_rules/run.py` — `parse_to_tool_call()` vs LLM
- `demo_03_with_ollama/run.py` — Ollama `tool_calls` → `session.call_tool()`

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Demo 3 connection error | Start Ollama: `ollama serve` |
| Model not found | `ollama pull llama3.2` |
| MCP import error | `pip install "mcp>=1.27,<2"` |
| Tool model ignores tools | Use a tool-capable model (Llama 3.1+, Qwen 2.5+) |

## Optional extensions (after the basic demo)

- Add HTTP transport to the server for remote clients
- Plug the same server into Cursor via MCP config
- Add a fourth demo: MCP Inspector (`npx @modelcontextprotocol/inspector`)
