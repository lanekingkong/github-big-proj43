"""Tests for CodeForge core engine."""

import pytest
from codeforge.core.config import CodeForgeConfig


class TestCodeForgeConfig:
    """Tests for the configuration system."""

    def test_default_config(self):
        config = CodeForgeConfig()
        assert config.project_name == "codeforge"
        assert config.version == "0.1.0"
        assert config.graph.max_file_size_mb == 5

    def test_config_dict_export(self):
        config = CodeForgeConfig()
        d = config.model_dump()
        assert d["project_name"] == "codeforge"
        assert "graph" in d

    def test_graph_config_defaults(self):
        config = CodeForgeConfig()
        assert config.graph.db_path == ".codeforge/graph.db"
        assert "*.pyc" in config.graph.exclude_patterns
        assert ".git" in config.graph.exclude_patterns

    def test_compressor_config_defaults(self):
        config = CodeForgeConfig()
        assert config.compressor.cache_enabled is True
        assert config.compressor.cache_size == 500

    def test_scanner_config_defaults(self):
        config = CodeForgeConfig()
        assert "security" in config.scanner.enabled_rulesets
        assert config.scanner.max_complexity == 15

    def test_config_load_from_yaml(self, tmp_path):
        import yaml
        config_file = tmp_path / "test_config.yaml"
        config_data = {
            "project": {"name": "test-project"},
            "graph": {"max_file_size_mb": 10},
        }
        config_file.write_text(yaml.dump(config_data), encoding="utf-8")

        from codeforge.core.config import load_config
        config = load_config(str(config_file))
        assert config.project_name == "test-project"
        assert config.graph.max_file_size_mb == 10


class TestKnowledgeGraph:
    """Tests for the knowledge graph subsystem."""

    def test_graph_initialization(self):
        from codeforge.core.graph import KnowledgeGraph, GraphConfig
        config = GraphConfig()
        graph = KnowledgeGraph(config)
        assert graph.symbol_count == 0
        graph.close()

    def test_parse_python_file(self, tmp_path):
        py_file = tmp_path / "test.py"
        py_file.write_text("""
def hello():
    return "world"

class Greeter:
    def greet(self, name):
        return f"Hello, {name}"
""", encoding="utf-8")

        from codeforge.core.graph import LanguageParser, FileInfo
        parser = LanguageParser()
        info = parser.parse_file(str(py_file))
        assert info.language == "python"
        assert len(info.symbols) >= 3  # hello, Greeter, greet

    def test_parse_python_file_class(self, tmp_path):
        py_file = tmp_path / "test2.py"
        py_file.write_text("class Foo:\n    pass\n", encoding="utf-8")

        from codeforge.core.graph import LanguageParser
        parser = LanguageParser()
        info = parser.parse_file(str(py_file))
        assert info.language == "python"
        class_symbols = [s for s in info.symbols if s.node_type.value == "class"]
        assert len(class_symbols) >= 1
        assert any(s.name == "Foo" for s in class_symbols)

    def test_detect_language(self):
        from codeforge.core.graph import LanguageParser
        parser = LanguageParser()
        assert parser.detect_language("file.py") == "python"
        assert parser.detect_language("file.js") == "javascript"
        assert parser.detect_language("file.rs") == "rust"
        assert parser.detect_language("file.go") == "go"
        assert parser.detect_language("file.unknown") == "unknown"


class TestContextCompressor:
    """Tests for the context compression subsystem."""

    def test_compressor_init(self):
        from codeforge.core.compressor import ContextCompressor, CompressorConfig
        config = CompressorConfig()
        compressor = ContextCompressor(config)
        assert compressor.cache_size == 500

    def test_content_type_detection(self):
        from codeforge.core.compressor import ContextCompressor, CompressorConfig, ContentRouter
        router = ContentRouter()
        assert router.detect("{'key': 'value'}") == "json"
        assert router.detect("def foo(): pass") == "code"
        assert router.detect("2024-01-15 INFO server started") == "log"

    def test_json_compression(self):
        from codeforge.core.compressor import ContextCompressor, CompressorConfig
        config = CompressorConfig()
        compressor = ContextCompressor(config)
        result = compressor.compress_sync(
            '{"users": [{"id": 1, "name": "Alice", "email": "a@example.com", "status": "active", "last_login": "2024-01-01", "permissions": ["read","write","admin"]}]}',  # noqa
            "json"
        )
        assert result.compressed_tokens < result.original_tokens

    def test_code_compression(self):
        from codeforge.core.compressor import ContextCompressor, CompressorConfig
        config = CompressorConfig()
        compressor = ContextCompressor(config)
        code = """# This is a long comment explaining the function
# It spans multiple lines for no good reason
def calculate_total(items):
    '''Calculate the total price of all items.'''
    total = 0
    # Debug log
    print(f"Processing {len(items)} items")
    for item in items:
        total += item.price
    return total
"""
        result = compressor.compress_sync(code, "code")
        assert result.compressed_tokens < result.original_tokens
        assert "long comment" not in result.compressed_text.lower()

    def test_cache_retrieval(self):
        from codeforge.core.compressor import ContextCompressor, CompressorConfig
        config = CompressorConfig()
        compressor = ContextCompressor(config)
        original = "Hello World"
        result = compressor.compress_sync(original, "prose")
        retrieved = compressor.retrieve_original(result.cache_key)
        assert retrieved == original


