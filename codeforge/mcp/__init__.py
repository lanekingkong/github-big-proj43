"""
CodeForge MCP Server

MCP (Model Context Protocol) server implementation for CodeForge.
Exposes CodeForge capabilities as MCP tools that AI agents can use
to interact with the codebase knowledge graph, compress context,
and orchestrate skills.

Standards: MCP Protocol Version 2024-11-05
"""

from __future__ import annotations

from codeforge.mcp.server import CodeForgeMCPServer
from codeforge.mcp.tools import (
    graph_tools,
    compressor_tools,
    orchestrator_tools,
    scanner_tools,
    ALL_MCP_TOOLS,
)

__all__ = [
    "CodeForgeMCPServer",
    "graph_tools",
    "compressor_tools",
    "orchestrator_tools",
    "scanner_tools",
    "ALL_MCP_TOOLS",
]
