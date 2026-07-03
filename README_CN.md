# CodeForge：AI 驱动的软件工程平台

[![CI](https://github.com/lanekingkong/codeforge/actions/workflows/ci.yml/badge.svg)](https://github.com/lanekingkong/codeforge/actions/workflows/ci.yml)
[![PyPI 版本](https://img.shields.io/pypi/v/codeforge.svg)](https://pypi.org/project/codeforge/)
[![Python 版本](https://img.shields.io/pypi/pyversions/codeforge.svg)](https://pypi.org/project/codeforge/)
[![许可证: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **通过 AI 驱动的工程工作流，弥合从想法到产品的鸿沟。**

CodeForge 是一个开源平台，通过将**知识图谱**、**上下文压缩**、**技能编排**和**质量扫描**整合到统一的 AI 驱动工作流中，帮助开发者和团队更快地构建更好的软件。

## 🚀 快速开始

### 安装

```bash
pip install codeforge
```

### 基本用法

```python
import asyncio
from codeforge.core.engine import CodeForgeEngine
from codeforge.core.config import CodeForgeConfig

async def main():
    config = CodeForgeConfig(project_name="my-project")
    engine = CodeForgeEngine(config)
    await engine.initialize()
    
    # 将代码库索引到知识图谱
    await engine.graph.index_directory(".")
    
    # 运行完整的开发流水线
    result = await engine.orchestrator.run_pipeline("full", {
        "description": "一个用于分析代码指标的 CLI 工具"
    })
    
    await engine.shutdown()

asyncio.run(main())
```

### 命令行

```bash
# 将代码库索引到知识图谱
codeforge graph index .

# 搜索符号
codeforge graph search "parse"

# 运行质量扫描
codeforge scan dir .

# 启动 MCP 服务器用于 AI 代理集成
codeforge mcp serve
```

## ✨ 功能特性

### 🧠 **知识图谱 (ForgeMind)**
- **索引** 任何代码库（28+ 语言 via tree-sitter）
- **搜索** 函数、类、文件，支持语义查询
- **分析** 架构、检测死代码、可视化依赖关系
- **理解** 代码库结构和关系

### 📦 **上下文压缩 (ForgeSqueeze)**
- **减少** AI 上下文窗口的 token 使用量 30-95%
- **智能** 内容类型检测（JSON、代码、文本、日志）
- **可逆** 压缩，带 LRU 缓存
- **优化** AI 代理与大型代码库的交互

### 🛠️ **技能编排 (ForgeFlow)**
- **内置** 开发流水线：SPEC → PLAN → BUILD → TEST → REVIEW → SHIP
- **自定义** 技能系统，支持依赖管理
- **并行** 执行，带错误处理
- **可扩展** 通过 YAML 定义

### 🔍 **质量扫描器 (ForgeShield)**
- **安全** 检查常见漏洞
- **风格** 强制执行，带自动修复功能
- **复杂度** 分析（McCabe 圈复杂度）
- **文件大小** 和行长度警告

### 🚢 **部署引擎 (ForgeDeploy)**
- **版本** 管理和变更日志生成
- **多目标** 部署（GitHub、PyPI、Docker）
- **预部署** 验证和工件收集
- **CI/CD** 集成就绪

### 🤖 **MCP 集成**
- **暴露** CodeForge 能力给 AI 代理（Claude Desktop、Cursor、Continue）
- **标准** MCP 协议（2024-11-05）兼容
- **工具** 用于搜索、压缩、编排、扫描
- **资源** 用于代码库知识访问

## 📖 文档

- **[示例](examples/)** - 实际使用示例
- **[API 参考](https://github.com/lanekingkong/codeforge/wiki/API-Reference)** - 完整的 API 文档
- **[配置指南](https://github.com/lanekingkong/codeforge/wiki/Configuration)** - 自定义 CodeForge
- **[技能开发](https://github.com/lanekingkong/codeforge/wiki/Skill-Development)** - 创建自定义技能

## 🏗️ 架构

CodeForge 围绕 6 个核心子系统构建：

1. **ForgeMind** - 用于代码库理解的知识图谱
2. **ForgeSqueeze** - 用于 AI 效率的上下文压缩
3. **ForgeFlow** - 技能编排和工作流管理
4. **ForgeShield** - 质量和安全扫描
5. **ForgeDeploy** - 部署准备和执行
6. **ForgeViz** - 可视化和报告

## 🧪 示例

查看 [示例目录](examples/) 获取：

- **[基础流水线](examples/basic_pipeline.py)** - 完整的开发工作流
- **[图谱探索器](examples/graph_explorer.py)** - 知识图谱探索
- **[自定义技能](examples/custom_skill.py)** - 扩展技能系统
- **[MCP 服务器](examples/mcp_server_demo.py)** - AI 代理集成
- **[质量报告](examples/quality_report.py)** - 交互式扫描报告

## 🔧 开发

### 先决条件
- Python 3.11+
- Git
- （可选）tree-sitter 用于扩展语言支持

### 设置

```bash
git clone https://github.com/lanekingkong/codeforge.git
cd codeforge
pip install -e ".[dev]"
```

### 运行测试

```bash
pytest tests/ -v
```

### 构建文档

```bash
# 即将推出：mkdocs 支持
```

## 🤝 贡献

我们欢迎贡献！请参阅我们的[贡献指南](CONTRIBUTING.md)了解详情。

1. Fork 仓库
2. 创建功能分支
3. 进行更改
4. 添加测试
5. 提交拉取请求

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

- 灵感来自 **GitHub Copilot**、**Cursor**、**Claude Desktop**
- 基于 **tree-sitter**、**Pydantic V2**、**Typer**、**Rich** 构建
- MCP 协议由 **Anthropic** 提供
- 来自全球开发者的社区贡献

## 📞 支持

- **问题**：[GitHub Issues](https://github.com/lanekingkong/codeforge/issues)
- **讨论**：[GitHub Discussions](https://github.com/lanekingkong/codeforge/discussions)
- **Wiki**：[项目 Wiki](https://github.com/lanekingkong/codeforge/wiki)

---

**CodeForge** 由 [lanekingkong](https://github.com/lanekingkong) 和贡献者维护。
