"""
SPEC Skill - Requirements Analysis & Specification Generation

The entry point of the CodeForge pipeline. Transforms user requirements
into structured, actionable specifications.

Flow:
    Interview → Problem Statement → User Stories → Acceptance Criteria → PRD

This is a pure workflow skill - it structures information, it doesn't generate code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class UserStory:
    """A single user story with acceptance criteria."""

    id: str
    role: str
    action: str
    goal: str
    acceptance_criteria: list[str] = field(default_factory=list)
    priority: str = "P2"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "role": self.role,
            "action": self.action,
            "goal": self.goal,
            "acceptance_criteria": self.acceptance_criteria,
            "priority": self.priority,
        }


@dataclass
class Specification:
    """Complete project specification."""

    title: str
    problem_statement: str
    target_users: list[str]
    user_stories: list[UserStory]
    non_goals: list[str]
    constraints: list[str]
    success_metrics: list[str]
    risks: list[str]

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "problem_statement": self.problem_statement,
            "target_users": self.target_users,
            "user_stories": [s.to_dict() for s in self.user_stories],
            "non_goals": self.non_goals,
            "constraints": self.constraints,
            "success_metrics": self.success_metrics,
            "risks": self.risks,
        }


async def spec_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the SPEC skill.

    Takes a raw description and produces a structured specification.

    Expected context keys:
    - description: str (the raw project description)
    - objectives: list[str] (optional, explicit objectives)
    - constraints: list[str] (optional, known constraints)

    Returns:
        dict with structured specification.
    """
    description = context.get("description", "No description provided")
    objectives = context.get("objectives", [])
    constraints = context.get("constraints", [])

    # Generate a basic specification from the description
    spec = Specification(
        title=_extract_title(description),
        problem_statement=description,
        target_users=_infer_users(description),
        user_stories=_generate_stories(description, objectives),
        non_goals=_infer_non_goals(description),
        constraints=constraints or _infer_constraints(description),
        success_metrics=_generate_metrics(description),
        risks=_identify_risks(description),
    )

    return {
        "spec": spec.to_dict(),
        "status": "SPEC_DEFINED",
        "next_skill": "plan",
    }


def _extract_title(description: str) -> str:
    """Extract a project title from the description."""
    first_line = description.strip().split("\n")[0]
    if len(first_line) > 80:
        words = first_line.split()[:8]
        return " ".join(words) + "..."
    return first_line


def _infer_users(description: str) -> list[str]:
    """Infer target users from description keywords."""
    users = []
    desc_lower = description.lower()
    if any(w in desc_lower for w in ["developer", "coder", "programmer"]):
        users.append("Software Developers")
    if any(w in desc_lower for w in ["team", "enterprise", "company", "business"]):
        users.append("Engineering Teams")
    if any(w in desc_lower for w in ["user", "consumer", "customer"]):
        users.append("End Users")
    if not users:
        users.append("General Users")
    return users


def _generate_stories(description: str, objectives: list[str]) -> list[UserStory]:
    """Generate user stories from description and objectives."""
    if objectives:
        return [
            UserStory(
                id=f"US-{i+1:03d}",
                role="user",
                action=obj[:60],
                goal=f"Successfully complete: {obj[:60]}",
                acceptance_criteria=[f"Can accomplish: {obj}"],
            )
            for i, obj in enumerate(objectives)
        ]

    return [
        UserStory(
            id="US-001",
            role="user",
            action=description[:60],
            goal="Achieve the intended outcome",
            acceptance_criteria=["Core functionality works as expected"],
        )
    ]


def _infer_non_goals(description: str) -> list[str]:
    """Identify what this project is NOT doing."""
    return [
        "Enterprise SSO integration (out of scope for v1)",
        "Mobile native apps (web-first approach)",
        "Real-time collaboration (async-first)",
    ]


def _infer_constraints(description: str) -> list[str]:
    """Infer technical constraints."""
    desc_lower = description.lower()
    constraints = ["Must be open source (MIT License)"]
    if "python" in desc_lower:
        constraints.append("Python 3.11+ compatibility")
    if "web" in desc_lower:
        constraints.append("Must work on modern browsers (Chrome, Firefox, Safari)")
    return constraints


def _generate_metrics(description: str) -> list[str]:
    """Generate success metrics."""
    return [
        "All core user stories implemented and tested",
        "Test coverage > 80%",
        "Documentation complete with examples",
        "CI/CD pipeline passing",
    ]


def _identify_risks(description: str) -> list[str]:
    """Identify project risks."""
    return [
        "Scope creep - features beyond MVP",
        "Dependency breaking changes",
        "Performance at scale",
    ]
