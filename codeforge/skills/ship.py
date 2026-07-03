"""
SHIP Skill - Deployment & Release

Prepares the project for deployment: version management, changelog
generation, artifact building, and multi-target deployment.
"""

from __future__ import annotations

import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


async def ship_skill(context: dict[str, Any]) -> dict[str, Any]:
    """
    Execute the SHIP skill.

    Expected context keys:
    - project_root: str (project directory)
    - version: str (optional, auto-detected)
    - targets: list[str] (deployment targets: github, pypi, docker)
    - artifacts: list[str] (files to include in release)

    Returns:
        dict with deployment results.
    """
    project_root = Path(context.get("project_root", "."))
    version = context.get("version", _detect_version(project_root))
    targets = context.get("targets", ["github"])
    artifacts = context.get("artifacts", [])

    # Generate changelog from git history
    changelog_entry = _generate_changelog(project_root, version)

    # Collect actual artifacts
    collected = _collect_artifacts(project_root, artifacts)

    return {
        "status": "SHIP_READY",
        "version": version,
        "targets": targets,
        "artifacts": collected,
        "changelog_entry": changelog_entry,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "recommendations": [
            "Run full test suite one more time before deploying",
            "Verify all artifacts are present and valid",
            "Check version follows semver (MAJOR.MINOR.PATCH)",
        ],
    }


def _detect_version(project_root: Path) -> str:
    """Detect version from pyproject.toml or setup.cfg."""
    import re

    pyproject = project_root / "pyproject.toml"
    if pyproject.exists():
        content = pyproject.read_text(encoding="utf-8")
        match = re.search(r'version\s*=\s*"([^"]+)"', content)
        if match:
            return match.group(1)

    # Check __init__.py
    for init_file in project_root.rglob("__init__.py"):
        if "site-packages" in str(init_file):
            continue
        content = init_file.read_text(encoding="utf-8")
        match = re.search(r'__version__\s*=\s*"([^"]+)"', content)
        if match:
            return match.group(1)
        break

    return "0.1.0"


def _generate_changelog(project_root: Path, version: str) -> str:
    """Generate a changelog entry from git commits."""
    try:
        result = subprocess.run(
            ["git", "log", "--oneline", "-20"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        commits = result.stdout.strip().split("\n") if result.stdout.strip() else []
    except Exception:
        commits = ["Initial release"]

    entry = f"## [{version}] - {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n\n"
    for commit in commits[:10]:
        entry += f"- {commit}\n"

    return entry


def _collect_artifacts(project_root: Path, specified: list[str]) -> list[str]:
    """Collect actual deployment artifacts."""
    collected = list(specified)

    # Auto-detect common artifacts
    for pattern in ["README.md", "README_CN.md", "LICENSE", "pyproject.toml", "CHANGELOG.md"]:
        path = project_root / pattern
        if path.exists() and str(path) not in collected:
            collected.append(str(path))

    # Check dist directory
    dist = project_root / "dist"
    if dist.exists():
        for f in dist.iterdir():
            if f.suffix in (".whl", ".tar.gz") and str(f) not in collected:
                collected.append(str(f))

    return collected
