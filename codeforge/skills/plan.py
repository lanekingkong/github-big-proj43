"""
PLAN Skill - Task Decomposition & Sprint Planning

Breaks the SPEC down into small, verifiable, ordered tasks following the
thin vertical slice principle.

Output:
    A prioritized task list with estimates, dependencies, and per-task AC.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Task:
    """A single atomic development task."""

    id: str
    title: str
    description: str
    estimated_minutes: int
    acceptance_criteria: list[str]
    dependencies: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "estimated_minutes": self.estimated_minutes,
            "acceptance_criteria": self.acceptance_criteria,
            "dependencies": self.dependencies,
            "tags": self.tags,
        }


@dataclass
class Plan:
    """Complete implementation plan."""

    title: str
    tasks: list[Task]
    total_estimated_minutes: int
    phases: list[str]
    risk_items: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "tasks": [t.to_dict() for t in self.tasks],
            "total_estimated_minutes": self.total_estimated_minutes,
            "phases": self.phases,
            "risk_items": self.risk_items,
        }


async def plan_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the PLAN skill.

    Takes the SPEC output and decomposes it into actionable tasks.

    Expected context keys:
    - spec: dict (from spec_skill output)
    - constraints: list[str]

    Returns:
        dict with plan structure.
    """
    spec = context.get("spec", {})
    user_stories = spec.get("user_stories", [])

    tasks = _decompose_stories(user_stories)
    total_minutes = sum(t.estimated_minutes for t in tasks)

    plan = Plan(
        title=spec.get("title", "Unnamed Project"),
        tasks=tasks,
        total_estimated_minutes=total_minutes,
        phases=["Foundation", "Core Features", "Polish", "Ship"],
        risk_items=spec.get("risks", []),
    )

    return {
        "plan": plan.to_dict(),
        "status": "PLAN_READY",
        "next_skill": "build",
    }


def _decompose_stories(stories: list[dict]) -> list[Task]:
    """Decompose user stories into atomic tasks."""
    tasks = []

    # Phase 1: Foundation tasks (always needed)
    tasks.append(Task(
        id="TASK-001",
        title="Initialize project structure",
        description="Set up directory structure, package config, and virtual environment.",
        estimated_minutes=10,
        acceptance_criteria=[
            "pyproject.toml exists with correct metadata",
            "Directory structure follows project conventions",
            "Virtual environment can be created and activated",
        ],
        tags=["foundation", "setup"],
    ))

    tasks.append(Task(
        id="TASK-002",
        title="Create configuration system",
        description="Implement Pydantic-based configuration with YAML/ENV support.",
        estimated_minutes=15,
        acceptance_criteria=[
            "Config loads from YAML file",
            "Config loads from environment variables",
            "Validation catches invalid values",
        ],
        dependencies=["TASK-001"],
        tags=["foundation"],
    ))

    tasks.append(Task(
        id="TASK-003",
        title="Set up logging and error handling",
        description="Configure structured logging and global error handlers.",
        estimated_minutes=10,
        acceptance_criteria=[
            "Log output goes to stdout and file",
            "Log levels are configurable",
            "Unhandled exceptions are caught and logged",
        ],
        dependencies=["TASK-001"],
        tags=["foundation"],
    ))

    # Phase 2: Core features from user stories
    for i, story in enumerate(stories):
        story_id = story.get("id", f"US-{i+1:03d}")
        role = story.get("role", "user")
        action = story.get("action", "perform action")
        criteria = story.get("acceptance_criteria", [])

        tasks.append(Task(
            id=f"TASK-{len(tasks)+1:03d}",
            title=f"Implement: {action[:50]}",
            description=f"As a {role}, I want to {action} so that {story.get('goal', 'achieve outcome')}.",
            estimated_minutes=20,
            acceptance_criteria=criteria or [f"Can perform: {action}"],
            dependencies=["TASK-001", "TASK-002"],
            tags=["feature", story_id],
        ))

        # Add test task for each feature
        tasks.append(Task(
            id=f"TASK-{len(tasks)+1:03d}",
            title=f"Write tests for: {action[:50]}",
            description=f"Write comprehensive unit and integration tests for the feature.",
            estimated_minutes=15,
            acceptance_criteria=[
                f"Unit tests cover {action}",
                "Edge cases tested",
                "Coverage > 80%",
            ],
            dependencies=[f"TASK-{len(tasks):03d}"],
            tags=["test", story_id],
        ))

    # Phase 4: Ship tasks
    tasks.append(Task(
        id=f"TASK-{len(tasks)+1:03d}",
        title="Write documentation",
        description="Create README, API docs, and examples.",
        estimated_minutes=20,
        acceptance_criteria=[
            "README.md complete with installation and usage",
            "README_CN.md with Chinese translation",
            "CONTRIBUTING.md with guidelines",
            "CHANGELOG.md started",
        ],
        tags=["documentation"],
    ))

    return tasks
