"""
CodeForge Skills Module

The skills system is the heart of ForgeFlow. Each skill is a self-contained
engineering workflow packaged as a Markdown definition. Skills can be executed
individually or in pipelines (SPEC→PLAN→BUILD→TEST→REVIEW→SHIP).

The loader discovers and registers skills from built-in definitions and
user-defined YAML files in .codeforge/skills/.
"""

from codeforge.skills.loader import SkillLoader
from codeforge.skills.spec import spec_skill
from codeforge.skills.plan import plan_skill
from codeforge.skills.build import build_skill
from codeforge.skills.test import test_skill
from codeforge.skills.review import review_skill
from codeforge.skills.ship import ship_skill

__all__ = [
    "SkillLoader",
    "spec_skill",
    "plan_skill",
    "build_skill",
    "test_skill",
    "review_skill",
    "ship_skill",
]
