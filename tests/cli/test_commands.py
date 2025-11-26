"""Tests for CLI commands."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

# Try to import typer for testing
try:
    from typer.testing import CliRunner

    from agent_playground.cli.main import app

    TYPER_AVAILABLE = True
except ImportError:
    TYPER_AVAILABLE = False
    CliRunner = None  # type: ignore[assignment,misc]
    app = None  # type: ignore[assignment]


pytestmark = pytest.mark.skipif(
    not TYPER_AVAILABLE,
    reason="Typer not installed",
)


@pytest.fixture
def runner() -> CliRunner:
    """Get a CLI runner for testing."""
    return CliRunner()


class TestMainApp:
    """Tests for the main CLI app."""

    def test_help(self, runner: CliRunner) -> None:
        """Test --help flag."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "Agent Playground CLI" in result.output

    def test_version(self, runner: CliRunner) -> None:
        """Test --version flag."""
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "agent-playground version" in result.output


class TestListCommand:
    """Tests for the list command."""

    def test_list_help(self, runner: CliRunner) -> None:
        """Test list --help."""
        result = runner.invoke(app, ["list", "--help"])
        assert result.exit_code == 0
        assert "List" in result.output or "list" in result.output.lower()

    def test_list_basic(self, runner: CliRunner) -> None:
        """Test basic list command."""
        result = runner.invoke(app, ["list"])
        # Should succeed and show framework names
        assert result.exit_code == 0
        # Output contains framework info (may be in table or text format)

    def test_list_json(self, runner: CliRunner) -> None:
        """Test list --json output."""
        result = runner.invoke(app, ["list", "--json"])
        assert result.exit_code == 0
        # Should output valid JSON
        import json

        try:
            data = json.loads(result.output)
            assert isinstance(data, list)
        except json.JSONDecodeError:
            pytest.fail("Output is not valid JSON")


class TestRunCommand:
    """Tests for the run command."""

    def test_run_help(self, runner: CliRunner) -> None:
        """Test run --help."""
        result = runner.invoke(app, ["run", "--help"])
        assert result.exit_code == 0
        assert "Run" in result.output or "run" in result.output.lower()

    def test_run_no_prompt(self, runner: CliRunner) -> None:
        """Test run without prompt shows error."""
        result = runner.invoke(app, ["run"])
        assert result.exit_code == 1
        assert "No prompt provided" in result.output or "error" in result.output.lower()

    def test_run_invalid_framework(self, runner: CliRunner) -> None:
        """Test run with invalid framework."""
        result = runner.invoke(app, ["run", "test", "-f", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown framework" in result.output

    def test_run_framework_not_installed(self, runner: CliRunner) -> None:
        """Test run when framework is not installed."""
        # Mock framework as not installed
        with patch(
            "agent_playground.cli.config.get_framework_availability",
            return_value={
                "beeai": False,
                "langgraph": False,
                "openhands": False,
                "agno": False,
            },
        ):
            result = runner.invoke(app, ["run", "test prompt", "-f", "beeai"])
            assert result.exit_code == 1
            assert "not installed" in result.output

    @patch("agent_playground.cli.commands.run.get_agent")
    @patch("agent_playground.cli.commands.run.validate_framework")
    def test_run_success(
        self,
        mock_validate: MagicMock,
        mock_get_agent: MagicMock,
        runner: CliRunner,
    ) -> None:
        """Test successful run command."""
        # Setup mocks
        mock_agent = MagicMock()
        mock_agent.run.return_value = "Test response"
        mock_get_agent.return_value = mock_agent

        result = runner.invoke(app, ["run", "Hello", "-f", "beeai", "-o", "quiet"])
        assert result.exit_code == 0
        assert "Test response" in result.output


class TestCompareCommand:
    """Tests for the compare command."""

    def test_compare_help(self, runner: CliRunner) -> None:
        """Test compare --help."""
        result = runner.invoke(app, ["compare", "--help"])
        assert result.exit_code == 0
        assert "Compare" in result.output or "compare" in result.output.lower()

    def test_compare_no_framework(self, runner: CliRunner) -> None:
        """Test compare without framework specification."""
        result = runner.invoke(app, ["compare", "test prompt"])
        assert result.exit_code == 1
        assert "Specify frameworks" in result.output or "-f" in result.output

    def test_compare_invalid_framework(self, runner: CliRunner) -> None:
        """Test compare with invalid framework."""
        result = runner.invoke(app, ["compare", "test", "-f", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown framework" in result.output


class TestChatCommand:
    """Tests for the chat command."""

    def test_chat_help(self, runner: CliRunner) -> None:
        """Test chat --help."""
        result = runner.invoke(app, ["chat", "--help"])
        assert result.exit_code == 0
        assert "chat" in result.output.lower()

    def test_chat_invalid_framework(self, runner: CliRunner) -> None:
        """Test chat with invalid framework."""
        result = runner.invoke(app, ["chat", "-f", "nonexistent"])
        assert result.exit_code == 1
        assert "Unknown framework" in result.output

    def test_chat_framework_not_installed(self, runner: CliRunner) -> None:
        """Test chat when framework is not installed."""
        with patch(
            "agent_playground.cli.config.get_framework_availability",
            return_value={
                "beeai": False,
                "langgraph": False,
                "openhands": False,
                "agno": False,
            },
        ):
            result = runner.invoke(app, ["chat", "-f", "beeai"])
            assert result.exit_code == 1
            assert "not installed" in result.output
