# CodeForge: AI-Powered Software Engineering Platform

[![CI](https://github.com/lanekingkong/codeforge/actions/workflows/ci.yml/badge.svg)](https://github.com/lanekingkong/codeforge/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/codeforge.svg)](https://pypi.org/project/codeforge/)
[![Python versions](https://img.shields.io/pypi/pyversions/codeforge.svg)](https://pypi.org/project/codeforge/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Bridge the gap from idea to production with AI-powered engineering workflows.**

CodeForge is an open-source platform that helps developers and teams build better software faster by combining **knowledge graphs**, **context compression**, **skill orchestration**, and **quality scanning** into a unified AI-powered workflow.

## 🚀 Quick Start

### Installation

```bash
pip install codeforge
```

### Basic Usage

```python
import asyncio
from codeforge.core.engine import CodeForgeEngine
from codeforge.core.config import CodeForgeConfig

async def main():
    config = CodeForgeConfig(project_name="my-project")
    engine = CodeForgeEngine(config)
    await engine.initialize()
    
    # Index your codebase
    await engine.graph.index_directory(".")
    
    # Run a full development pipeline
    result = await engine.orchestrator.run_pipeline("full", {
        "description": "A CLI tool for analyzing code metrics"
    })
    
    await engine.shutdown()

asyncio.run(main())
```

### Command Line

```bash
# Index your codebase into the knowledge graph
codeforge graph index .

# Search for symbols
codeforge graph search "parse"

# Run a quality scan
codeforge scan dir .

# Start MCP server for AI agent integration
codeforge mcp serve
```

## ✨ Features

### 🧠 **Knowledge Graph (ForgeMind)**
- **Index** any codebase (28+ languages via tree-sitter)
- **Search** functions, classes, files with semantic queries
- **Analyze** architecture, detect dead code, visualize dependencies
- **Understand** codebase structure and relationships

### 📦 **Context Compression (ForgeSqueeze)**
- **Reduce** token usage by 30-95% for AI context windows
- **Smart** content-type detection (JSON, code, prose, logs)
- **Reversible** compression with LRU cache
- **Optimize** AI agent interactions with large codebases

### 🛠️ **Skill Orchestration (ForgeFlow)**
- **Built-in** development pipeline: SPEC → PLAN → BUILD → TEST → REVIEW → SHIP
- **Custom** skill system with dependency management
- **Parallel** execution with error handling
- **Extensible** via YAML definitions

### 🔍 **Quality Scanner (ForgeShield)**
- **Security** checks for common vulnerabilities
- **Style** enforcement with auto-fix capabilities
- **Complexity** analysis (McCabe cyclomatic complexity)
- **File size** and line length warnings

### 🚢 **Deployment Engine (ForgeDeploy)**
- **Version** management and changelog generation
- **Multi-target** deployment (GitHub, PyPI, Docker)
- **Pre-deploy** validation and artifact collection
- **CI/CD** integration ready

### 🤖 **MCP Integration**
- **Expose** CodeForge capabilities to AI agents (Claude Desktop, Cursor, Continue)
- **Standard** MCP protocol (2024-11-05) compliance
- **Tools** for search, compression, orchestration, scanning
- **Resources** for codebase knowledge access

## 📖 Documentation

- **[Examples](examples/)** - Practical usage examples
- **[API Reference](https://github.com/lanekingkong/codeforge/wiki/API-Reference)** - Complete API documentation
- **[Configuration Guide](https://github.com/lanekingkong/codeforge/wiki/Configuration)** - Customizing CodeForge
- **[Skill Development](https://github.com/lanekingkong/codeforge/wiki/Skill-Development)** - Creating custom skills

## 🏗️ Architecture

CodeForge is built around 6 core subsystems:

1. **ForgeMind** - Knowledge graph for codebase understanding
2. **ForgeSqueeze** - Context compression for AI efficiency
3. **ForgeFlow** - Skill orchestration and workflow management
4. **ForgeShield** - Quality and security scanning
5. **ForgeDeploy** - Deployment preparation and execution
6. **ForgeViz** - Visualization and reporting

## 🧪 Examples

Check out the [examples directory](examples/) for:

- **[Basic Pipeline](examples/basic_pipeline.py)** - Complete development workflow
- **[Graph Explorer](examples/graph_explorer.py)** - Knowledge graph exploration
- **[Custom Skills](examples/custom_skill.py)** - Extending the skill system
- **[MCP Server](examples/mcp_server_demo.py)** - AI agent integration
- **[Quality Report](examples/quality_report.py)** - Interactive scanning reports

## 🔧 Development

### Prerequisites
- Python 3.11+
- Git
- (Optional) tree-sitter for extended language support

### Setup

```bash
git clone https://github.com/lanekingkong/codeforge.git
cd codeforge
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest tests/ -v
```

### Building Documentation

```bash
# Coming soon: mkdocs support
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by **GitHub Copilot**, **Cursor**, **Claude Desktop**
- Built on **tree-sitter**, **Pydantic V2**, **Typer**, **Rich**
- MCP protocol by **Anthropic**
- Community contributions from developers worldwide

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/lanekingkong/codeforge/issues)
- **Discussions**: [GitHub Discussions](https://github.com/lanekingkong/codeforge/discussions)
- **Wiki**: [Project Wiki](https://github.com/lanekingkong/codeforge/wiki)

---

**CodeForge** is maintained by [lanekingkong](https://github.com/lanekingkong) and contributors.
