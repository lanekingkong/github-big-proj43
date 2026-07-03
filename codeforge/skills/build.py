"""
BUILD Skill - Incremental Implementation with TDD

Implements tasks from the PLAN one at a time following the
RED → GREEN → REFACTOR cycle.
"""

from __future__ import annotations

from typing import Any


async def build_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the BUILD skill.

    Takes the PLAN output and guides incremental implementation.

    Expected context keys:
    - plan: dict (from plan_skill output)
    - target: str (directory to build in)

    Returns:
        dict with build results.
    """
    plan = context.get("plan", {})
    tasks = plan.get("tasks", [])
    target = context.get("target", ".")

    completed_tasks = context.get("_completed_tasks", [])

    # Find the next uncompleted task
    next_task = None
    for task in tasks:
        if task["id"] not in completed_tasks:
            # Check dependencies
            deps_met = all(d in completed_tasks for d in task.get("dependencies", []))
            if deps_met:
                next_task = task
                break

    if next_task is None:
        if len(completed_tasks) >= len(tasks):
            return {
                "status": "BUILD_COMPLETE",
                "completed": len(completed_tasks),
                "total": len(tasks),
                "message": "All tasks completed.",
            }
        else:
            blocked = [t for t in tasks if t["id"] not in completed_tasks]
            return {
                "status": "BLOCKED",
                "blocked_tasks": [t["id"] for t in blocked],
                "message": f"{len(blocked)} tasks blocked by unmet dependencies.",
            }

    return {
        "status": "BUILDING",
        "current_task": next_task,
        "completed_count": len(completed_tasks),
        "total_count": len(tasks),
        "instructions": _build_instructions(next_task),
    }


def _build_instructions(task: dict) -> dict[str, str]:
    """Generate build instructions for a task."""
    return {
        "step_1_red": f"Write a failing test for: {task['title']}",
        "step_2_green": "Implement the minimal code to make the test pass",
        "step_3_refactor": "Clean up code while keeping tests green",
        "step_4_commit": f"Commit with message: feat: {task['title']}",
        "acceptance_criteria": task.get("acceptance_criteria", []),
        "estimated_time": f"{task.get('estimated_minutes', 15)} minutes",
    }
