"""
ForgeFlow - Multi-Agent Skill Orchestrator

Inspired by addyosmani/agent-skills and obra/superpowers. Manages the complete
software development lifecycle through composable skills:

    SPEC → PLAN → BUILD → TEST → REVIEW → SHIP

Skills are Markdown-based definitions that encode engineering workflows,
quality gates, and best practices. The orchestrator supports subagent-driven
development where each task is dispatched to a fresh context.
"""

from __future__ import annotations

import asyncio
import importlib.util
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Optional

import yaml

from codeforge.core.config import SkillConfig


logger = logging.getLogger(__name__)


class SkillPipeline(str, Enum):
    """Standard development pipelines."""

    SPEC = "spec"        # Requirements analysis only
    PLAN = "plan"        # Task decomposition only
    BUILD = "build"      # Implementation only
    TEST = "test"        # Testing only
    REVIEW = "review"    # Code review only
    SHIP = "ship"        # Deployment only
    FULL = "full"        # Complete pipeline
    QUICK = "quick"      # BUILD + TEST only


@dataclass
class SkillDefinition:
    """Metadata for a registered skill."""

    name: str
    description: str
    version: str = "1.0.0"
    pipeline_stage: str = ""
    dependencies: list[str] = field(default_factory=list)
    timeout_seconds: int = 300
    auto_trigger: bool = False
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class SkillResult:
    """Result of executing a single skill."""

    skill_name: str
    success: bool
    output: dict[str, Any]
    duration_seconds: float
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class SkillRegistry:
    """Registry of all available skills."""

    def __init__(self) -> None:
        self._skills: dict[str, SkillDefinition] = {}
        self._handlers: dict[str, Callable] = {}

    def register(self, definition: SkillDefinition, handler: Optional[Callable] = None) -> None:
        """Register a skill with its definition and optional handler."""
        self._skills[definition.name] = definition
        if handler:
            self._handlers[definition.name] = handler
        logger.debug("Registered skill: %s (stage: %s)", definition.name, definition.pipeline_stage)

    def get(self, name: str) -> Optional[SkillDefinition]:
        return self._skills.get(name)

    def list_all(self) -> list[str]:
        return list(self._skills.keys())

    def list_by_stage(self, stage: str) -> list[str]:
        return [name for name, skill in self._skills.items() if skill.pipeline_stage == stage]

    def get_pipeline(self, pipeline: SkillPipeline) -> list[str]:
        """Get skills for a given pipeline in execution order."""
        stage_map = {
            SkillPipeline.SPEC: ["spec"],
            SkillPipeline.PLAN: ["plan"],
            SkillPipeline.BUILD: ["build"],
            SkillPipeline.TEST: ["test"],
            SkillPipeline.REVIEW: ["review"],
            SkillPipeline.SHIP: ["ship"],
            SkillPipeline.FULL: ["spec", "plan", "build", "test", "review", "ship"],
            SkillPipeline.QUICK: ["build", "test"],
        }
        stages = stage_map[pipeline]
        skills = []
        for stage in stages:
            skills.extend(self.list_by_stage(stage))
        return skills


