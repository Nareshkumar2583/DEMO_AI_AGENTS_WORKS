# AI Agents — Hands-On Learning & Projects

A structured, day-by-day repository documenting hands-on AI Agent implementations using **LangChain**, **LangGraph**, **LangSmith**, **LangGraph Studio**, **Groq**, and the **Model Context Protocol (MCP)**.

---

## Repository Structure

```text
AI AGENTS/
├── 1-Basic_ChatBot/                  # Day 1: Stateful LangGraph Chatbot
│   └── 2-Basic_ChatBot.ipynb         # LangGraph + Groq + Tavily Search + MemorySaver
├── mcplangchain/                     # Day 1: Multi-Server MCP + LangGraph + Groq Agent
│   ├── client.py                     # Interactive ReAct agent connecting to MCP servers
│   ├── mathserver.py                 # FastMCP server providing math tools (add, multiply)
│   ├── weather.py                    # FastMCP server providing live weather via Open-Meteo
│   ├── test_mcp.py                   # Connectivity test script for MCP servers
│   ├── langgraph.json                # LangGraph CLI/Studio config template
│   ├── pyproject.toml                # Sub-project dependencies & metadata
│   ├── requirement.txt               # Minimal MCP/LangChain requirements
│   └── src/mcplangchain/
│       └── __init__.py
├── 3-Debugging/                      # Day 2: Advanced LangSmith Tracing & LangGraph Studio
│   ├── agent.py                      # Studio-ready LangGraph agent exported as `graph`
│   ├── debugging.ipynb               # LangSmith tracing, Mermaid graph, streaming & error debugging
│   ├── langgraph.json                # LangGraph Studio config with smith.langchain.com CORS
│   ├── skills-lock.json              # Locked LangChain agent-tracing skill metadata
│   └── .agents/skills/langchain-agent-tracing/
│       └── SKILL.md                  # LangChain agent tracing reference skill
├── .vscode/
│   └── settings.json                 # VS Code Python terminal .env auto-loading
├── src/ai_agents/
│   └── __init__.py                   # Root package entry point
├── pyproject.toml                    # Root uv workspace configuration
├── requirement.txt                   # Root Python dependencies
├── uv.lock                           # Locked dependency versions
├── .python-version                   # Python version pin (3.10)
└── .gitignore                        # Excludes .venv, .env, .langgraph_api/, __pycache__
```

---

## Day 1: Basic Chatbot & Multi-Server MCP Agent

### 1. `1-Basic_ChatBot/`
- **[`1-Basic_ChatBot/2-Basic_ChatBot.ipynb`](1-Basic_ChatBot/2-Basic_ChatBot.ipynb)**: A stateful **LangGraph Chatbot** powered by **Groq** (`ChatGroq`, `openai/gpt-oss-120b`), **Tavily Web Search** (`TavilySearch`), and **MemorySaver** checkpointing for multi-turn `thread_id` conversations.

### 2. `mcplangchain/` — Multi-Server MCP + LangGraph + Groq Agent
A **ReAct AI Agent** connecting to multiple local **MCP (Model Context Protocol)** servers over `stdio` transport:
- **[`mcplangchain/mathserver.py`](mcplangchain/mathserver.py)**: `FastMCP("MATH")` exposing `add(a, b)` and `multiply(a, b)`.
- **[`mcplangchain/weather.py`](mcplangchain/weather.py)**: `FastMCP("Weather Server")` exposing async `get_weather(city)` using Open-Meteo Geocoding & Forecast APIs via `httpx`.
- **[`mcplangchain/test_mcp.py`](mcplangchain/test_mcp.py)**: Async connectivity test for both MCP servers.
- **[`mcplangchain/client.py`](mcplangchain/client.py)**: Interactive CLI agent using `MultiServerMCPClient`, `ChatGroq`, and `langgraph.prebuilt.create_react_agent`.

---

## Day 2: Advanced LangSmith Tracing & LangGraph Studio

Day 2 focuses on **observability, interactive visual debugging, and production-style agent development** using **LangSmith** and **LangGraph Studio** (`langgraph-cli[inmem]`).

### How LangSmith & LangGraph Studio Work Together

```mermaid
flowchart LR
    Dev(["Developer"]) -->|"langgraph dev"| StudioAPI["Local LangGraph Dev Server<br/>(3-Debugging/langgraph.json)"]
    StudioAPI <-->|"CORS: smith.langchain.com"| StudioUI["LangGraph Studio UI<br/>(Visual Graph & State Inspector)"]
    StudioAPI --> Graph["3-Debugging/agent.py<br/>(Compiled StateGraph)"]
    Notebook["3-Debugging/debugging.ipynb"] --> Graph
    Graph -->|"LANGCHAIN_TRACING_V2=true"| LangSmith["LangSmith Dashboard<br/>(Traces, Latency, Tokens, Errors)"]
```

### Day 2 File Breakdown
- **[`3-Debugging/agent.py`](3-Debugging/agent.py)**  
  Exports a compiled `StateGraph(MessagesState)` named `graph` for LangGraph Studio:
  - Uses `ChatGroq` (`model="openai/gpt-oss-120b"`, `temperature=0`).
  - Defines an `add(a: float, b: float) -> float` tool wrapped in `ToolNode(tools)` with `tools_condition` routing between `llm` and `tools`.

