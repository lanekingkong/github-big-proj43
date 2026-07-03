"""
CodeForge - AI-Powered Software Engineering Platform

Bridge the gap between AI code generation and production-ready software delivery.
Combines intelligent project scaffolding, code knowledge graphs, token optimization,
multi-agent skill orchestration, and interactive visualization.
"""

__version__ = "0.1.0"
__author__ = "lanekingkong"
__license__ = "MIT"

from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine

__all__ = ["CodeForgeConfig", "CodeForgeEngine", "__version__"]
