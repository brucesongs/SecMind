"""MCP Python SDK 1.26.0; pass the installed secmind-mcp executable as argv[1]."""

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server = StdioServerParameters(
        command=sys.argv[1],
        env={
            "SECMIND_MCP_ALLOWED_TOOLS": "search_skills,load_skill",
            "SECMIND_ALLOWED_CAPABILITIES": "layer:skill,skill:ai-asset-protection",
        },
    )
    async with (
        stdio_client(server) as (reader, writer),
        ClientSession(reader, writer) as client,
    ):
        await client.initialize()
        await client.list_tools()
        hits = await client.call_tool("search_skills", {"loadable_only": True})
        if [c["name"] for c in hits.structuredContent["items"]] != [
            "ai-asset-protection"
        ]:
            raise RuntimeError("unexpected search results")
        doc = await client.call_tool("load_skill", {"name": "ai-asset-protection"})
        print(doc.structuredContent["id"], doc.structuredContent["sha256"])


if __name__ == "__main__":
    asyncio.run(main())
