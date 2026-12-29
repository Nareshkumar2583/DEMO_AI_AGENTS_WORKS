
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load API key
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

# Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=api_key,
    temperature=0
)

# MCP server configuration
client = MultiServerMCPClient({
    "math": {
        "transport": "stdio",
        "command": sys.executable,
        "args": [str(BASE_DIR / "mathserver.py")]
    },
    "weather": {
        "transport": "stdio",
        "command": sys.executable,
        "args": [str(BASE_DIR / "weather.py")]
    }
})


async def main():

    print("\nConnecting to MCP servers...")

    try:
        tools = await client.get_tools()

        print("\nMCP tools connected:")

        for tool in tools:
            print("-", tool.name)

        # Create AI agent
        agent = create_react_agent(
            model=llm,
            tools=tools
        )

        print("\n" + "=" * 45)
        print("       GROQ + LANGGRAPH + MCP")
        print("=" * 45)
        print("Math and Weather tools are ready.")
        print("Type 'exit' to stop.")

        messages = []

        while True:

            question = input("\nYou: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("Assistant: Goodbye!")
                break

            if not question:
                continue

            messages.append(HumanMessage(content=question))

            try:
                response = await agent.ainvoke({
                    "messages": messages
                })

                messages = response["messages"]

                print("\nAssistant:", messages[-1].content)

            except Exception as e:
                print("\nAgent error:", repr(e))

    except Exception as e:
        print("\nMCP connection error:", repr(e))


if __name__ == "__main__":
    asyncio.run(main())
