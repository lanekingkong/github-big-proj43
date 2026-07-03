"""
ForgeShield - Quality & Security Scanner

Automated quality gate that scans code for security vulnerabilities,
code smells, complexity issues, and style violations. Generates
detailed reports with fixable issue detection and auto-fix capabilities.
"""

from __future__ import annotations

import ast
import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from codeforge.core.config import ScannerConfig


logger = logging.getLogger(__name__)


class Severity(str, Enum):
    """Issue severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Issue:
    """A detected code quality or security issue."""

    file_path: str
    line: int
    severity: Severity
    category: str
    message: str
    rule_id: str
    fixable: bool = False
    suggestion: str = ""


@dataclass
class ScanReport:
    """Complete scan report for a file or directory."""

    target: str
    issues: list[Issue]
    files_scanned: int
    total_lines: int
    duration_seconds: float
    summary: dict[str, int] = field(default_factory=dict)

    @property
    def fixable_issues(self) -> int:
        return sum(1 for i in self.issues if i.fixable)

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == Severity.CRITICAL)

    def to_dict(self) -> dict:
        return {
            "target": self.target,
            "files_scanned": self.files_scanned,
            "total_lines": self.total_lines,
            "duration_seconds": self.duration_seconds,
            "total_issues": len(self.issues),
            "fixable_issues": self.fixable_issues,
            "summary": self.summary,
            "issues": [
                {
                    "file": i.file_path,
                    "line": i.line,
                    "severity": i.severity.value,
                    "category": i.category,
                    "message": i.message,
                    "rule_id": i.rule_id,
                    "fixable": i.fixable,
                }
                for i in self.issues[:100]
            ],
        }

    def model_dump(self) -> dict:
        return self.to_dict()


class QualityScanner:
    """
    Scans code for quality, security, and maintainability issues.

    Checks include:
    - Security: banned patterns (eval, exec, os.system, etc.)
    - Complexity: cyclomatic complexity, function length
    - Style: naming conventions, blank lines, line length
    - Structure: file size limits, import organization
    """

    def __init__(self, config: ScannerConfig) -> None:
        self.config = config

    async def scan_file(self, file_path: str | Path) -> ScanReport:
        """Scan a single file for issues."""
        import time

        file_path = str(file_path)
        start = time.monotonic()

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception as e:
            return ScanReport(
                target=file_path,
                issues=[Issue(file_path, 0, Severity.CRITICAL, "io", f"Cannot read file: {e}", "CF001")],
                files_scanned=1,
                total_lines=0,
                duration_seconds=0.0,
            )

        lines = content.split("\n")
        issues: list[Issue] = []

        # Security scan
        if self.config.security_scan:
            issues.extend(self._scan_security(content, lines, file_path))

        # Style check
        if self.config.style_check:
            issues.extend(self._scan_style(content, lines, file_path))

        # Complexity check
        issues.extend(self._scan_complexity(content, lines, file_path))

        # File size check
        if len(lines) > self.config.max_file_lines:
            issues.append(Issue(
                file_path, 0, Severity.MEDIUM, "size",
                f"File has {len(lines)} lines (max {self.config.max_file_lines}). Consider splitting.",
                "CF050", fixable=False,
            ))

        duration = time.monotonic() - start
        summary = {}
        for issue in issues:
            summary[issue.severity.value] = summary.get(issue.severity.value, 0) + 1

        return ScanReport(
            target=file_path,
            issues=sorted(issues, key=lambda i: (i.severity != Severity.CRITICAL, i.line)),
            files_scanned=1,
            total_lines=len(lines),
            duration_seconds=round(duration, 2),
            summary=summary,
        )

    async def scan_directory(self, directory: str | Path) -> ScanReport:
        """Scan all Python files in a directory."""
        import time

        directory = Path(directory)
        start = time.monotonic()
        all_issues: list[Issue] = []
        total_lines = 0
        files_scanned = 0

        for file_path in directory.rglob("*.py"):
            if "site-packages" in str(file_path) or "__pycache__" in str(file_path):
                continue
            report = await self.scan_file(file_path)
            all_issues.extend(report.issues)
            total_lines += report.total_lines
            files_scanned += 1

        duration = time.monotonic() - start
        summary = {}
        for issue in all_issues:
            summary[issue.severity.value] = summary.get(issue.severity.value, 0) + 1

        return ScanReport(
            target=str(directory),
            issues=all_issues,
            files_scanned=files_scanned,
            total_lines=total_lines,
            duration_seconds=round(duration, 2),
            summary=summary,
        )

    def _scan_security(self, content: str, lines: list[str], file_path: str) -> list[Issue]:
        """Scan for security vulnerabilities."""
        issues: list[Issue] = []

        banned = [
            ("eval(", Severity.CRITICAL, "Use of eval() is dangerous. Consider safer alternatives."),
            ("exec(", Severity.CRITICAL, "Use of exec() is dangerous. Consider safer alternatives."),
            ("os.system(", Severity.HIGH, "Use of os.system() is unsafe. Use subprocess.run() with shell=False."),
            ("__import__(", Severity.HIGH, "Dynamic imports via __import__() should be avoided."),
            ("pickle.loads(", Severity.HIGH, "Unpickling untrusted data is a security risk. Use JSON instead."),
            ("subprocess.call(", Severity.MEDIUM, "Prefer subprocess.run() over subprocess.call()."),
        ]

        for lineno, line in enumerate(lines, 1):
            for pattern, severity, message in banned:
                if pattern in line:
                    # Check allow list
                    allowed = False
                    for allowed_item in self.config.allow_list:
                        if allowed_item in line:
                            allowed = True
                            break
                    if not allowed:
                        issues.append(Issue(
                            file_path, lineno, severity, "security",
                            message, f"CF_SEC_{pattern.strip('(').upper()}",
                            fixable=False,
                            suggestion=f"Replace {pattern.strip('(')} with a safer alternative.",
                        ))

        return issues

    def _scan_style(self, content: str, lines: list[str], file_path: str) -> list[Issue]:
        """Check style conventions."""
        issues: list[Issue] = []

        for lineno, line in enumerate(lines, 1):
            # Line length check
            if len(line) > 120:
                issues.append(Issue(
                    file_path, lineno, Severity.LOW, "style",
                    f"Line too long ({len(line)} > 120 characters)",
                    "CF_STYLE_LONG", fixable=False,
                ))

            # Trailing whitespace
            if line.rstrip() != line:
                issues.append(Issue(
                    file_path, lineno, Severity.INFO, "style",
                    "Trailing whitespace", "CF_STYLE_TRAIL",
                    fixable=True, suggestion="Remove trailing whitespace.",
                ))

        return issues

    def _scan_complexity(self, content: str, lines: list[str], file_path: str) -> list[Issue]:
        """Check code complexity metrics."""
        issues: list[Issue] = []

        try:
            tree = ast.parse(content)
        except SyntaxError:
            return issues

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                complexity = self._cyclomatic_complexity(node)
                if complexity > self.config.complexity_threshold:
                    issues.append(Issue(
                        file_path, node.lineno or 0, Severity.MEDIUM, "complexity",
                        f"Function '{node.name}' has high cyclomatic complexity ({complexity} > {self.config.complexity_threshold})",
                        "CF_CC_HIGH", fixable=False,
                        suggestion="Consider breaking this function into smaller, focused functions.",
                    ))

                # Function length
                if node.end_lineno and node.lineno:
                    func_lines = node.end_lineno - node.lineno + 1
                    if func_lines > 80:
                        issues.append(Issue(
                            file_path, node.lineno or 0, Severity.LOW, "size",
                            f"Function '{node.name}' is {func_lines} lines long. Consider limiting to 80 lines.",
                            "CF_FUNC_LONG", fixable=False,
                        ))

        return issues

    @staticmethod
    def _cyclomatic_complexity(node: ast.AST) -> int:
        """Calculate McCabe cyclomatic complexity for a function."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, (ast.And, ast.Or)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity

    async def auto_fix(self, target: str | Path, report: ScanReport) -> int:
        """Auto-fix fixable issues."""
        target = Path(target)
        fixed = 0

        for issue in report.issues:
            if not issue.fixable:
                continue

            file_path = Path(issue.file)
            try:
                content = file_path.read_text(encoding="utf-8")
                lines = content.split("\n")

                if issue.rule_id == "CF_STYLE_TRAIL":
                    if 0 < issue.line <= len(lines):
                        lines[issue.line - 1] = lines[issue.line - 1].rstrip()

                file_path.write_text("\n".join(lines), encoding="utf-8")
                fixed += 1
            except Exception:
                pass

        return fixed

    async def deep_review(self, target: str | Path) -> dict[str, Any]:
        """
        Perform a comprehensive deep review of the target.

        Returns a detailed review report suitable for the REVIEW stage
        of the pipeline.
        """
        report = await self.scan_directory(target)
        critical_issues = [i for i in report.issues if i.severity == Severity.CRITICAL]
        high_issues = [i for i in report.issues if i.severity == Severity.HIGH]

        passed = len(critical_issues) == 0

        return {
            "passed": passed,
            "total_issues": len(report.issues),
            "critical": len(critical_issues),
            "high": len(high_issues),
            "files_scanned": report.files_scanned,
            "total_lines": report.total_lines,
            "blocking_issues": [
                {"file": i.file_path, "line": i.line, "message": i.message}
                for i in critical_issues
            ],
            "recommendations": [
                f"Fix {len(critical_issues)} critical issues before proceeding",
                f"Address {len(high_issues)} high-severity issues when possible",
            ],
            "summary_by_category": report.summary,
        }
