# AI Agents — Hands-On Learning & Projects

A structured, day-by-day repository documenting hands-on AI Agent implementations using **LangChain**, **LangGraph**, **Groq**, and the **Model Context Protocol (MCP)**.

> **Status:** Day 1 is complete and documented below. **Day 2** will be added next!

---

## Repository Structure

```text
AI AGENTS/
├── 1-Basic_ChatBot/
│   ├── 1-basicchatbot.pynb       # Starter placeholder file
│   └── 2-Basic_ChatBot.ipynb     # Basic chatbot Jupyter notebook template
├── mcplangchain/                 # Day 1: Multi-Server MCP + LangGraph + Groq Agent
│   ├── client.py                 # Interactive ReAct agent connecting to MCP servers
│   ├── mathserver.py             # FastMCP server providing math tools (add, multiply)
│   ├── weather.py                # FastMCP server providing live weather via Open-Meteo
│   ├── test_mcp.py               # Connectivity test script for MCP servers
│   ├── pyproject.toml            # Sub-project dependencies & metadata
│   ├── requirement.txt           # Minimal MCP/LangChain requirements
│   └── src/mcplangchain/
│       └── __init__.py
├── src/ai_agents/
│   └── __init__.py               # Root package entry point
├── pyproject.toml                # Root uv workspace configuration
├── requirement.txt               # Root Python dependencies
├── uv.lock                       # Locked dependency versions
├── .python-version               # Python version pin
└── .gitignore                    # Excludes .venv, .env, __pycache__, etc.
```

---

## Day 1 Content Overview

### 1. `1-Basic_ChatBot/`
- **[`1-Basic_ChatBot/2-Basic_ChatBot.ipynb`](1-Basic_ChatBot/2-Basic_ChatBot.ipynb)**: A stateful **LangGraph Chatbot** powered by **Groq** (`ChatGroq`), **Tavily Web Search** (`TavilySearch`), and **MemorySaver** checkpointing for multi-turn conversations. Reads `GROQ_API_KEY` and `TAVILY_API_KEY` from `1-Basic_ChatBot/.env`.

### 2. `mcplangchain/` — Multi-Server MCP + LangGraph + Groq Agent
A complete, working **ReAct AI Agent** that connects to multiple local **MCP (Model Context Protocol)** servers over `stdio` transport and uses **Groq** (`ChatGroq`) for reasoning and tool calling.

#### Architecture

```mermaid
flowchart LR
    User(["User (CLI)"]) <--> Agent["client.py<br/>LangGraph ReAct Agent + ChatGroq"]
    Agent <--> MCP["MultiServerMCPClient<br/>(stdio transport)"]
    MCP <--> Math["mathserver.py<br/>FastMCP: add, multiply"]
    MCP <--> Weather["weather.py<br/>FastMCP: get_weather"]
    Weather <--> OpenMeteo["Open-Meteo APIs<br/>(Geocoding & Forecast)"]
```

#### File Breakdown
- **[`mcplangchain/mathserver.py`](mcplangchain/mathserver.py)**  
  A `FastMCP("MATH")` server running over `stdio` transport that exposes two tools:
  - `add(a: int, b: int) -> int` — Adds two integers.
  - `multiply(a: int, b: int) -> int` — Multiplies two integers.

- **[`mcplangchain/weather.py`](mcplangchain/weather.py)**  
  A `FastMCP("Weather Server")` running over `stdio` transport that exposes:
  - `get_weather(city: str) -> str` — Asynchronous tool using `httpx.AsyncClient` to:
    1. Resolve city coordinates via `https://geocoding-api.open-meteo.com/v1/search`.
    2. Fetch current `temperature_2m` (°C), `relative_humidity_2m` (%), and `wind_speed_10m` (km/h) from `https://api.open-meteo.com/v1/forecast`.

- **[`mcplangchain/test_mcp.py`](mcplangchain/test_mcp.py)**  
  A standalone async test script that initializes `MultiServerMCPClient` for both the `math` and `weather` servers and prints the discovered tool names to verify connectivity.

- **[`mcplangchain/client.py`](mcplangchain/client.py)**  
  The main interactive CLI application:
  - Loads `GROQ_API_KEY` from `mcplangchain/.env` via `python-dotenv`.
  - Initializes `ChatGroq` (`model="openai/gpt-oss-120b"`, `temperature=0`).
  - Connects to both `mathserver.py` and `weather.py` using `MultiServerMCPClient`.
  - Builds a LangGraph ReAct agent with `langgraph.prebuilt.create_react_agent`.
  - Maintains conversation history across turns in a `messages` list until the user types `exit` or `quit`.

---

## Setup & Installation

### Prerequisites
- Python **3.10+**
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`
- A **Groq API Key** (from [console.groq.com](https://console.groq.com/))

### 1. Clone the Repository
```bash
git clone https://github.com/Nareshkumar2583/DEMO_AI_AGENTS_WORKS.git
cd DEMO_AI_AGENTS_WORKS
```

### 2. Install Dependencies

**Using `uv` (recommended):**
```bash
uv sync
```

**Or using `pip`:**
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirement.txt
pip install -r mcplangchain/requirement.txt
```

### 3. Configure Environment Variables
`.env` files are intentionally excluded from Git via `.gitignore` so API keys are never exposed.

Create a `.env` file inside `mcplangchain/`:
```env
GROQ_API_KEY=your_groq_api_key_here
```

---

## Running Day 1

### Step 1: Test MCP Servers
Verify that both `math` and `weather` MCP servers start and expose their tools:
```bash
uv run python mcplangchain/test_mcp.py
```
Expected output lists `add`, `multiply`, and `get_weather`.

### Step 2: Run the Interactive MCP + LangGraph Agent
```bash
uv run python mcplangchain/client.py
```

Example prompts you can try:
- `"What is 24 multiplied by 17, plus 100?"`
- `"What is the current weather in Chennai?"`
- `"Check the weather in Tokyo and multiply the temperature by 2."`

Type `exit` or `quit` to end the session.

---

## Roadmap
- [x] **Day 1:** Workspace setup, Basic Chatbot structure, and Multi-Server MCP + LangGraph + Groq ReAct Agent (`math` + `weather` tools)
- [ ] **Day 2:** Coming soon!
