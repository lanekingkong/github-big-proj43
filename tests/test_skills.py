"""Tests for the skills subsystem."""

import pytest


class TestSpecSkill:
    """Tests for the SPEC skill."""

    @pytest.mark.asyncio
    async def test_basic_spec(self):
        from codeforge.skills.spec import spec_skill
        result = await spec_skill({
            "description": "A simple todo app",
            "objectives": ["Create task", "Delete task", "List tasks"],
        })
        assert result["status"] == "SPEC_DEFINED"
        spec = result["spec"]
        assert spec["title"] == "A simple todo app"
        assert len(spec["user_stories"]) == 3
        assert spec["user_stories"][0]["acceptance_criteria"]

    @pytest.mark.asyncio
    async def test_spec_without_objectives(self):
        from codeforge.skills.spec import spec_skill
        result = await spec_skill({
            "description": "A minimal project",
        })
        assert result["status"] == "SPEC_DEFINED"
        spec = result["spec"]
        assert len(spec["user_stories"]) == 1

    @pytest.mark.asyncio
    async def test_spec_constraints(self):
        from codeforge.skills.spec import spec_skill
        result = await spec_skill({
            "description": "Python web app",
            "constraints": ["Must use FastAPI", "Must have tests"],
        })
        spec = result["spec"]
        assert "Must use FastAPI" in spec["constraints"]


class TestPlanSkill:
    """Tests for the PLAN skill."""

    @pytest.mark.asyncio
    async def test_basic_plan(self):
        from codeforge.skills.plan import plan_skill
        spec = {
            "title": "Test App",
            "user_stories": [
                {
                    "id": "US-001",
                    "role": "developer",
                    "action": "run tests",
                    "goal": "verify code quality",
                    "acceptance_criteria": ["All tests pass"],
                }
            ],
            "risks": ["Performance at scale"],
        }
        result = await plan_skill({"spec": spec})
        assert result["status"] == "PLAN_READY"
        plan = result["plan"]
        assert len(plan["tasks"]) >= 3  # Foundation + feature + test + docs
        assert plan["total_estimated_minutes"] > 0
        # Foundation tasks should be present
        task_ids = [t["id"] for t in plan["tasks"]]
        assert "TASK-001" in task_ids


class TestBuildSkill:
    """Tests for the BUILD skill."""

    @pytest.mark.asyncio
    async def test_build_first_task(self):
        from codeforge.skills.build import build_skill
        plan = {
            "tasks": [
                {
                    "id": "TASK-001",
                    "title": "Setup project",
                    "description": "Initialize project structure",
                    "estimated_minutes": 10,
                    "acceptance_criteria": ["Project directory exists"],
                    "dependencies": [],
                    "tags": ["foundation"],
                },
                {
                    "id": "TASK-002",
                    "title": "Add config",
                    "description": "Add configuration",
                    "estimated_minutes": 15,
                    "acceptance_criteria": ["Config loads"],
                    "dependencies": ["TASK-001"],
                    "tags": ["foundation"],
                },
            ]
        }
        result = await build_skill({"plan": plan})
        assert result["status"] == "BUILDING"
        assert result["current_task"]["id"] == "TASK-001"

    @pytest.mark.asyncio
    async def test_build_blocked_by_dependency(self):
        from codeforge.skills.build import build_skill
        plan = {
            "tasks": [
                {
                    "id": "TASK-001",
                    "title": "Setup",
                    "description": "Init",
                    "estimated_minutes": 10,
                    "acceptance_criteria": [],
                    "dependencies": [],
                    "tags": [],
                },
                {
                    "id": "TASK-002",
                    "title": "Core",
                    "description": "Core",
                    "estimated_minutes": 20,
                    "acceptance_criteria": [],
                    "dependencies": ["TASK-001"],
                    "tags": [],
                },
            ]
        }
        # With TASK-001 not completed, TASK-002 should be blocked
        result = await build_skill({"plan": plan, "_completed_tasks": []})
        assert result["status"] == "BUILDING"
        assert result["current_task"]["id"] == "TASK-001"


class TestLoader:
    """Tests for the skill loader."""

    def test_load_builtin_docs(self):
        from codeforge.skills.loader import SkillLoader
        doc = SkillLoader.load_skill_doc("spec")
        assert "SPEC Skill" in doc
        assert "Requirements Analysis" in doc
        assert "Problem Statement" in doc
        assert "User Stories" in doc

    def test_all_builtin_docs(self):
        from codeforge.skills.loader import SkillLoader
        for skill_name in SkillLoader.BUILTIN_SKILLS:
            doc = SkillLoader.load_skill_doc(skill_name)
            assert len(doc) > 100, f"Skill {skill_name} has empty/short doc"

    def test_load_custom_skills_empty_dir(self, tmp_path):
        from codeforge.skills.loader import SkillLoader
        skills = SkillLoader.load_custom_skills(str(tmp_path))
        assert skills == {}
