# Contributing to CodeForge

Thank you for your interest in contributing to CodeForge! This document provides guidelines and instructions for contributing.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Community](#community)

## 📜 Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md). We expect all contributors to adhere to these guidelines to maintain a welcoming and inclusive environment.

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or higher
- Git
- (Optional) tree-sitter for extended language support

### Setting Up Development Environment

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/codeforge.git
   cd codeforge
   ```

3. **Set up the development environment**:
   ```bash
   # Create and activate virtual environment (recommended)
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate

   # Install development dependencies
   pip install -e ".[dev]"
   ```

4. **Configure pre-commit hooks** (optional but recommended):
   ```bash
   pre-commit install
   ```

## 🔄 Development Workflow

### Branch Naming Convention

Use descriptive branch names that follow this pattern:
- `feature/` for new features (e.g., `feature/add-graphql-api`)
- `fix/` for bug fixes (e.g., `fix/memory-leak-in-compressor`)
- `docs/` for documentation changes (e.g., `docs/update-readme`)
- `refactor/` for code refactoring (e.g., `refactor/skill-registry`)
- `test/` for test-related changes (e.g., `test/add-integration-tests`)

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, missing semi-colons, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks, dependency updates

**Examples**:
```
feat(graph): add support for TypeScript parsing
fix(compressor): handle empty string input
docs: update API reference with examples
```

## 🔧 Pull Request Process

1. **Create a Pull Request** from your feature branch to the `main` branch
2. **Ensure CI passes** - All tests must pass
3. **Update documentation** if your changes affect the public API
4. **Add tests** for new functionality
5. **Request review** from maintainers
6. **Address feedback** and make requested changes
7. **Squash commits** if requested by maintainers

### PR Checklist

Before submitting a PR, ensure:

- [ ] Tests pass locally
- [ ] Code follows the project's style guidelines
- [ ] Documentation is updated
- [ ] No new linting errors
- [ ] Commit messages follow conventional commits
- [ ] Branch is up-to-date with `main`

## 📝 Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 120 characters
- **Imports**: Grouped and sorted
- **Type hints**: Required for public APIs
- **Docstrings**: Google style for public functions/classes

### Code Organization

- **Modules**: One logical unit per file
- **Classes**: Single responsibility principle
- **Functions**: Small, focused, with descriptive names
- **Imports**: Absolute imports preferred

### Example

```python
"""Module for handling user authentication."""

from typing import Optional
from dataclasses import dataclass

from codeforge.core.config import CodeForgeConfig


@dataclass
class User:
    """Represents a CodeForge user."""
    
    username: str
    email: str
    permissions: list[str]
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        return permission in self.permissions


def authenticate_user(config: CodeForgeConfig, token: str) -> Optional[User]:
    """Authenticate a user using the provided token.
    
    Args:
        config: CodeForge configuration
        token: Authentication token
        
    Returns:
        User object if authenticated, None otherwise
    """
    # Implementation here
    pass
```

## 🧪 Testing

### Test Structure

- **Unit tests**: In `tests/` directory
- **Integration tests**: In `tests/integration/`
- **Fixtures**: Use pytest fixtures for reusable test data

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_core.py

# Run with coverage
pytest --cov=codeforge --cov-report=html

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_core.py::TestCodeForgeConfig::test_default_config
```

### Writing Tests

```python
import pytest
from codeforge.core.config import CodeForgeConfig


class TestCodeForgeConfig:
    """Tests for the configuration system."""
    
    def test_default_config(self):
        """Test that default config is created correctly."""
        config = CodeForgeConfig()
        assert config.project_name == "codeforge"
        assert config.version == "0.1.0"
    
    @pytest.mark.parametrize("max_size", [5, 10, 20])
    def test_graph_max_file_size(self, max_size):
        """Test graph max file size configuration."""
        config = CodeForgeConfig()
        config.graph.max_file_size_mb = max_size
        assert config.graph.max_file_size_mb == max_size
```

## 📚 Documentation

### Docstrings

All public functions, classes, and methods must have Google-style docstrings:

```python
def process_file(file_path: str, options: dict) -> dict:
    """Process a file and return analysis results.
    
    Args:
        file_path: Path to the file to process
        options: Processing options dictionary
        
    Returns:
        Dictionary containing analysis results
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file format is unsupported
    """
    pass
```

### README Updates

When adding new features:
- Update [README.md](README.md) with usage examples
- Update [README_CN.md](README_CN.md) for Chinese documentation
- Add examples to the `examples/` directory

### API Documentation

We use Sphinx for API documentation (coming soon). For now:
- Keep docstrings comprehensive
- Include type hints
- Document exceptions

## 🌐 Community

### Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and discussions
- **Pull Requests**: For code contributions

### Communication

- Be respectful and professional
- Assume good intentions
- Provide constructive feedback
- Help others when you can

### Recognition

All contributors will be recognized in:
- GitHub contributors list
- Release notes
- Project documentation (if significant contribution)

## 🐛 Reporting Bugs

When reporting bugs, include:

1. **Description**: Clear description of the issue
2. **Steps to reproduce**: Step-by-step instructions
3. **Expected behavior**: What you expected to happen
4. **Actual behavior**: What actually happened
5. **Environment**: OS, Python version, CodeForge version
6. **Logs/Screenshots**: If applicable

## 🎯 Feature Requests

When requesting features:

1. **Use case**: Describe the problem you're trying to solve
2. **Proposed solution**: How you think it should work
3. **Alternatives considered**: Other approaches you've considered
4. **Impact**: Who will benefit and how

## 📄 License

By contributing, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).

---

Thank you for contributing to CodeForge! 🚀
