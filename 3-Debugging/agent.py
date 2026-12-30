
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, START, MessagesState

load_dotenv()

# Groq model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

# Tool
@tool
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b

tools = [add]

# Bind tools
llm_with_tools = llm.bind_tools(tools)

# LLM node
def call_llm_model(state: MessagesState):
    return {
        "messages": [
            llm_with_tools.invoke(state["messages"])
        ]
    }

# Build graph
builder = StateGraph(MessagesState)

builder.add_node("llm", call_llm_model)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "llm")

builder.add_conditional_edges(
    "llm",
    tools_condition
)

builder.add_edge("tools", "llm")

# Export compiled graph for Studio
graph = builder.compile()