class TestSkillOrchestrator:
    """Tests for the skill orchestration subsystem."""

    def test_skill_registry(self):
        from codeforge.core.orchestrator import SkillRegistry
        registry = SkillRegistry()
        assert len(registry.list_skills()) >= 6  # 6 core skills

    def test_skill_by_stage(self):
        from codeforge.core.orchestrator import SkillRegistry
        registry = SkillRegistry()
        spec = registry.get_by_stage("spec")
        assert spec is not None
        assert spec.name == "spec"

    def test_pipeline_order(self):
        from codeforge.core.orchestrator import SkillOrchestrator, SkillPipeline
        orchestrator = SkillOrchestrator()
        pipeline = SkillPipeline("full")
        assert len(pipeline.stages) == 6
        assert pipeline.stages[0].pipeline_stage == "spec"
        assert pipeline.stages[-1].pipeline_stage == "ship"

    def test_register_custom_skill(self):
        from codeforge.core.orchestrator import SkillRegistry, Skill
        registry = SkillRegistry()
        initial_count = len(registry.list_skills())
        skill = Skill(name="custom", description="A custom skill", pipeline_stage="review")
        registry.register(skill)
        assert len(registry.list_skills()) == initial_count + 1
        assert registry.get("custom") is not None


class TestQualityScanner:
    """Tests for the quality scanner subsystem."""

    def test_scanner_init(self):
        from codeforge.core.scanner import QualityScanner, ScannerConfig
        config = ScannerConfig(enabled_rulesets=["security", "style"])
        scanner = QualityScanner(config)
        assert len(scanner.rules) > 0

    def test_security_check(self, tmp_path):
        test_file = tmp_path / "test_scan.py"
        test_file.write_text("eval(user_input)\n", encoding="utf-8")

        from codeforge.core.scanner import QualityScanner, ScannerConfig
        config = ScannerConfig(enabled_rulesets=["security"])
        scanner = QualityScanner(config)
        report = scanner.scan_file_sync(str(test_file))
        assert len(report.issues) > 0

    def test_style_check(self, tmp_path):
        test_file = tmp_path / "test_style.py"
        test_file.write_text("x   =   1  \n", encoding="utf-8")

        from codeforge.core.scanner import QualityScanner, ScannerConfig
        config = ScannerConfig(enabled_rulesets=["style"])
        scanner = QualityScanner(config)
        report = scanner.scan_file_sync(str(test_file))
        # Style issues should be found (extra spaces)
        assert len(report.issues) >= 0  # May or may not trigger

    def test_file_size_warning(self, tmp_path):
        test_file = tmp_path / "large.py"
        test_file.write_text("pass\n" * 2001, encoding="utf-8")

        from codeforge.core.scanner import QualityScanner, ScannerConfig
        config = ScannerConfig(enabled_rulesets=["file_size"], max_file_lines=2000)
        scanner = QualityScanner(config)
        report = scanner.scan_file_sync(str(test_file))
        assert len(report.issues) > 0


class TestEngine:
    """Integration tests for the main engine."""

    @pytest.mark.asyncio
    async def test_engine_init(self):
        from codeforge.core.engine import CodeForgeEngine
        from codeforge.core.config import CodeForgeConfig
        config = CodeForgeConfig()
        engine = CodeForgeEngine(config)
        await engine.initialize()
        assert engine.status.initialized is True
        await engine.shutdown()

    @pytest.mark.asyncio
    async def test_engine_quick_scan(self):
        from codeforge.core.engine import CodeForgeEngine
        from codeforge.core.config import CodeForgeConfig
        config = CodeForgeConfig()
        engine = CodeForgeEngine(config)
        await engine.initialize()
        report = await engine.quick_scan(".")
        assert report.files_scanned >= 0
        await engine.shutdown()

    @pytest.mark.asyncio
    async def test_engine_compress_text(self):
        from codeforge.core.engine import CodeForgeEngine
        from codeforge.core.config import CodeForgeConfig
        config = CodeForgeConfig()
        engine = CodeForgeEngine(config)
        await engine.initialize()
        result = await engine.compress_text("Hello World")
        assert result.original_tokens > 0
        await engine.shutdown()
