
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\n========== MCP CONNECTION ==========")
            print("Connected successfully")

            # Discover tools
            tools = await session.list_tools()

            print("\n========== DISCOVERED TOOLS ==========")
            for tool in tools.tools:
                print(f"\nTool: {tool.name}")
                print("Input Schema:", tool.inputSchema)

            # Discover resources
            resources = await session.list_resources()

            print("\n========== DISCOVERED RESOURCES ==========")
            for resource in resources.resources:
                print(resource.uri)

            # Tool 1
            print("\n========== TOOL 1: LIST COURSES ==========")
            result = await session.call_tool(
                "list_courses", {}
            )
            print(result.content)

            # Tool 2
            print("\n========== TOOL 2: GET COURSE ==========")
            result = await session.call_tool(
                "get_course",
                {"course_id": 1}
            )
            print(result.content)

            # Tool 3
            print("\n========== TOOL 3: TRAINING SUMMARY ==========")
            result = await session.call_tool(
                "get_training_summary", {}
            )
            print(result.content)

            # Resource 1
            print("\n========== RESOURCE 1: TRAINING INFO ==========")
            result = await session.read_resource(
                "training://info"
            )
            print(result.contents)

            # Resource 2
            print("\n========== RESOURCE 2: COURSE CATALOG ==========")
            result = await session.read_resource(
                "training://courses"
            )
            print(result.contents)
            
            
            # FAILURE TEST 1: Invalid course ID
            print("\n========== FAILURE TEST 1 ==========")

            try:
                result = await session.call_tool(
                    "get_course",
                    {"course_id": -1}
                )
                print("Error returned:", result.isError)
                print(result.content)

            except Exception as e:
                print("Safely rejected:", str(e))

            # FAILURE TEST 2: Unavailable course
            print("\n========== FAILURE TEST 2 ==========")

            result = await session.call_tool(
                "get_course",
                {"course_id": 999}
            )

            print(result.content)

            # FAILURE TEST 3: Unavailable resource
            print("\n========== FAILURE TEST 3 ==========")

            try:
                result = await session.read_resource(
                    "training://missing"
                )
                print(result.contents)

            except Exception as e:
                print("Resource unavailable:", str(e))



if __name__ == "__main__":
    asyncio.run(main())
