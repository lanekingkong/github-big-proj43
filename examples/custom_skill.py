"""
Example 3: Custom Skill Registration

Demonstrates creating and executing custom skills.

Usage:
    python examples/custom_skill.py
"""

import asyncio
from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine
from codeforge.core.orchestrator import Skill


async def main():
    config = CodeForgeConfig(project_name="custom-skill-demo")
    engine = CodeForgeEngine(config)
    await engine.initialize()

    # ── Define a custom skill ──
    custom_skill = Skill(
        name="code_metrics",
        description="Calculate code metrics: cyclomatic complexity, lines of code, maintainability index",
        pipeline_stage="review",
        dependencies=["code_metrics_aggregator"],
    )

    # ── Register it ──
    engine.orchestrator.register_skill(custom_skill, "code_metrics")
    print(f"Registered skill: {custom_skill.name}")
    print(f"  Stage: {custom_skill.pipeline_stage}")
    print(f"  Dependencies: {custom_skill.dependencies}")

    # ── List all skills ──
    print("\nAll registered skills:")
    for name in engine.orchestrator.list_skills():
        definition = engine.orchestrator.registry.get(name)
        if definition:
            print(f"  {name:20s} [{definition.pipeline_stage}] {definition.description[:60]}")

    await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
