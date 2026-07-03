"""
REVIEW Skill - Code Review & Quality Gate

Performs comprehensive code review against the specification.
Checks for correctness, security, performance, style, and completeness.
"""

from __future__ import annotations

from typing import Any


async def review_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the REVIEW skill.

    Expected context keys:
    - spec: dict (from spec_skill)
    - plan: dict (from plan_skill)
    - scanner_report: dict (from ForgeShield scanner)
    - issues: list (list of detected issues)

    Returns:
        dict with review results.
    """
    spec = context.get("spec", {})
    plan = context.get("plan", {})
    issues = context.get("issues", [])
    scanner_report = context.get("scanner_report", {})

    # Categorize issues by severity
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    for issue in issues:
        sev = issue.get("severity", "low")
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    # Gate conditions
    passed = (
        severity_counts.get("critical", 0) == 0
        and severity_counts.get("high", 0) <= 2
    )

    # Check against spec
    spec_completeness = _check_spec_completeness(spec, plan)

    review_result = {
        "passed": passed,
        "issues_found": len(issues),
        "severity_counts": severity_counts,
        "spec_completeness": spec_completeness,
        "scanner_report": scanner_report,
        "status": "REVIEW_COMPLETE",
        "blocking_issues": [i for i in issues if i.get("severity") == "critical"],
        "recommendations": [],
    }

    if severity_counts.get("critical", 0) > 0:
        review_result["recommendations"].append(
            "Fix all critical issues before shipping"
        )
    if severity_counts.get("high", 0) > 0:
        review_result["recommendations"].append(
            f"Address {severity_counts['high']} high-severity issues"
        )
    if not spec_completeness.get("complete", True):
        review_result["recommendations"].append(
            "Some acceptance criteria not yet verified"
        )

    return review_result


def _check_spec_completeness(spec: dict, plan: dict) -> dict:
    """Check if all spec items have been addressed."""
    user_stories = spec.get("user_stories", [])
    tasks = plan.get("tasks", [])

    story_ids = [s.get("id", "") for s in user_stories]
    task_tags = set()
    for t in tasks:
        for tag in t.get("tags", []):
            task_tags.add(tag)

    covered = [sid for sid in story_ids if sid in task_tags]
    uncovered = [sid for sid in story_ids if sid not in task_tags]

    return {
        "complete": len(uncovered) == 0,
        "total_stories": len(story_ids),
        "covered_stories": len(covered),
        "uncovered_stories": uncovered,
    }
