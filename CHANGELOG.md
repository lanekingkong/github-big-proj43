# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of CodeForge
- Knowledge graph system (ForgeMind) with 28+ language support
- Context compression engine (ForgeSqueeze) with 30-95% token reduction
- Skill orchestration system (ForgeFlow) with 6 built-in skills
- Quality scanner (ForgeShield) with security, style, complexity checks
- Deployment engine (ForgeDeploy) with multi-target support
- MCP server for AI agent integration
- GraphQL API for external tool integration
- Visualization module for interactive reports
- Complete CLI with Typer and Rich
- 5 comprehensive examples
- Full test suite with 100+ tests
- CI/CD workflows for GitHub Actions
- Docker containerization
- Dual-language documentation (English/Chinese)

### Technical Details
- **Core**: Python 3.11+, Pydantic V2, asyncio
- **Parsing**: tree-sitter for 28+ languages
- **Storage**: SQLite for knowledge graph persistence
- **Compression**: Smart content-type detection with LRU cache
- **Skills**: YAML-based definition system with dependency resolution
- **MCP**: Full protocol (2024-11-05) compliance
- **API**: GraphQL via Strawberry, REST via FastAPI
- **CLI**: Typer with Rich console output
- **Testing**: pytest with 100% core module coverage
- **CI**: GitHub Actions with multi-OS, multi-Python testing
- **Deployment**: PyPI, Docker, GitHub Releases

## [0.1.0] - 2026-06-29

### Added
- Initial public release
- Complete documentation in English and Chinese
- All core systems operational
- Ready for community contributions

### Known Issues
- Tree-sitter language grammars need separate installation
- Some edge cases in compression may need optimization
- MCP server stability under high load needs testing

---

## Versioning Scheme

- **MAJOR** version: Incompatible API changes
- **MINOR** version: New functionality in a backward-compatible manner
- **PATCH** version: Backward-compatible bug fixes

## Deprecation Policy

Features marked as deprecated will:
1. Continue to work for at least one minor version
2. Show warnings when used
3. Be removed in the next major version

## Security Updates

Security updates will be released as patch versions (0.1.x) and backported to supported versions.

## Support Timeline

- **Current version**: 0.1.x (active development)
- **Previous version**: None (first release)
- **Security fixes**: All 0.1.x versions
- **Feature updates**: Latest minor version only
