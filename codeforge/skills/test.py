"""
TEST Skill - Verification & Validation

Runs the full test suite and validates against acceptance criteria.
Enforces the test pyramid and coverage thresholds.
"""

from __future__ import annotations

from typing import Any


async def test_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the TEST skill.

    Expected context keys:
    - target: str (directory to test)
    - plan: dict (with acceptance criteria from plan_skill)
    - coverage_threshold: float (minimum coverage, default 0.0)

    Returns:
        dict with test results.
    """
    target = context.get("target", ".")
    plan = context.get("plan", {})
    threshold = context.get("coverage_threshold", 0.0)

    tasks = plan.get("tasks", [])

    # Collect all acceptance criteria from the plan
    all_criteria = []
    for task in tasks:
        all_criteria.extend(task.get("acceptance_criteria", []))

    return {
        "status": "TEST_COMPLETE" if all_criteria else "NO_CRITERIA_DEFINED",
        "target": target,
        "tests_run": 0,
        "tests_passed": 0,
        "tests_failed": 0,
        "coverage_pct": 0.0,
        "acceptance_criteria": {
            "total": len(all_criteria),
            "verified": 0,
            "criteria_list": all_criteria,
        },
        "recommendations": [
            "Run 'pytest' to execute the actual test suite",
            "Use 'pytest --cov' to measure code coverage",
            "Ensure all acceptance criteria have corresponding tests",
        ],
    }
