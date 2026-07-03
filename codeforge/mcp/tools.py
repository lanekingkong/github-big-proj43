"""
MCP Tool Definitions

All CodeForge capabilities exposed as MCP tools for AI agents.

Tool naming convention: codeforge_<subsystem>_<action>
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, Optional

from codeforge.core.engine import CodeForgeEngine


async def _handle_graph_search(engine: CodeForgeEngine, args: dict) -> dict:
    """Search the knowledge graph."""
    query = args.get("query", "")
    node_type = args.get("node_type")
    limit = args.get("limit", 20)

    if not engine.status.graph_loaded:
        return {"error": "Knowledge graph not loaded. Run index directory first."}

    from codeforge.core.graph import NodeType
    nt = NodeType(node_type) if node_type else None
    results = await engine.graph.search(query, node_type=nt, limit=limit)
    return {
        "results": [r.to_dict() for r in results],
        "count": len(results),
    }


async def _handle_graph_architecture(engine: CodeForgeEngine, args: dict) -> dict:
    """Get architecture summary."""
    if not engine.status.graph_loaded:
        return {"error": "Knowledge graph not loaded."}
    return await engine.graph.get_architecture_summary()


async def _handle_graph_index(engine: CodeForgeEngine, args: dict) -> dict:
    """Index a directory or file."""
    path = args.get("path", str(engine.project_root))
    indexed = await engine.graph.index_directory(path)
    engine.status.graph_loaded = True
    return {"indexed_files": indexed, "total_symbols": engine.graph.symbol_count}


async def _handle_graph_dead_code(engine: CodeForgeEngine, args: dict) -> dict:
    """Detect dead code."""
    if not engine.status.graph_loaded:
        return {"error": "Knowledge graph not loaded."}
    dead = await engine.graph.detect_dead_code()
    return {"dead_symbols": [d.to_dict() for d in dead], "count": len(dead)}


async def _handle_compress(engine: CodeForgeEngine, args: dict) -> dict:
    """Compress text content."""
    content = args.get("content", "")
    content_type = args.get("content_type", "auto")
    result = await engine.compressor.compress(content, content_type)
    return {
        "original_tokens": result.original_tokens,
        "compressed_tokens": result.compressed_tokens,
        "savings_pct": result.savings_percent,
        "content_type": result.content_type.value,
        "compressed_text": result.compressed_text,
        "cache_key": result.cache_key,
    }


async def _handle_compress_retrieve(engine: CodeForgeEngine, args: dict) -> dict:
    """Retrieve original content from compression cache."""
    cache_key = args.get("cache_key", "")
    original = engine.compressor.retrieve_original(cache_key)
    if original:
        return {"found": True, "original_text": original}
    return {"found": False, "error": "Cache key not found"}


async def _handle_orchestrate_spec(engine: CodeForgeEngine, args: dict) -> dict:
    """Run the SPEC skill."""
    return await engine.orchestrator.run_skill("spec", {
        "description": args.get("description", ""),
        "objectives": args.get("objectives", []),
        "constraints": args.get("constraints", []),
    })


async def _handle_orchestrate_plan(engine: CodeForgeEngine, args: dict) -> dict:
    """Run the PLAN skill."""
    return await engine.orchestrator.run_skill("plan", {
        "spec": args.get("spec", {}),
        "constraints": args.get("constraints", []),
    })


async def _handle_orchestrate_pipeline(engine: CodeForgeEngine, args: dict) -> dict:
    """Run a full development pipeline."""
    from codeforge.core.orchestrator import SkillPipeline

    pipeline_name = args.get("pipeline", "full")
    context = args.get("context", {})
    pipeline = SkillPipeline(pipeline_name)
    result = await engine.orchestrator.run_pipeline(pipeline, context)
    return {
        "success": result.success,
        "duration_seconds": result.duration_seconds,
        "errors": result.errors,
        "output": result.output,
    }


async def _handle_scan_file(engine: CodeForgeEngine, args: dict) -> dict:
    """Scan a file for issues."""
    file_path = args.get("path", "")
    report = await engine.scanner.scan_file(file_path)
    return report.to_dict()


async def _handle_scan_directory(engine: CodeForgeEngine, args: dict) -> dict:
    """Scan a directory for issues."""
    directory = args.get("path", str(engine.project_root))
    report = await engine.scanner.scan_directory(directory)
    return report.to_dict()


# ── Tool Definitions ──────────────────────────────────────────────────────

graph_tools = [
    {
        "name": "codeforge_graph_search",
        "description": "Search the codebase knowledge graph for symbols (functions, classes, files). Supports filters by node type.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query for symbol name or signature"},
                "node_type": {"type": "string", "description": "Filter by node type: file, class, function, method, variable, import"},
                "limit": {"type": "integer", "description": "Maximum results (default 20)"},
            },
            "required": ["query"],
        },
        "handler": _handle_graph_search,
    },
    {
        "name": "codeforge_graph_architecture",
        "description": "Get a summary of the codebase architecture: file counts, languages, top symbols.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
        "handler": _handle_graph_architecture,
    },
    {
        "name": "codeforge_graph_index",
        "description": "Index a directory or file into the knowledge graph for analysis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory or file path to index"},
            },
            "required": ["path"],
        },
        "handler": _handle_graph_index,
    },
    {
        "name": "codeforge_graph_dead_code",
        "description": "Detect potentially dead code (functions with zero inbound calls).",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
        "handler": _handle_graph_dead_code,
    },
]

compressor_tools = [
    {
        "name": "codeforge_compress",
        "description": "Compress text to reduce token usage by 30-95%. Auto-detects content type (JSON, code, prose, logs).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Text content to compress"},
                "content_type": {"type": "string", "description": "Content type hint: auto, json, code, prose, log"},
            },
            "required": ["content"],
        },
        "handler": _handle_compress,
    },
    {
        "name": "codeforge_compress_retrieve",
        "description": "Retrieve original content from compression cache (reversible compression).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cache_key": {"type": "string", "description": "Cache key from compression result"},
            },
            "required": ["cache_key"],
        },
        "handler": _handle_compress_retrieve,
    },
]

orchestrator_tools = [
    {
        "name": "codeforge_orchestrate_spec",
        "description": "Generate a structured specification (PRD) from a project description.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "description": {"type": "string", "description": "Project description or idea"},
                "objectives": {"type": "array", "items": {"type": "string"}},
                "constraints": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["description"],
        },
        "handler": _handle_orchestrate_spec,
    },
    {
        "name": "codeforge_orchestrate_plan",
        "description": "Decompose a spec into atomic, verifiable tasks with estimates.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "spec": {"type": "object", "description": "Specification from SPEC skill"},
                "constraints": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["spec"],
        },
        "handler": _handle_orchestrate_plan,
    },
    {
        "name": "codeforge_orchestrate_pipeline",
        "description": "Execute a full development pipeline: spec, plan, build, test, review, ship.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pipeline": {"type": "string", "description": "Pipeline type: full, quick, spec, plan, build, test, review, ship"},
                "context": {"type": "object", "description": "Initial context for the pipeline"},
            },
            "required": ["pipeline"],
        },
        "handler": _handle_orchestrate_pipeline,
    },
]

scanner_tools = [
    {
        "name": "codeforge_scan_file",
        "description": "Scan a single file for quality and security issues.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path to scan"},
            },
            "required": ["path"],
        },
        "handler": _handle_scan_file,
    },
    {
        "name": "codeforge_scan_directory",
        "description": "Scan all Python files in a directory for issues.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory to scan (default: project root)"},
            },
        },
        "handler": _handle_scan_directory,
    },
]

ALL_MCP_TOOLS = graph_tools + compressor_tools + orchestrator_tools + scanner_tools
