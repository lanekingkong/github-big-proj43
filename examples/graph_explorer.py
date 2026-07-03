"""
Example 2: Knowledge Graph Exploration

Demonstrates indexing and searching the codebase knowledge graph.

Usage:
    python examples/graph_explorer.py <directory_to_index>
"""

import asyncio
import sys
from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine


async def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "."

    config = CodeForgeConfig(project_name="graph-explorer", project_root=target)
    engine = CodeForgeEngine(config)
    await engine.initialize()

    # Index the target directory
    print(f"Indexing: {target}")
    indexed = await engine.graph.index_directory(target)
    print(f"Indexed {indexed} files ({engine.graph.symbol_count} symbols)")

    # Show architecture summary
    print("\n=== Architecture Summary ===")
    summary = await engine.graph.get_architecture_summary()
    print(f"Files: {summary['total_files']}")
    print(f"Symbols: {summary['total_symbols']}")
    print(f"Edges: {summary['total_edges']}")
    print(f"Languages: {summary['languages']}")
    print(f"Node types: {summary['node_types']}")

    print("\nTop Functions:")
    for fn in summary.get("top_functions", [])[:10]:
        print(f"  • {fn}")

    print("\nTop Classes:")
    for cls in summary.get("top_classes", [])[:10]:
        print(f"  • {cls}")

    # Search for something
    print("\n=== Search: 'init' ===")
    results = await engine.graph.search("init", limit=10)
    for r in results:
        print(f"  {r.name} ({r.node_type.value}) @ {r.file_path}")

    # Check dead code
    print("\n=== Dead Code Detection ===")
    dead = await engine.graph.detect_dead_code()
    for d in dead[:10]:
        print(f"  {d.name} ({d.node_type.value}) @ {d.file_path} - {d.reason}")

    await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