- **[`3-Debugging/langgraph.json`](3-Debugging/langgraph.json)**  
  Configures the local LangGraph server:
  - Maps `"agent": "./agent.py:graph"` and loads environment variables from `.env`.
  - Enables CORS for `https://smith.langchain.com` so the hosted LangGraph Studio UI can connect directly to your local running server.

- **[`3-Debugging/debugging.ipynb`](3-Debugging/debugging.ipynb)**  
  Step-by-step debugging & tracing workbook covering:
  - **LangSmith Tracing Setup**: Configuring `LANGCHAIN_TRACING_V2="true"`, `LANGCHAIN_PROJECT="LangGraph-MCP-Debugging"`, and `LANGCHAIN_API_KEY` / `LANGSMITH_API_KEY`.
  - **Graph Visualization**: Rendering the `StateGraph` topology as a Mermaid diagram via `graph.get_graph().draw_mermaid()`.
  - **Node-by-Node Streaming**: Using `graph.stream(..., stream_mode="updates")` to inspect `AIMessage` outputs, `reasoning_tokens`, `prompt_tokens`, `completion_tokens`, and Groq latency metadata.
  - **Tool Error Debugging**: Raising `ValueError("Negative numbers are not allowed!")` inside `add` to observe how tool exceptions appear in Python tracebacks and LangSmith runs.
  - **High-Level Agent API**: Using `langchain.agents.create_agent` with a `send_email(to, subject, body)` tool and `system_prompt`.

- **[`3-Debugging/.agents/skills/langchain-agent-tracing/SKILL.md`](3-Debugging/.agents/skills/langchain-agent-tracing/SKILL.md)**  
  Reference skill for LangChain/LangGraph agent tracing best practices (tracked via [`3-Debugging/skills-lock.json`](3-Debugging/skills-lock.json)).

---

## How to Use LangSmith & LangGraph Studio in Your Daily Workflow

1. **Design & Export Your Graph (`agent.py`)**  
   Keep your compiled LangGraph (`graph = builder.compile()`) in a dedicated module without blocking `input()` loops so Studio can import and execute it cleanly.
2. **Start the Local Dev Server (`langgraph dev`)**  
   From `3-Debugging/`, run `uv run langgraph dev` to start the in-memory LangGraph API server and open **LangGraph Studio** in your browser (`https://smith.langchain.com`).
3. **Inspect State & Step Through Nodes in Studio**  
   Send test prompts in Studio to watch each node (`llm` → `tools` → `llm`) execute in real time, inspect `MessagesState` after every step, and replay/edit inputs without restarting your script.
4. **Trace & Debug in LangSmith**  
   With `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_PROJECT` set, every notebook run, CLI call, and Studio session logs full traces to LangSmith—allowing you to debug tool-call failures, compare prompt versions, and monitor token usage and latency.

---

## Setup & Installation

### Prerequisites
- Python **3.10+**
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`
- API Keys: **Groq** (`GROQ_API_KEY`), **LangSmith** (`LANGSMITH_API_KEY` / `LANGCHAIN_API_KEY`), and optionally **Tavily** (`TAVILY_API_KEY`)

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/Nareshkumar2583/DEMO_AI_AGENTS_WORKS.git
cd DEMO_AI_AGENTS_WORKS
uv sync
```

### 2. Configure Environment Variables
`.env` files are excluded from Git via `.gitignore` so API keys are never exposed.

- For **Day 1 (`1-Basic_ChatBot/.env`)**:
  ```env
  GROQ_API_KEY=your_groq_api_key
  TAVILY_API_KEY=your_tavily_api_key
  ```
- For **Day 1 (`mcplangchain/.env`)**:
  ```env
  GROQ_API_KEY=your_groq_api_key
  ```
- For **Day 2 (`3-Debugging/.env`)**:
  ```env
  GROQ_API_KEY=your_groq_api_key
  TAVILY_API_KEY=your_tavily_api_key
  LANGSMITH_API_KEY=your_langsmith_api_key
  LANGSMITH_ENDPOINT=https://api.smith.langchain.com
  ```

---

## Running the Projects

### Day 1 — Basic Chatbot & MCP Agent
```bash
# Test MCP servers
uv run python mcplangchain/test_mcp.py

# Run interactive MCP + LangGraph + Groq agent
uv run python mcplangchain/client.py
```
Or open [`1-Basic_ChatBot/2-Basic_ChatBot.ipynb`](1-Basic_ChatBot/2-Basic_ChatBot.ipynb) in VS Code / Jupyter.

### Day 2 — LangGraph Studio & LangSmith Debugging
```bash
cd 3-Debugging
uv run langgraph dev
```
Or open [`3-Debugging/debugging.ipynb`](3-Debugging/debugging.ipynb) to run traced graph invocations, streaming updates, and tool error experiments.

---

## Roadmap
- [x] **Day 1:** Basic LangGraph + Groq + Tavily Chatbot & Multi-Server MCP ReAct Agent (`math` + `weather`)
- [x] **Day 2:** Advanced LangSmith Tracing, Streaming/Error Debugging, and LangGraph Studio (`langgraph dev`)
- [ ] **Day 3:** Coming next!