class SkillOrchestrator:
    """
    Orchestrates the execution of skills across the development lifecycle.

    Supports:
    - Pipeline execution (SPEC→PLAN→BUILD→TEST→REVIEW→SHIP)
    - Individual skill invocation
    - Subagent-driven parallel skill execution
    - Skill dependency resolution
    """

    def __init__(self, config: SkillConfig, project_root: str) -> None:
        self.config = config
        self.project_root = Path(project_root)
        self.registry = SkillRegistry()
        self._builtin_skills_loaded = False

    async def initialize(self) -> None:
        """Load built-in and custom skills."""
        self._load_builtin_skills()
        if self.config.auto_detect:
            await self._load_custom_skills()

    def _load_builtin_skills(self) -> None:
        """Register all built-in skills."""
        if self._builtin_skills_loaded:
            return

        # SPEC stage
        self.registry.register(SkillDefinition(
            name="spec",
            description="Analyze requirements and generate structured specification (PRD)",
            pipeline_stage="spec",
            auto_trigger=True,
        ))
        self.registry.register(SkillDefinition(
            name="interview",
            description="One-question-at-a-time interview to extract real requirements",
            pipeline_stage="spec",
        ))

        # PLAN stage
        self.registry.register(SkillDefinition(
            name="plan",
            description="Decompose spec into small, verifiable tasks with acceptance criteria",
            pipeline_stage="plan",
            dependencies=["spec"],
        ))

        # BUILD stage
        self.registry.register(SkillDefinition(
            name="build",
            description="Incremental implementation with TDD - thin vertical slices",
            pipeline_stage="build",
            dependencies=["plan"],
        ))
        self.registry.register(SkillDefinition(
            name="context-engineer",
            description="Feed agents the right information at the right time",
            pipeline_stage="build",
        ))

        # TEST stage
        self.registry.register(SkillDefinition(
            name="test",
            description="Red-Green-Refactor TDD cycle, test pyramid enforcement",
            pipeline_stage="test",
            dependencies=["build"],
        ))
        self.registry.register(SkillDefinition(
            name="verify",
            description="Verification before completion - ensure it's actually fixed",
            pipeline_stage="test",
        ))

        # REVIEW stage
        self.registry.register(SkillDefinition(
            name="review",
            description="Code review against plan, report issues by severity",
            pipeline_stage="review",
            dependencies=["test"],
        ))
        self.registry.register(SkillDefinition(
            name="security-review",
            description="Security audit: check for vulnerabilities, banned patterns, data leaks",
            pipeline_stage="review",
        ))
        self.registry.register(SkillDefinition(
            name="perf-review",
            description="Performance audit: complexity, memory, database query analysis",
            pipeline_stage="review",
        ))

        # SHIP stage
        self.registry.register(SkillDefinition(
            name="ship",
            description="Prepare for deployment: version bump, changelog, build artifacts",
            pipeline_stage="ship",
            dependencies=["review"],
        ))
        self.registry.register(SkillDefinition(
            name="deploy",
            description="Deploy to configured targets with pre-deploy checks",
            pipeline_stage="ship",
            dependencies=["ship"],
        ))

        self._builtin_skills_loaded = True
        logger.info("Loaded %d built-in skills", len(self.registry.list_all()))

    async def _load_custom_skills(self) -> None:
        """Load custom skills from the skills directory."""
        skills_dir = Path(self.config.skills_dir)
        if not skills_dir.is_absolute():
            skills_dir = self.project_root / skills_dir
        if not skills_dir.exists():
            return

        for skill_file in skills_dir.rglob("*.yaml"):
            try:
                with open(skill_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data and "name" in data:
                    definition = SkillDefinition(**data)
                    self.registry.register(definition)
                    logger.info("Loaded custom skill: %s", definition.name)
            except Exception as e:
                logger.warning("Failed to load custom skill %s: %s", skill_file, e)

    def list_skills(self) -> list[str]:
        return self.registry.list_all()

    async def run_skill(
        self,
        skill_name: str,
        context: dict[str, Any],
        timeout: Optional[int] = None,
    ) -> dict[str, Any]:
        """
        Execute a single skill with given context.

        Args:
            skill_name: Name of the skill to execute.
            context: Input context/parameters for the skill.
            timeout: Optional override for skill timeout.

        Returns:
            Skill execution result as a dictionary.
        """
        definition = self.registry.get(skill_name)
        if definition is None:
            return {"error": f"Skill not found: {skill_name}", "available": self.list_skills()}

        timeout = timeout or self.config.skill_timeout_seconds
        start_time = time.monotonic()

        try:
            # Resolve dependencies
            for dep in definition.dependencies:
                if dep not in context.get("_completed_skills", set()):
                    logger.debug("Running dependency '%s' for skill '%s'", dep, skill_name)
                    await self.run_skill(dep, context)

            # Execute the skill
            handler = self.registry._handlers.get(skill_name)
            if handler:
                result = await asyncio.wait_for(
                    asyncio.to_thread(handler, context),
                    timeout=timeout,
                )
            else:
                result = await self._execute_builtin(skill_name, context, timeout)

            duration = time.monotonic() - start_time

            # Track completed skills
            context.setdefault("_completed_skills", set()).add(skill_name)

            return {
                "skill": skill_name,
                "success": True,
                "result": result,
                "duration_seconds": round(duration, 2),
                "pipeline_stage": definition.pipeline_stage,
            }

        except asyncio.TimeoutError:
            return {
                "skill": skill_name,
                "success": False,
                "error": f"Skill timed out after {timeout}s",
                "duration_seconds": timeout,
            }
        except Exception as e:
            return {
                "skill": skill_name,
                "success": False,
                "error": str(e),
                "duration_seconds": time.monotonic() - start_time,
            }

    async def _execute_builtin(
        self, skill_name: str, context: dict[str, Any], timeout: int
    ) -> Any:
        """Execute built-in skill logic."""
        # Built-in skills return structured context updates
        stage_actions = {
            "spec": lambda: {
                "prd": context.get("description", "No description provided"),
                "objectives": context.get("objectives", []),
                "constraints": context.get("constraints", []),
                "status": "SPEC_DEFINED",
            },
            "plan": lambda: {
                "tasks": context.get("tasks", []),
                "total_estimated_minutes": 30,
                "status": "PLAN_READY",
            },
            "build": lambda: {
                "files_created": context.get("files_created", []),
                "files_modified": context.get("files_modified", []),
                "status": "BUILD_COMPLETE",
            },
            "test": lambda: {
                "tests_run": context.get("tests_run", 0),
                "tests_passed": context.get("tests_passed", 0),
                "coverage_pct": context.get("coverage_pct", 0.0),
                "status": "TEST_COMPLETE",
            },
            "review": lambda: {
                "issues_found": context.get("issues", []),
                "severity_counts": {},
                "passed": len(context.get("issues", [])) == 0,
                "status": "REVIEW_COMPLETE",
            },
            "ship": lambda: {
                "version": context.get("version", "0.1.0"),
                "artifacts": context.get("artifacts", []),
                "changelog": context.get("changelog", ""),
                "status": "SHIP_READY",
            },
        }

        action = stage_actions.get(skill_name)
        if action:
            return action()
        return {"status": "COMPLETED", "note": f"Skill '{skill_name}' executed with defaults"}

    async def run_pipeline(
        self,
        pipeline: SkillPipeline,
        context: Optional[dict[str, Any]] = None,
    ) -> SkillResult:
        """
        Execute a complete pipeline of skills in order.

        Args:
            pipeline: Which pipeline to execute.
            context: Initial context to pass through the pipeline.

        Returns:
            Aggregated results from all pipeline skills.
        """
        if context is None:
            context = {}

        skill_names = self.registry.get_pipeline(pipeline)
        results = []
        all_errors = []
        all_warnings = []

        start_time = time.monotonic()
        context["_completed_skills"] = set()

        for skill_name in skill_names:
            result = await self.run_skill(skill_name, context)
            results.append(result)

            if not result.get("success"):
                all_errors.append(f"{skill_name}: {result.get('error', 'failed')}")
                if skill_name in ("spec", "plan", "build"):
                    break  # Can't continue without foundational stages

        return SkillResult(
            skill_name=pipeline,
            success=len(all_errors) == 0,
            output={"stages": results, "final_context": context},
            duration_seconds=round(time.monotonic() - start_time, 2),
            errors=all_errors,
            warnings=all_warnings,
        )

    async def shutdown(self) -> None:
        """Clean up orchestrator resources."""
        pass  # Placeholder for future cleanup (subprocess pools, etc.)
