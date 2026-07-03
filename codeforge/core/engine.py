"""
CodeForge Engine - The central orchestrator that coordinates all subsystems.

The engine is the main entry point for CodeForge operations. It manages the
lifecycle of the knowledge graph, context compressor, skill orchestrator,
quality scanner, and deployer as a unified pipeline.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from codeforge.core.compressor import ContextCompressor
from codeforge.core.config import CodeForgeConfig
from codeforge.core.deployer import Deployer
from codeforge.core.graph import KnowledgeGraph
from codeforge.core.orchestrator import SkillOrchestrator, SkillPipeline
from codeforge.core.scanner import QualityScanner


logger = logging.getLogger(__name__)


@dataclass
class EngineStatus:
    """Runtime status of the CodeForge engine."""

    initialized: bool = False
    graph_loaded: bool = False
    compressor_ready: bool = False
    orchestrator_ready: bool = False
    scanner_ready: bool = False
    deployer_ready: bool = False
    active_skills: list[str] = field(default_factory=list)
    indexed_files: int = 0
    indexed_symbols: int = 0
    errors: list[str] = field(default_factory=list)


@dataclass
class PipelineResult:
    """Complete result of a full CodeForge pipeline execution."""

    success: bool
    stages: dict[str, Any]
    duration_seconds: float
    artifacts: list[str]
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class CodeForgeEngine:
    """
    Central engine for the CodeForge platform.

    Coordinates all subsystems:
    - ForgeMind (Knowledge Graph)
    - ForgeSqueeze (Context Compressor)
    - ForgeFlow (Skill Orchestrator)
    - ForgeShield (Quality Scanner)
    - ForgeDeploy (Deployer)

    Usage:
        config = CodeForgeConfig.from_file("codeforge.yaml")
        engine = CodeForgeEngine(config)
        await engine.initialize()

        # Run the full pipeline
        result = await engine.run_pipeline(
            target_dir="src/",
            pipeline=SkillPipeline.FULL
        )
    """

    def __init__(self, config: Optional[CodeForgeConfig] = None) -> None:
        self.config = config or CodeForgeConfig()
        self.status = EngineStatus()
        self._graph: Optional[KnowledgeGraph] = None
        self._compressor: Optional[ContextCompressor] = None
        self._orchestrator: Optional[SkillOrchestrator] = None
        self._scanner: Optional[QualityScanner] = None
        self._deployer: Optional[Deployer] = None

    async def initialize(self) -> None:
        """
        Initialize all subsystems. This is the first call after creating the engine.
        Idempotent - safe to call multiple times.
        """
        if self.status.initialized:
            logger.info("Engine already initialized, skipping.")
            return

        logger.info("Initializing CodeForge Engine...")
        self.config.ensure_directories()

        try:
            if self.config.graph.enabled:
                self._graph = KnowledgeGraph(self.config.graph, self.config.project_root)
                await self._graph.initialize()
                self.status.graph_loaded = True
                self.status.indexed_files = self._graph.file_count
                self.status.indexed_symbols = self._graph.symbol_count
        except Exception as e:
            self.status.errors.append(f"Graph init failed: {e}")
            logger.warning("Graph initialization failed, continuing without it: %s", e)

        try:
            if self.config.compressor.enabled:
                self._compressor = ContextCompressor(self.config.compressor)
                self.status.compressor_ready = True
        except Exception as e:
            self.status.errors.append(f"Compressor init failed: {e}")
            logger.warning("Compressor initialization failed: %s", e)

        try:
            if self.config.skills.enabled:
                self._orchestrator = SkillOrchestrator(self.config.skills, self.config.project_root)
                await self._orchestrator.initialize()
                self.status.orchestrator_ready = True
                self.status.active_skills = self._orchestrator.list_skills()
        except Exception as e:
            self.status.errors.append(f"Orchestrator init failed: {e}")
            logger.warning("Orchestrator init failed: %s", e)

        try:
            if self.config.scanner.enabled:
                self._scanner = QualityScanner(self.config.scanner)
                self.status.scanner_ready = True
        except Exception as e:
            self.status.errors.append(f"Scanner init failed: {e}")

        try:
            if self.config.deploy.enabled:
                self._deployer = Deployer(self.config.deploy, self.config.project_root)
                self.status.deployer_ready = True
        except Exception as e:
            self.status.errors.append(f"Deployer init failed: {e}")

        self.status.initialized = True
        logger.info("CodeForge Engine initialized successfully.")

    @property
    def graph(self) -> KnowledgeGraph:
        if self._graph is None:
            raise RuntimeError("KnowledgeGraph not initialized. Call engine.initialize() first.")
        return self._graph

    @property
    def compressor(self) -> ContextCompressor:
        if self._compressor is None:
            raise RuntimeError("ContextCompressor not initialized. Call engine.initialize() first.")
        return self._compressor

    @property
    def orchestrator(self) -> SkillOrchestrator:
        if self._orchestrator is None:
            raise RuntimeError("SkillOrchestrator not initialized. Call engine.initialize() first.")
        return self._orchestrator

    @property
    def scanner(self) -> QualityScanner:
        if self._scanner is None:
            raise RuntimeError("QualityScanner not initialized. Call engine.initialize() first.")
        return self._scanner

    @property
    def deployer(self) -> Deployer:
        if self._deployer is None:
            raise RuntimeError("Deployer not initialized.")
        return self._deployer

    async def run_pipeline(
        self,
        target_dir: str | Path,
        pipeline: SkillPipeline = SkillPipeline.FULL,
        auto_fix: bool = False,
    ) -> PipelineResult:
        """
        Execute the complete CodeForge pipeline on a target directory.

        The pipeline stages:
        1. SPEC - Analyze requirements and generate specification
        2. PLAN - Break down into actionable tasks
        3. BUILD - Implement incrementally with TDD
        4. TEST - Run test suite and verify
        5. REVIEW - Quality gates and code review
        6. SHIP - Prepare for deployment

        Args:
            target_dir: Directory containing the project to process.
            pipeline: Which pipeline stages to run.
            auto_fix: Automatically apply safe fixes for detected issues.

        Returns:
            PipelineResult with stage outputs and overall status.
        """
        import time

        start_time = time.monotonic()
        stages: dict[str, Any] = {}
        artifacts: list[str] = []
        errors: list[str] = []
        warnings: list[str] = []

        if not self.status.initialized:
            await self.initialize()

        target_path = Path(target_dir).expanduser().resolve()
        if not target_path.exists():
            return PipelineResult(
                success=False,
                stages={"error": f"Target directory not found: {target_path}"},
                duration_seconds=0.0,
                artifacts=[],
                errors=[f"Target directory not found: {target_path}"],
            )

        # Stage 1: SPEC - Knowledge graph indexing + requirements analysis
        if pipeline in (SkillPipeline.SPEC, SkillPipeline.FULL) and self._graph:
            try:
                await self._graph.index_directory(target_path)
                spec = await self._graph.get_architecture_summary()
                stages["spec"] = spec
                logger.info("SPEC stage completed: %d files indexed", self._graph.file_count)
            except Exception as e:
                errors.append(f"SPEC stage failed: {e}")
                logger.error("SPEC stage failed: %s", e)

        # Stage 2: PLAN - Task decomposition
        if pipeline in (SkillPipeline.PLAN, SkillPipeline.FULL) and self._orchestrator:
            try:
                plan = await self._orchestrator.run_skill("plan", {"target": str(target_path)})
                stages["plan"] = plan.get("tasks", [])
                logger.info("PLAN stage completed: %d tasks", len(stages.get("plan", [])))
            except Exception as e:
                warnings.append(f"PLAN stage issue: {e}")
                logger.warning("PLAN stage issue: %s", e)

        # Stage 3: BUILD - Skill-driven implementation
        if pipeline in (SkillPipeline.BUILD, SkillPipeline.FULL) and self._orchestrator:
            try:
                build_result = await self._orchestrator.run_skill("build", {})
                stages["build"] = build_result
                logger.info("BUILD stage completed")
            except Exception as e:
                errors.append(f"BUILD stage failed: {e}")

        # Stage 4: TEST - Run tests and collect coverage
        if pipeline in (SkillPipeline.TEST, SkillPipeline.FULL) and self._scanner:
            try:
                scan_result = await self._scanner.scan_directory(target_path)
                stages["test"] = scan_result.model_dump()
                if auto_fix and scan_result.fixable_issues:
                    await self._scanner.auto_fix(target_path, scan_result)
                logger.info(
                    "TEST stage completed: %d issues found (%d fixable)",
                    len(scan_result.issues),
                    scan_result.fixable_issues,
                )
            except Exception as e:
                warnings.append(f"TEST stage issue: {e}")

        # Stage 5: REVIEW - Quality gate
        if pipeline in (SkillPipeline.REVIEW, SkillPipeline.FULL) and self._scanner:
            try:
                review = await self._scanner.deep_review(target_path)
                stages["review"] = review
                passed = review.get("passed", False)
                if not passed:
                    warnings.append("Review gate not passed - see review report for details")
                logger.info("REVIEW stage completed: %s", "PASSED" if passed else "ISSUES FOUND")
            except Exception as e:
                warnings.append(f"REVIEW stage issue: {e}")

        # Stage 6: SHIP - Deployment preparation
        if pipeline in (SkillPipeline.SHIP, SkillPipeline.FULL) and self._deployer:
            try:
                deploy_result = await self._deployer.prepare()
                stages["ship"] = deploy_result.model_dump()
                artifacts = deploy_result.artifacts
                logger.info("SHIP stage completed")
            except Exception as e:
                errors.append(f"SHIP stage failed: {e}")

        duration = time.monotonic() - start_time
        success = len(errors) == 0

        return PipelineResult(
            success=success,
            stages=stages,
            duration_seconds=round(duration, 2),
            artifacts=artifacts,
            errors=errors,
            warnings=warnings,
        )

    async def quick_scan(self, file_path: str | Path) -> dict[str, Any]:
        """Quick quality scan of a single file."""
        if not self._scanner:
            raise RuntimeError("Scanner not initialized")
        if not self.status.initialized:
            await self.initialize()
        return await self._scanner.scan_file(Path(file_path))

    async def compress_text(self, content: str, content_type: str = "auto") -> str:
        """Compress text content to reduce tokens while preserving meaning."""
        if not self._compressor:
            raise RuntimeError("Compressor not initialized")
        if not self.status.initialized:
            await self.initialize()
        result = await self._compressor.compress(content, content_type)
        return result.compressed_text

    async def shutdown(self) -> None:
        """Gracefully shut down all subsystems."""
        logger.info("Shutting down CodeForge Engine...")
        if self._graph:
            await self._graph.close()
        if self._orchestrator:
            await self._orchestrator.shutdown()
        self.status.initialized = False
        logger.info("CodeForge Engine shut down.")
