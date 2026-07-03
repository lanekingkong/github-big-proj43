"""
CodeForge MCP Server Implementation

Standards-compliant MCP server that bridges CodeForge's capabilities
with MCP-compatible AI agents (Claude Desktop, Cursor, Continue, etc.)

Supports:
- Resource exposure (knowledge graph data, scan reports)
- Tool exposure (search, compress, orchestrate, scan)
- Prompt exposure (skill documentation)
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any

from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine
from codeforge.mcp.tools import ALL_MCP_TOOLS


logger = logging.getLogger(__name__)


class CodeForgeMCPServer:
    """
    MCP Server for CodeForge.

    Usage:
        server = CodeForgeMCPServer()
        await server.initialize()
        await server.run_stdio()  # For Claude Desktop integration
        # Or
        await server.run_sse(port=8080)  # For HTTP/SSE clients
    """

    PROTOCOL_VERSION = "2024-11-05"
    SERVER_NAME = "codeforge"
    SERVER_VERSION = "0.1.0"

    def __init__(self, config: CodeForgeConfig | None = None) -> None:
        self.config = config or CodeForgeConfig()
        self.engine: CodeForgeEngine | None = None

    async def initialize(self) -> None:
        """Initialize the MCP server and underlying engine."""
        self.engine = CodeForgeEngine(self.config)
        await self.engine.initialize()
        logger.info("MCP Server initialized for project: %s", self.config.project_name)

    async def handle_request(self, request: dict) -> dict:
        """Handle an MCP JSON-RPC request."""
        method = request.get("method", "")
        params = request.get("params", {})
        req_id = request.get("id")

        try:
            if method == "initialize":
                return self._response(req_id, self._handle_initialize(params))
            elif method == "tools/list":
                return self._response(req_id, {"tools": self._get_tool_list()})
            elif method == "tools/call":
                return self._response(req_id, await self._handle_tool_call(params))
            elif method == "resources/list":
                return self._response(req_id, {"resources": self._get_resource_list()})
            elif method == "resources/read":
                return self._response(req_id, await self._handle_resource_read(params))
            elif method == "prompts/list":
                return self._response(req_id, {"prompts": self._get_prompt_list()})
            elif method == "prompts/get":
                return self._response(req_id, self._handle_prompt_get(params))
            elif method == "notifications/initialized":
                return {}  # No response for notifications
            else:
                return self._error(req_id, -32601, f"Method not found: {method}")
        except Exception as e:
            logger.exception("Error handling request: %s", method)
            return self._error(req_id, -32603, str(e))

    def _handle_initialize(self, params: dict) -> dict:
        """Handle initialize request."""
        return {
            "protocolVersion": self.PROTOCOL_VERSION,
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {"subscribe": False, "listChanged": False},
                "prompts": {"listChanged": False},
            },
            "serverInfo": {
                "name": self.SERVER_NAME,
                "version": self.SERVER_VERSION,
            },
        }

    async def _handle_tool_call(self, params: dict) -> dict:
        """Handle tool call request."""
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})

        # Find and execute the tool
        for tool in ALL_MCP_TOOLS:
            if tool["name"] == tool_name:
                result = await tool["handler"](self.engine, arguments)
                return {
                    "content": [
                        {"type": "text", "text": json.dumps(result, indent=2, default=str)}
                    ]
                }

        return {"content": [{"type": "text", "text": f"Tool not found: {tool_name}"}]}

    async def _handle_resource_read(self, params: dict) -> dict:
        """Handle resource read request."""
        uri = params.get("uri", "")

        if uri == "codeforge://graph/summary":
            if not self.engine or not self.engine.status.graph_loaded:
                return {"contents": [{"uri": uri, "text": "Graph not loaded"}]}
            summary = await self.engine.graph.get_architecture_summary()
            return {"contents": [{"uri": uri, "text": json.dumps(summary, indent=2)}]}

        return {"contents": [{"uri": uri, "text": "Resource not found"}]}

    def _handle_prompt_get(self, params: dict) -> dict:
        """Handle prompt get request."""
        prompt_name = params.get("name", "")
        from codeforge.skills.loader import SkillLoader

        if prompt_name in SkillLoader.BUILTIN_SKILLS:
            doc = SkillLoader.load_skill_doc(prompt_name)
            return {
                "description": f"Skill documentation for: {prompt_name}",
                "messages": [
                    {"role": "user", "content": {"type": "text", "text": doc}}
                ],
            }

        return {
            "description": "Prompt not found",
            "messages": [
                {"role": "user", "content": {"type": "text", "text": f"No prompt: {prompt_name}"}}
            ],
        }

    def _get_tool_list(self) -> list[dict]:
        """Get all registered MCP tools."""
        return [
            {
                "name": t["name"],
                "description": t["description"],
                "inputSchema": t["inputSchema"],
            }
            for t in ALL_MCP_TOOLS
        ]

    def _get_resource_list(self) -> list[dict]:
        """Get all available MCP resources."""
        return [
            {
                "uri": "codeforge://graph/summary",
                "name": "Knowledge Graph Summary",
                "description": "Architecture summary of the indexed codebase",
                "mimeType": "application/json",
            },
            {
                "uri": "codeforge://graph/dead-code",
                "name": "Dead Code Report",
                "description": "List of functions/classes with zero inbound calls",
                "mimeType": "application/json",
            },
            {
                "uri": "codeforge://compressor/stats",
                "name": "Compression Statistics",
                "description": "Statistics about the compression cache",
                "mimeType": "application/json",
            },
        ]

    def _get_prompt_list(self) -> list[dict]:
        """Get all available MCP prompts."""
        return [
            {
                "name": skill_name,
                "description": f"Skill documentation for the {skill_name} stage of the development pipeline",
            }
            for skill_name in ["spec", "plan", "build", "test", "review", "ship"]
        ]

    def _response(self, req_id: Any, result: Any) -> dict:
        """Build a success response."""
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def _error(self, req_id: Any, code: int, message: str) -> dict:
        """Build an error response."""
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": code, "message": message},
        }

    async def run_stdio(self) -> None:
        """Run server in stdio mode (for Claude Desktop, Cursor)."""
        logger.info("Starting MCP server in stdio mode...")

        while True:
            try:
                line = await asyncio.get_event_loop().run_in_executor(
                    None, sys.stdin.readline
                )
                if not line:
                    break

                request = json.loads(line.strip())
                response = await self.handle_request(request)

                if response:  # Notifications have no response
                    sys.stdout.write(json.dumps(response) + "\n")
                    sys.stdout.flush()

            except json.JSONDecodeError:
                continue
            except Exception as e:
                logger.exception("Stdio error")

    async def run_sse(self, port: int = 8080) -> None:
        """Run server in SSE mode (for HTTP clients)."""
        try:
            import uvicorn
            from fastapi import FastAPI
            from fastapi.responses import StreamingResponse
        except ImportError:
            logger.error(
                "SSE mode requires 'codeforge[viz]' extras. "
                "Install with: pip install codeforge[viz]"
            )
            return

        app = FastAPI(title="CodeForge MCP Server")

        @app.post("/mcp")
        async def mcp_endpoint(request: dict):
            response = await self.handle_request(request)
            return response

        logger.info("Starting MCP server in SSE mode on port %d", port)
        config = uvicorn.Config(app, host="0.0.0.0", port=port, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()

    async def shutdown(self) -> None:
        """Shut down the server."""
        if self.engine:
            await self.engine.shutdown()
