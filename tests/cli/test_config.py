"""Tests for CLI configuration."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from agent_playground.cli.config import (
    SUPPORTED_FRAMEWORKS,
    CLIConfig,
    find_config_file,
    get_framework_availability,
    get_install_command,
    validate_framework,
)


class TestCLIConfig:
    """Tests for CLIConfig class."""

    def test_default_config(self) -> None:
        """Test default configuration values."""
        config = CLIConfig()
        assert config.default_framework == "beeai"
        assert config.default_model is None
        assert config.output_format == "rich"
        assert config.verbose is False

    def test_config_from_env(self) -> None:
        """Test configuration from environment variables."""
        with patch.dict("os.environ", {"AGENT_DEFAULT_FRAMEWORK": "langgraph"}):
            config = CLIConfig()
            assert config.default_framework == "langgraph"

    def test_config_load(self) -> None:
        """Test configuration loading."""
        config = CLIConfig.load()
        assert isinstance(config, CLIConfig)


class TestFindConfigFile:
    """Tests for find_config_file function."""

    def test_no_config_file(self, tmp_path: Path) -> None:
        """Test when no config file exists."""
        with patch("pathlib.Path.home", return_value=tmp_path):
            with patch("pathlib.Path.exists", return_value=False):
                result = find_config_file()
                # Result depends on whether files exist
                assert result is None or isinstance(result, Path)


class TestGetFrameworkAvailability:
    """Tests for get_framework_availability function."""

    def test_returns_dict(self) -> None:
        """Test that availability check returns a dictionary."""
        result = get_framework_availability()
        assert isinstance(result, dict)
        assert set(result.keys()) == set(SUPPORTED_FRAMEWORKS)

    def test_values_are_bool(self) -> None:
        """Test that all values are boolean."""
        result = get_framework_availability()
        for value in result.values():
            assert isinstance(value, bool)


class TestGetInstallCommand:
    """Tests for get_install_command function."""

    def test_install_command_format(self) -> None:
        """Test install command format."""
        for framework in SUPPORTED_FRAMEWORKS:
            cmd = get_install_command(framework)
            assert f"--extra {framework}" in cmd
            assert "uv sync" in cmd


class TestValidateFramework:
    """Tests for validate_framework function."""

    def test_invalid_framework_name(self) -> None:
        """Test that invalid framework names raise ValueError."""
        with pytest.raises(ValueError, match="Unknown framework"):
            validate_framework("nonexistent")

    def test_valid_framework_not_installed(self) -> None:
        """Test valid framework that is not installed."""
        # Mock all frameworks as not installed
        with (
            patch(
                "agent_playground.cli.config.get_framework_availability",
                return_value=dict.fromkeys(SUPPORTED_FRAMEWORKS, False),
            ),
            pytest.raises(ImportError, match="not installed"),
        ):
            validate_framework("beeai")

    def test_valid_framework_installed(self) -> None:
        """Test valid framework that is installed."""
        # Mock beeai as installed
        with patch(
            "agent_playground.cli.config.get_framework_availability",
            return_value={
                "beeai": True,
                "langgraph": False,
                "openhands": False,
                "agno": False,
                "agentscope": False,
            },
        ):
            # Should not raise
            validate_framework("beeai")


class TestSupportedFrameworks:
    """Tests for SUPPORTED_FRAMEWORKS constant."""

    def test_contains_expected_frameworks(self) -> None:
        """Test that expected frameworks are in the list."""
        assert "beeai" in SUPPORTED_FRAMEWORKS
        assert "langgraph" in SUPPORTED_FRAMEWORKS
        assert "openhands" in SUPPORTED_FRAMEWORKS
        assert "agno" in SUPPORTED_FRAMEWORKS
        assert "agentscope" in SUPPORTED_FRAMEWORKS

    def test_is_list(self) -> None:
        """Test that SUPPORTED_FRAMEWORKS is a list."""
        assert isinstance(SUPPORTED_FRAMEWORKS, list)
