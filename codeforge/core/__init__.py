"""
CodeForge Core Module

Contains the foundational components: configuration, engine, graph, compressor,
orchestrator, scanner, and deployer.
"""

from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine
from codeforge.core.graph import KnowledgeGraph, GraphNode, GraphEdge
from codeforge.core.compressor import ContextCompressor, CompressionResult
from codeforge.core.orchestrator import SkillOrchestrator, SkillPipeline, SkillResult
from codeforge.core.scanner import QualityScanner, ScanReport, Severity
from codeforge.core.deployer import Deployer, DeployTarget, DeployResult

__all__ = [
    "CodeForgeConfig",
    "CodeForgeEngine",
    "KnowledgeGraph",
    "GraphNode",
    "GraphEdge",
    "ContextCompressor",
    "CompressionResult",
    "SkillOrchestrator",
    "SkillPipeline",
    "SkillResult",
    "QualityScanner",
    "ScanReport",
    "Severity",
    "Deployer",
    "DeployTarget",
    "DeployResult",
]
