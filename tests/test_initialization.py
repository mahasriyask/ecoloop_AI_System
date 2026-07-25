"""Initialization tests for Eco-Loop Building Agents.

Verifies configuration loading, directory path creation, and module imports.
"""

from pathlib import Path
from config import AppConfig, load_config


def test_config_initialization(tmp_path: Path) -> None:
    """Test that configuration initializes and creates required subdirectories."""
    config: AppConfig = load_config(base_dir=tmp_path)

    assert config.project_name == "Eco-Loop Building Agents"
    assert config.paths.base_dir == tmp_path.resolve()
    assert config.paths.logs_dir.exists()
    assert config.paths.outputs_dir.exists()
    assert config.paths.reports_dir.exists()
    assert config.paths.prompts_dir.exists()


def test_placeholder_module_imports() -> None:
    """Test importing all project skeleton modules and verify docstrings."""
    import building
    import controller
    import dashboard
    import evaluation
    import llm
    import mcp
    import prompts
    import simulator
    import utils

    assert building.__doc__ is not None
    assert controller.__doc__ is not None
    assert dashboard.__doc__ is not None
    assert evaluation.__doc__ is not None
    assert llm.__doc__ is not None
    assert mcp.__doc__ is not None
    assert prompts.__doc__ is not None
    assert simulator.__doc__ is not None
    assert utils.__doc__ is not None
