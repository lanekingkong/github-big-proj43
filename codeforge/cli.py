"""
CodeForge CLI - Typer-based command-line interface.

CLI commands expose all CodeForge capabilities:
- graph: Knowledge graph management
- compress: Context compression
- orchestrate: Skill pipeline execution
- scan: Quality and security scanning
- deploy: Deployment preparation
- mcp: MCP server management
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from codeforge.core.config import CodeForgeConfig, load_config
from codeforge.core.engine import CodeForgeEngine

app = typer.Typer(
    name="codeforge",
    help="AI-powered software engineering platform",
    add_completion=False,
)
console = Console()
logger = logging.getLogger(__name__)

# Subcommand groups
graph_app = typer.Typer(help="Knowledge graph commands")
compress_app = typer.Typer(help="Context compression commands")
orchestrate_app = typer.Typer(help="Skill orchestration commands")
scan_app = typer.Typer(help="Quality scanning commands")
deploy_app = typer.Typer(help="Deployment commands")
mcp_app = typer.Typer(help="MCP server commands")

app.add_typer(graph_app, name="graph")
app.add_typer(compress_app, name="compress")
app.add_typer(orchestrate_app, name="orchestrate")
app.add_typer(scan_app, name="scan")
app.add_typer(deploy_app, name="deploy")
app.add_typer(mcp_app, name="mcp")


async def _get_engine(config_path: Optional[str] = None) -> CodeForgeEngine:
    """Create and initialize an engine instance."""
    config = load_config(config_path) if config_path else CodeForgeConfig()
    engine = CodeForgeEngine(config)
    await engine.initialize()
    return engine


@app.command()
def version() -> None:
    """Show version information."""
    from codeforge import __version__
    console.print(f"[bold]CodeForge[/bold] v{__version__}")
    console.print("AI-powered software engineering platform")
    console.print("https://github.com/lanekingkong/codeforge")


@app.command()
def info(config_path: Optional[str] = None) -> None:
    """Show project information."""
    async def _run():
        engine = await _get_engine(config_path)
        info = engine.status.model_dump()
        console.print_json(json.dumps(info, indent=2, default=str))
    asyncio.run(_run())


# ── Knowledge Graph Commands ────────────────────────────────────────────────

@graph_app.command("index")
def graph_index(
    path: str = typer.Argument(".", help="Directory or file to index"),
    config_path: Optional[str] = None,
) -> None:
    """Index a directory or file into the knowledge graph."""
    async def _run():
        engine = await _get_engine(config_path)
        indexed = await engine.graph.index_directory(path)
        console.print(f"[green]Indexed {indexed} files[/green]")
        console.print(f"Total symbols: {engine.graph.symbol_count}")
    asyncio.run(_run())


@graph_app.command("search")
def graph_search(
    query: str = typer.Argument(..., help="Search query"),
    node_type: Optional[str] = typer.Option(None, "--type", "-t", help="Filter by node type"),
    limit: int = typer.Option(20, "--limit", "-n", help="Maximum results"),
    config_path: Optional[str] = None,
) -> None:
    """Search the knowledge graph."""
    async def _run():
        engine = await _get_engine(config_path)
        from codeforge.core.graph import NodeType
        nt = NodeType(node_type) if node_type else None
        results = await engine.graph.search(query, node_type=nt, limit=limit)
        table = Table(title=f"Search results for '{query}'")
        table.add_column("Name", style="cyan")
        table.add_column("Type", style="green")
        table.add_column("File")
        for r in results:
            table.add_row(r.name, r.node_type.value, r.file_path.rsplit("\\", 1)[-1] if "\\" in r.file_path else r.file_path)
        console.print(table)
    asyncio.run(_run())


@graph_app.command("architecture")
def graph_architecture(config_path: Optional[str] = None) -> None:
    """Show architecture summary."""
    async def _run():
        engine = await _get_engine(config_path)
        summary = await engine.graph.get_architecture_summary()
        console.print_json(json.dumps(summary, indent=2, default=str))
    asyncio.run(_run())


# ── Compression Commands ──────────────────────────────────────────────────

@compress_app.command("text")
def compress_text(
    text: str = typer.Argument(..., help="Text to compress"),
    content_type: str = typer.Option("auto", "--type", "-t", help="Content type"),
    config_path: Optional[str] = None,
) -> None:
    """Compress text to reduce token usage."""
    async def _run():
        engine = await _get_engine(config_path)
        result = await engine.compressor.compress(text, content_type)
        console.print(f"[bold]Compression:[/bold] {result.savings_percent}% savings")
        console.print(f"Original tokens: {result.original_tokens} → Compressed: {result.compressed_tokens}")
        console.print(f"Content type: {result.content_type.value}")
        console.print(f"\n[dim]{result.compressed_text}[/dim]")
    asyncio.run(_run())


# ── Orchestration Commands ────────────────────────────────────────────────

@orchestrate_app.command("pipeline")
def orchestrate_pipeline(
    pipeline: str = typer.Argument("full", help="Pipeline: full, quick, spec, plan, build, test, review, ship"),
    config_path: Optional[str] = None,
) -> None:
    """Run a development pipeline."""
    async def _run():
        engine = await _get_engine(config_path)
        from codeforge.core.orchestrator import SkillPipeline
        result = await engine.orchestrator.run_pipeline(SkillPipeline(pipeline))
        if result.success:
            console.print(f"[green]Pipeline '{pipeline}' completed successfully[/green]")
        else:
            console.print(f"[red]Pipeline failed:[/red]")
            for err in result.errors:
                console.print(f"  - {err}")
    asyncio.run(_run())


@orchestrate_app.command("list")
def orchestrate_list(config_path: Optional[str] = None) -> None:
    """List available skills."""
    async def _run():
        engine = await _get_engine(config_path)
        skills = engine.orchestrator.list_skills()
        table = Table(title="Available Skills")
        table.add_column("Skill", style="cyan")
        table.add_column("Pipeline Stage", style="green")
        for skill_name in skills:
            definition = engine.orchestrator.registry.get(skill_name)
            if definition:
                table.add_row(skill_name, definition.pipeline_stage)
        console.print(table)
    asyncio.run(_run())


# ── Scan Commands ─────────────────────────────────────────────────────────

@scan_app.command("file")
def scan_file(
    path: str = typer.Argument(..., help="File to scan"),
    config_path: Optional[str] = None,
) -> None:
    """Scan a file for issues."""
    async def _run():
        engine = await _get_engine(config_path)
        report = await engine.scanner.scan_file(path)
        _print_scan_report(report)
    asyncio.run(_run())


@scan_app.command("dir")
def scan_directory(
    path: str = typer.Argument(".", help="Directory to scan"),
    config_path: Optional[str] = None,
) -> None:
    """Scan a directory for issues."""
    async def _run():
        engine = await _get_engine(config_path)
        report = await engine.scanner.scan_directory(path)
        _print_scan_report(report)
    asyncio.run(_run())


def _print_scan_report(report) -> None:
    """Print a scan report nicely."""
    console.print(f"[bold]Scanned:[/bold] {report.target}")
    console.print(f"Files: {report.files_scanned} | Lines: {report.total_lines} | Issues: {len(report.issues)}")

    if report.summary:
        summary_str = ", ".join(f"{k}: {v}" for k, v in report.summary.items())
        console.print(f"[bold]Summary:[/bold] {summary_str}")

    if report.issues:
        table = Table()
        table.add_column("Severity", style="red")
        table.add_column("Line")
        table.add_column("Message")
        for issue in report.issues[:30]:
            sev_color = {"critical": "red", "high": "orange1", "medium": "yellow", "low": "green", "info": "blue"}
            table.add_row(
                f"[{sev_color.get(issue.severity.value, 'white')}]{issue.severity.value}[/]",
                str(issue.line),
                issue.message[:80],
            )
        console.print(table)


# ── MCP Commands ──────────────────────────────────────────────────────────

@mcp_app.command("serve")
def mcp_serve(
    mode: str = typer.Option("stdio", "--mode", "-m", help="Server mode: stdio or sse"),
    port: int = typer.Option(8080, "--port", "-p", help="Port for SSE mode"),
    config_path: Optional[str] = None,
) -> None:
    """Start MCP server."""
    async def _run():
        from codeforge.mcp.server import CodeForgeMCPServer

        config = None
        if config_path:
            config = load_config(config_path)

        server = CodeForgeMCPServer(config)
        await server.initialize()

        if mode == "sse":
            await server.run_sse(port)
        else:
            await server.run_stdio()
    asyncio.run(_run())


# ── Deploy Commands ───────────────────────────────────────────────────────

@deploy_app.command("prepare")
def deploy_prepare(config_path: Optional[str] = None) -> None:
    """Prepare deployment artifacts."""
    async def _run():
        engine = await _get_engine(config_path)
        result = await engine.deployer.prepare()
        if result.success:
            console.print(f"[green]Deployment prepared[/green] - Version: {result.version}")
            for a in result.artifacts:
                console.print(f"  • {a}")
        else:
            console.print(f"[red]Preparation failed: {result.error}[/red]")
    asyncio.run(_run())


def main() -> None:
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
