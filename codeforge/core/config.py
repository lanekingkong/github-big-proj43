"""
CodeForge Configuration System

Centralized configuration management with support for YAML/JSON files,
environment variables, and programmatic overrides. All config is validated
through Pydantic V2 models.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator


class GraphConfig(BaseModel):
    """Knowledge graph configuration."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    max_file_size_mb: float = 10.0
    supported_languages: list[str] = Field(
        default_factory=lambda: [
            "python", "javascript", "typescript", "rust", "go",
            "java", "cpp", "c", "ruby", "php", "swift", "kotlin",
            "csharp", "scala", "haskell", "lua", "sql", "html",
            "css", "yaml", "json", "toml", "markdown", "shell",
            "dockerfile", "terraform", "proto",
        ]
    )
    db_path: str = ".codeforge/graph.db"
    index_on_init: bool = True
    incremental_indexing: bool = True
    semantic_search_enabled: bool = True

    @field_validator("db_path")
    @classmethod
    def validate_db_path(cls, v: str) -> str:
        return str(Path(v).expanduser().resolve())


class CompressorConfig(BaseModel):
    """Token compression configuration."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    target_compression_ratio: float = Field(default=0.6, ge=0.1, le=0.95)
    cache_enabled: bool = True
    cache_max_entries: int = Field(default=10000, ge=100)
    smart_routing: bool = True
    preserve_comments: bool = False
    preserve_docstrings: bool = True
    compress_json: bool = True
    compress_logs: bool = True
    min_content_length: int = Field(default=100, ge=10)
    output_shaping: bool = True


class SkillConfig(BaseModel):
    """Agent skill orchestration configuration."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    skills_dir: str = ".codeforge/skills"
    auto_detect: bool = True
    max_parallel_skills: int = Field(default=4, ge=1, le=16)
    skill_timeout_seconds: int = Field(default=300, ge=10)
    subagent_enabled: bool = True
    review_gate_enabled: bool = True
    test_gate_enabled: bool = True

    @field_validator("skills_dir")
    @classmethod
    def validate_skills_dir(cls, v: str) -> str:
        return str(Path(v).expanduser().resolve())


class ScannerConfig(BaseModel):
    """Quality scanner configuration."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    security_scan: bool = True
    style_check: bool = True
    complexity_threshold: int = Field(default=15, ge=1)
    min_test_coverage: float = Field(default=0.0, ge=0, le=1)
    max_file_lines: int = Field(default=1000, ge=50)
    banned_patterns: list[str] = Field(
        default_factory=lambda: [
            "eval(",
            "exec(",
            "os.system(",
            "subprocess.call(",
            "__import__(",
            "pickle.loads(",
        ]
    )
    allow_list: list[str] = Field(default_factory=list)


class DeployConfig(BaseModel):
    """Deployment configuration."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = True
    targets: list[str] = Field(default_factory=lambda: ["github", "docker", "pypi"])
    auto_tag: bool = True
    tag_prefix: str = "v"
    pre_deploy_checks: bool = True
    notify_on_deploy: bool = False


class CodeForgeConfig(BaseModel):
    """Root configuration for CodeForge platform."""

    model_config = ConfigDict(extra="forbid")

    project_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    project_name: str = "codeforge-project"
    project_root: str = "."
    version: str = "0.1.0"

    graph: GraphConfig = Field(default_factory=GraphConfig)
    compressor: CompressorConfig = Field(default_factory=CompressorConfig)
    skills: SkillConfig = Field(default_factory=SkillConfig)
    scanner: ScannerConfig = Field(default_factory=ScannerConfig)
    deploy: DeployConfig = Field(default_factory=DeployConfig)

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    working_dir: str = "."

    @field_validator("project_root", "working_dir")
    @classmethod
    def validate_dir(cls, v: str) -> str:
        p = Path(v).expanduser().resolve()
        return str(p)

    @classmethod
    def from_file(cls, path: str | Path) -> "CodeForgeConfig":
        """Load configuration from YAML or JSON file."""
        path = Path(path).expanduser().resolve()
        if not path.exists():
            return cls()

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        return cls(**data)

    @classmethod
    def from_env(cls) -> "CodeForgeConfig":
        """Load configuration from environment variables with CF_ prefix."""
        data: dict[str, Any] = {}
        for key, value in os.environ.items():
            if key.startswith("CF_"):
                config_key = key[3:].lower()
                parts = config_key.split("__")
                if len(parts) == 1:
                    data[parts[0]] = value
                elif len(parts) == 2:
                    section, field = parts
                    if section not in data:
                        data[section] = {}
                    data[section][field] = value
        return cls(**data) if data else cls()

    def to_file(self, path: str | Path) -> None:
        """Save configuration to YAML file."""
        path = Path(path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            yaml.safe_dump(self.model_dump(), f, default_flow_style=False, sort_keys=False)

    def ensure_directories(self) -> None:
        """Create necessary directories for the project."""
        dirs = [
            Path(self.project_root) / ".codeforge",
            Path(self.project_root) / self.graph.db_path,
            Path(self.project_root) / self.skills.skills_dir,
        ]
        for d in dirs:
            if str(d).endswith(".db"):
                d = d.parent
            d.mkdir(parents=True, exist_ok=True)
