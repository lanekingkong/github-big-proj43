"""
Example 4: MCP Server Quickstart

Demonstrates starting the CodeForge MCP server for AI agent integration.

Usage:
    # Stdio mode (for Claude Desktop / Cursor)
    python examples/mcp_server_demo.py

    # SSE mode (for HTTP clients)
    python examples/mcp_server_demo.py --mode sse --port 8080
"""

import asyncio
import argparse
from codeforge.mcp.server import CodeForgeMCPServer


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="stdio", choices=["stdio", "sse"])
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    print(f"Starting CodeForge MCP Server in {args.mode} mode...")
    server = CodeForgeMCPServer()
    await server.initialize()

    if args.mode == "sse":
        await server.run_sse(port=args.port)
    else:
        print("MCP Server ready for stdio communication.")
        print("Configure your MCP client with:")
        print('  "mcpServers": {')
        print('    "codeforge": {')
        print('      "command": "python",')
        print('      "args": ["-m", "codeforge.mcp.server"]')
        print("    }")
        print("  }")
        await server.run_stdio()


if __name__ == "__main__":
    asyncio.run(main())
