"""
ForgeDeploy - One-Click Deployment Engine

Handles deployment preparation, artifact generation, version management,
and multi-target deployment (GitHub Releases, PyPI, Docker, etc.).
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from codeforge.core.config import DeployConfig


logger = logging.getLogger(__name__)


@dataclass
class DeployTarget:
    """Configuration for a deployment target."""

    name: str
    enabled: bool = True
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class DeployResult:
    """Result of a deployment operation."""

    success: bool
    target: str
    version: str
    artifacts: list[str]
    duration_seconds: float
    error: str = ""

    def model_dump(self) -> dict:
        return {
            "success": self.success,
            "target": self.target,
            "version": self.version,
            "artifacts": self.artifacts,
            "duration_seconds": self.duration_seconds,
            "error": self.error,
        }


class Deployer:
    """
    Manages deployment across multiple targets.

    Supports:
    - GitHub Releases (git tag + push)
    - PyPI (build + twine upload)
    - Docker (build + push)
    - Custom targets via plugins
    """

    def __init__(self, config: DeployConfig, project_root: str) -> None:
        self.config = config
        self.project_root = Path(project_root)

    async def prepare(self) -> DeployResult:
        """Prepare artifacts for deployment without actually deploying."""
        import time

        start = time.monotonic()
        artifacts = []

        # Check pre-deploy conditions
        if self.config.pre_deploy_checks:
            checks = await self._run_pre_deploy_checks()
            if not checks["passed"]:
                return DeployResult(
                    success=False,
                    target="prepare",
                    version="",
                    artifacts=[],
                    duration_seconds=time.monotonic() - start,
                    error=f"Pre-deploy checks failed: {checks['failures']}",
                )

        # Determine version
        version = await self._determine_version()
        if not version:
            version = "0.1.0"

        # Collect artifacts
        pyproject_path = self.project_root / "pyproject.toml"
        if pyproject_path.exists():
            artifacts.append(str(pyproject_path))

        readme_path = self.project_root / "README.md"
        if readme_path.exists():
            artifacts.append(str(readme_path))

        license_path = self.project_root / "LICENSE"
        if license_path.exists():
            artifacts.append(str(license_path))

        # Check for distribution packages
        dist_dir = self.project_root / "dist"
        if dist_dir.exists():
            for dist_file in dist_dir.iterdir():
                if dist_file.suffix in (".whl", ".tar.gz"):
                    artifacts.append(str(dist_file))

        duration = time.monotonic() - start
        return DeployResult(
            success=True,
            target="prepare",
            version=version,
            artifacts=artifacts,
            duration_seconds=round(duration, 2),
        )

    async def _run_pre_deploy_checks(self) -> dict[str, Any]:
        """Run validation checks before deployment."""
        failures = []

        # Check for README
        if not (self.project_root / "README.md").exists():
            failures.append("Missing README.md")

        # Check for LICENSE
        if not (self.project_root / "LICENSE").exists():
            failures.append("Missing LICENSE file")

        # Check for version in pyproject.toml
        pyproject = self.project_root / "pyproject.toml"
        if pyproject.exists():
            content = pyproject.read_text(encoding="utf-8")
            if 'version =' not in content:
                failures.append("No version defined in pyproject.toml")

        return {
            "passed": len(failures) == 0,
            "failures": failures,
            "total_checks": 3,
            "passed_checks": 3 - len(failures),
        }

    async def _determine_version(self) -> str:
        """Determine the current version from pyproject.toml."""
        pyproject = self.project_root / "pyproject.toml"
        if not pyproject.exists():
            return ""

        content = pyproject.read_text(encoding="utf-8")
        match = re.search(r'version\s*=\s*"([^"]+)"', content)
        if match:
            return match.group(1)
        return ""

    async def deploy_to_github(self, version: str, token: str = "") -> DeployResult:
        """Prepare for GitHub release deployment."""
        import subprocess
        import time

        start = time.monotonic()

        try:
            # Check git status
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.stdout.strip():
                subprocess.run(
                    ["git", "add", "-A"],
                    cwd=str(self.project_root),
                    capture_output=True,
                    timeout=30,
                )
                subprocess.run(
                    ["git", "commit", "-m", f"chore: prepare release {version}"],
                    cwd=str(self.project_root),
                    capture_output=True,
                    timeout=30,
                )

            # Create tag
            tag = f"{self.config.tag_prefix}{version}"
            subprocess.run(
                ["git", "tag", "-a", tag, "-m", f"Release {version}"],
                cwd=str(self.project_root),
                capture_output=True,
                timeout=30,
            )

            return DeployResult(
                success=True,
                target="github",
                version=version,
                artifacts=[f"git tag: {tag}"],
                duration_seconds=round(time.monotonic() - start, 2),
            )

        except subprocess.TimeoutExpired:
            return DeployResult(
                success=False,
                target="github",
                version=version,
                artifacts=[],
                duration_seconds=0.0,
                error="Git operation timed out",
            )
        except Exception as e:
            return DeployResult(
                success=False,
                target="github",
                version=version,
                artifacts=[],
                duration_seconds=0.0,
                error=str(e),
            )
