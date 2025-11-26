"""Tests for framework-specific configurations."""

from agent_playground.frameworks.agno.config import AgnoConfig
from agent_playground.frameworks.beeai.config import BeeAIConfig
from agent_playground.frameworks.langgraph.config import LangGraphConfig
from agent_playground.frameworks.openhands.config import OpenHandsConfig


class TestBeeAIConfig:
    """Tests for BeeAI configuration."""

    def test_default_values(self) -> None:
        """BeeAIConfig should have BeeAI-specific defaults."""
        config = BeeAIConfig()
        assert config.backend == "openai"
        assert config.memory_type == "in_memory"
        assert config.enable_caching is True
        assert config.system_prompt == "You are a helpful AI assistant."

    def test_custom_values(self) -> None:
        """BeeAIConfig should accept custom values."""
        config = BeeAIConfig(
            model_name="llama3.1",
            backend="ollama",
            backend_url="http://localhost:11434",
            memory_type="redis",
        )
        assert config.model_name == "llama3.1"
        assert config.backend == "ollama"
        assert config.backend_url == "http://localhost:11434"
        assert config.memory_type == "redis"


class TestLangGraphConfig:
    """Tests for LangGraph configuration."""

    def test_default_values(self) -> None:
        """LangGraphConfig should have LangGraph-specific defaults."""
        config = LangGraphConfig()
        assert config.llm_provider == "openai"
        assert config.checkpoint_type == "memory"
        assert config.recursion_limit == 25
        assert config.interrupt_before == []
        assert config.interrupt_after == []

    def test_custom_values(self) -> None:
        """LangGraphConfig should accept custom values."""
        config = LangGraphConfig(
            model_name="claude-3-sonnet",
            llm_provider="anthropic",
            checkpoint_type="sqlite",
            checkpoint_path="/tmp/checkpoints.db",
            recursion_limit=50,
            interrupt_before=["human_approval"],
        )
        assert config.model_name == "claude-3-sonnet"
        assert config.llm_provider == "anthropic"
        assert config.checkpoint_type == "sqlite"
        assert config.recursion_limit == 50
        assert config.interrupt_before == ["human_approval"]


class TestOpenHandsConfig:
    """Tests for OpenHands configuration."""

    def test_default_values(self) -> None:
        """OpenHandsConfig should have OpenHands-specific defaults."""
        config = OpenHandsConfig()
        assert config.sandbox_type == "docker"
        assert config.max_iterations == 100
        assert config.enable_browsing is False
        assert config.enable_jupyter is True
        assert config.agent_type == "CodeActAgent"

    def test_custom_values(self) -> None:
        """OpenHandsConfig should accept custom values."""
        config = OpenHandsConfig(
            model_name="gpt-4-turbo",
            sandbox_type="local",
            max_iterations=50,
            enable_browsing=True,
            agent_type="BrowsingAgent",
        )
        assert config.model_name == "gpt-4-turbo"
        assert config.sandbox_type == "local"
        assert config.max_iterations == 50
        assert config.enable_browsing is True
        assert config.agent_type == "BrowsingAgent"


class TestAgnoConfig:
    """Tests for Agno configuration."""

    def test_default_values(self) -> None:
        """AgnoConfig should have Agno-specific defaults."""
        config = AgnoConfig()
        assert config.provider == "openai"
        assert config.api_key_env == "OPENAI_API_KEY"
        assert config.streaming is False
        assert config.structured_output is False
        assert config.retry_attempts == 3

    def test_custom_values(self) -> None:
        """AgnoConfig should accept custom values."""
        config = AgnoConfig(
            model_name="claude-3",
            provider="anthropic",
            api_key_env="ANTHROPIC_API_KEY",
            streaming=True,
            retry_attempts=5,
        )
        assert config.model_name == "claude-3"
        assert config.provider == "anthropic"
        assert config.api_key_env == "ANTHROPIC_API_KEY"
        assert config.streaming is True
        assert config.retry_attempts == 5
