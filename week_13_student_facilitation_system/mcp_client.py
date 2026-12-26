"""MCP client: starts the server and calls its tools."""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_path = Path(__file__).parent / "mcp_server.py"
    server_params = StdioServerParameters(
        command=sys.executable, args=[str(server_path)])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Available MCP tools:")
            for tool in tools.tools:
                print("-", tool.name, ":", tool.description)

            checks = [
                ("check_prerequisites", {
                 "student_id": "S101", "course_id": "CS401"}),
                ("check_prerequisites", {
                 "student_id": "S102", "course_id": "CS401"}),
                ("check_restrictions", {"student_id": "S103"}),
                ("check_availability", {"course_id": "CS402"}),
            ]
            print("\nTool results:")
            for name, args in checks:
                result = await session.call_tool(name, args)
                print(name, args, "->", result.content[0].text)


asyncio.run(main())
