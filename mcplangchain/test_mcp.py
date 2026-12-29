
import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

BASE_DIR = Path(__file__).resolve().parent

servers = {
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
}

async def main():
    for name, config in servers.items():
        print(f"\nTesting {name} server...")

        client = MultiServerMCPClient({name: config})

        try:
            tools = await client.get_tools()
            print("Connection successful!")

            for tool in tools:
                print("Available tool:", tool.name)

        except Exception as e:
            print("Connection failed:", repr(e))

if __name__ == "__main__":
    asyncio.run(main())
