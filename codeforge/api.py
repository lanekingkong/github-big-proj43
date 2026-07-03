"""
CodeForge GraphQL API Layer

Provides a GraphQL API for external tools and frontend integration.
Built on Strawberry GraphQL for type-safe schema definition.

Key queries:
- graph: Knowledge graph queries (search, architecture, dead code)
- scanner: Quality scanner queries
- skills: Skill and pipeline queries

Key mutations:
- graph: Index directory, invalidate cache
- orchestrate: Execute pipelines and individual skills
- compress: Compress text content
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass
from typing import Any, Optional

from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine


logger = logging.getLogger(__name__)

try:
    import strawberry
    from strawberry.types import Info
    HAS_STRAWBERRY = True
except ImportError:
    HAS_STRAWBERRY = False
    logger.warning(
        "Strawberry GraphQL not installed. "
        "Install with: pip install codeforge[viz]"
    )


if HAS_STRAWBERRY:
    @strawberry.type
    class ArchitectureSummary:
        total_files: int
        total_symbols: int
        total_edges: int
        files: list[str]
        node_types: str  # JSON string
        languages: str   # JSON string
        top_functions: list[str]
        top_classes: list[str]

    @strawberry.type
    class ScanIssue:
        file_path: str
        line: int
        severity: str
        category: str
        message: str
        rule_id: str
        fixable: bool

    @strawberry.type
    class ScanResult:
        target: str
        files_scanned: int
        total_lines: int
        total_issues: int
        fixable_issues: int
        summary: str  # JSON string
        issues: list[ScanIssue]

    @strawberry.type
    class SkillInfo:
        name: str
        pipeline_stage: str
        description: str

    @strawberry.type
    class PipelineResult:
        success: bool
        duration_seconds: float
        output: str  # JSON string
        errors: list[str]

    @strawberry.type
    class CompressionOutput:
        original_tokens: int
        compressed_tokens: int
        savings_pct: float
        content_type: str
        compressed_text: str
        cache_key: str

    @strawberry.type
    class Query:
        @strawberry.field
        async def architecture(self, info: Info) -> ArchitectureSummary:
            engine: CodeForgeEngine = info.context["engine"]
            if not engine.status.graph_loaded:
                return ArchitectureSummary(
                    total_files=0, total_symbols=0, total_edges=0,
                    files=[], node_types="{}", languages="{}",
                    top_functions=[], top_classes=[],
                )
            result = await engine.graph.get_architecture_summary()
            return ArchitectureSummary(
                total_files=result["total_files"],
                total_symbols=result["total_symbols"],
                total_edges=result["total_edges"],
                files=result["files"],
                node_types=json.dumps(result["node_types"]),
                languages=json.dumps(result["languages"]),
                top_functions=result["top_functions"],
                top_classes=result["top_classes"],
            )

        @strawberry.field
        async def scan_directory(
            self, info: Info, path: str = "."
        ) -> ScanResult:
            engine: CodeForgeEngine = info.context["engine"]
            report = await engine.scanner.scan_directory(path)
            return ScanResult(
                target=report.target,
                files_scanned=report.files_scanned,
                total_lines=report.total_lines,
                total_issues=len(report.issues),
                fixable_issues=report.fixable_issues,
                summary=json.dumps(report.summary),
                issues=[
                    ScanIssue(
                        file_path=i.file_path, line=i.line,
                        severity=i.severity.value, category=i.category,
                        message=i.message, rule_id=i.rule_id,
                        fixable=i.fixable,
                    )
                    for i in report.issues[:100]
                ],
            )

        @strawberry.field
        def skills(self, info: Info) -> list[SkillInfo]:
            engine: CodeForgeEngine = info.context["engine"]
            result = []
            for name in engine.orchestrator.list_skills():
                definition = engine.orchestrator.registry.get(name)
                if definition:
                    result.append(SkillInfo(
                        name=name,
                        pipeline_stage=definition.pipeline_stage,
                        description=definition.description,
                    ))
            return result

    @strawberry.type
    class Mutation:
        @strawberry.mutation
        async def index_directory(
            self, info: Info, path: str
        ) -> str:
            engine: CodeForgeEngine = info.context["engine"]
            count = await engine.graph.index_directory(path)
            return f"Indexed {count} files ({engine.graph.symbol_count} symbols)"

        @strawberry.mutation
        async def run_pipeline(
            self, info: Info, pipeline: str = "full"
        ) -> PipelineResult:
            engine: CodeForgeEngine = info.context["engine"]
            from codeforge.core.orchestrator import SkillPipeline
            result = await engine.orchestrator.run_pipeline(
                SkillPipeline(pipeline)
            )
            return PipelineResult(
                success=result.success,
                duration_seconds=result.duration_seconds,
                output=json.dumps(result.output, default=str),
                errors=result.errors,
            )

        @strawberry.mutation
        async def compress_text(
            self, info: Info, content: str, content_type: str = "auto"
        ) -> CompressionOutput:
            engine: CodeForgeEngine = info.context["engine"]
            result = await engine.compressor.compress(content, content_type)
            return CompressionOutput(
                original_tokens=result.original_tokens,
                compressed_tokens=result.compressed_tokens,
                savings_pct=result.savings_percent,
                content_type=result.content_type.value,
                compressed_text=result.compressed_text,
                cache_key=result.cache_key,
            )

    schema = strawberry.Schema(query=Query, mutation=Mutation)


class GraphQLServer:
    """GraphQL server wrapper using FastAPI + Strawberry."""

    def __init__(self, engine: CodeForgeEngine) -> None:
        if not HAS_STRAWBERRY:
            raise ImportError(
                "Strawberry GraphQL not installed. "
                "Install with: pip install codeforge[viz]"
            )
        self.engine = engine

    def build_app(self):
        """Build a FastAPI application with GraphQL endpoint."""
        from fastapi import FastAPI, Request
        from strawberry.fastapi import GraphQLRouter

        app = FastAPI(title="CodeForge GraphQL API", version="0.1.0")

        async def get_context(request: Request):
            return {"engine": self.engine, "request": request}

        graphql_app = GraphQLRouter(schema, context_getter=get_context)
        app.include_router(graphql_app, prefix="/graphql")

        return app

    async def serve(self, host: str = "0.0.0.0", port: int = 8000) -> None:
        """Start the GraphQL server."""
        import uvicorn

        app = self.build_app()
        config = uvicorn.Config(app, host=host, port=port, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()
