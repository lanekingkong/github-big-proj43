"""
Skill Loader - Dynamic skill discovery and registration.

Discovers skills from:
1. Built-in Python modules (codeforge.skills.*)
2. YAML definitions in .codeforge/skills/ directory
3. User-provided Markdown skill documents
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml


logger = logging.getLogger(__name__)


class SkillLoader:
    """Loads and manages skills from various sources."""

    BUILTIN_SKILLS: dict[str, str] = {
        "spec": "spec",
        "plan": "plan",
        "build": "build",
        "test": "test",
        "review": "review",
        "ship": "ship",
    }

    @classmethod
    def load_skill_doc(cls, skill_name: str) -> str:
        """Load the markdown documentation for a built-in skill."""
        skill_map = {
            "spec": cls._load_spec_doc(),
            "plan": cls._load_plan_doc(),
            "build": cls._load_build_doc(),
            "test": cls._load_test_doc(),
            "review": cls._load_review_doc(),
            "ship": cls._load_ship_doc(),
        }
        return skill_map.get(skill_name, f"# {skill_name}\n\nSkill documentation not found.")

    @staticmethod
    def _load_spec_doc() -> str:
        return """# SPEC Skill - Requirements Analysis

## Purpose
Define what you're building before building it. Transform vague ideas into
actionable specifications through structured analysis.

## Process
1. **Problem Statement** - What problem are you solving? Who is it for?
2. **User Stories** - Who will use this and what will they do?
3. **Acceptance Criteria** - How will we know it's done?
4. **Non-Goals** - What are we explicitly NOT building?
5. **Constraints** - Technical, timeline, resource limitations

## Output
A PRD (Product Requirements Document) with clear, testable acceptance criteria.
"""

    @staticmethod
    def _load_plan_doc() -> str:
        return """# PLAN Skill - Task Decomposition

## Purpose
Break down the spec into small, verifiable tasks. Each task should be
completable in < 30 minutes with clear acceptance criteria.

## Principles
- **Thin Vertical Slices**: Each task delivers a complete, testable increment
- **Dependency Ordering**: Tasks ordered so each builds on the previous
- **No Big Tasks**: If a task takes > 1 hour, split it further
- **Test First**: Every task includes test criteria

## Output
A prioritized task list with estimates, dependencies, and acceptance criteria.
"""

    @staticmethod
    def _load_build_doc() -> str:
        return """# BUILD Skill - Incremental Implementation

## Purpose
Implement tasks one at a time with TDD. Each task produces a passing test
before moving to the next.

## Workflow
1. Pick the next task from the plan
2. Write the test first (RED)
3. Implement minimal code to pass (GREEN)
4. Refactor while tests pass (REFACTOR)
5. Commit and move to next task

## Guardrails
- Never skip tests
- Never implement more than the current task requires
- Commit after each GREEN phase
- If stuck > 15 min, flag for help
"""

    @staticmethod
    def _load_test_doc() -> str:
        return """# TEST Skill - Verification

## Purpose
Verify that all acceptance criteria are met. Run full test suite and
check coverage.

## Checks
1. **Unit Tests**: All unit tests pass
2. **Integration Tests**: Components work together
3. **Edge Cases**: Boundary conditions tested
4. **Coverage**: > 80% line coverage (configurable)
5. **Performance**: No regression in benchmarks

## Output
Test report with pass/fail counts, coverage percentage, and failures list.
"""

    @staticmethod
    def _load_review_doc() -> str:
        return """# REVIEW Skill - Code Review & Quality Gate

## Purpose
Review all changes against the plan. Catch bugs, enforce standards,
and ensure code quality before shipping.

## Review Checklist
1. **Correctness**: Does it implement the spec correctly?
2. **Security**: Any vulnerabilities introduced?
3. **Performance**: Any obvious bottlenecks?
4. **Style**: Follows project conventions?
5. **Tests**: Adequate coverage?
6. **Documentation**: New code well-documented?

## Severity Levels
- **CRITICAL**: Security vulnerability, data loss, crash risk
- **HIGH**: Logic error, broken acceptance criteria
- **MEDIUM**: Performance, maintainability
- **LOW**: Style, minor improvements
"""

    @staticmethod
    def _load_ship_doc() -> str:
        return """# SHIP Skill - Deployment

## Purpose
Prepare and execute deployment. Version bump, changelog generation,
artifact building, and release to configured targets.

## Process
1. **Validate**: Run all tests one final time
2. **Version**: Bump version following semver
3. **Changelog**: Generate from commit history
4. **Build**: Create distribution packages
5. **Deploy**: Push to configured targets (GitHub, PyPI, Docker)
6. **Verify**: Confirm deployment succeeded
7. **Notify**: Alert team if configured
"""

    @classmethod
    def load_custom_skills(cls, skills_dir: str | Path) -> dict[str, dict[str, Any]]:
        """Load custom skill definitions from a directory."""
        skills_dir = Path(skills_dir)
        custom_skills: dict[str, dict[str, Any]] = {}

        if not skills_dir.exists():
            return custom_skills

        for yaml_file in skills_dir.rglob("*.yaml"):
            try:
                with open(yaml_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data and "name" in data:
                    custom_skills[data["name"]] = data
                    logger.info("Loaded custom skill '%s' from %s", data["name"], yaml_file)
            except Exception as e:
                logger.warning("Failed to load skill from %s: %s", yaml_file, e)

        return custom_skills
