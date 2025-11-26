"""Tests for base protocols and abstractions."""

from typing import Any

import pytest

from agent_playground.frameworks.base import Agent, FrameworkConfig, Memory, Tool
from agent_playground.frameworks.base.agent import BaseAgent
from agent_playground.frameworks.base.memory import BaseMemory
from agent_playground.frameworks.base.tool import BaseTool


class TestAgentProtocol:
    """Tests for the Agent protocol."""

    def test_protocol_is_runtime_checkable(self) -> None:
        """Agent protocol should be runtime checkable."""

        class ValidAgent:
            @property
            def name(self) -> str:
                return "test-agent"

            def run(self, input: str, **kwargs: Any) -> str:
                return f"Response: {input}"

            async def arun(self, input: str, **kwargs: Any) -> str:
                return f"Async Response: {input}"

        agent = ValidAgent()
        assert isinstance(agent, Agent)

    def test_invalid_agent_not_instance(self) -> None:
        """Object without required methods should not be Agent instance."""

        class InvalidAgent:
            pass

        agent = InvalidAgent()
        assert not isinstance(agent, Agent)


class TestBaseAgent:
    """Tests for the BaseAgent class."""

    def test_base_agent_name_default(self) -> None:
        """BaseAgent should have class name as default name."""

        class MyAgent(BaseAgent):
            def _run(self, input: str, **kwargs: Any) -> str:
                return f"Response: {input}"

        agent = MyAgent()
        assert agent.name == "MyAgent"

    def test_base_agent_sync_execution(self) -> None:
        """BaseAgent should execute synchronously."""

        class SyncAgent(BaseAgent):
            def _run(self, input: str, **kwargs: Any) -> str:
                return f"Sync: {input}"

        agent = SyncAgent()
        result = agent.run("Hello")
        assert result == "Sync: Hello"

    @pytest.mark.asyncio
    async def test_base_agent_async_execution(self) -> None:
        """BaseAgent should execute asynchronously."""

        class AsyncAgent(BaseAgent):
            async def _arun(self, input: str, **kwargs: Any) -> str:
                return f"Async: {input}"

        agent = AsyncAgent()
        result = await agent.arun("Hello")
        assert result == "Async: Hello"


class TestToolProtocol:
    """Tests for the Tool protocol."""

    def test_protocol_is_runtime_checkable(self) -> None:
        """Tool protocol should be runtime checkable."""

        class ValidTool:
            @property
            def name(self) -> str:
                return "test-tool"

            @property
            def description(self) -> str:
                return "A test tool"

            async def execute(self, **kwargs: Any) -> str:
                return "Result"

        tool = ValidTool()
        assert isinstance(tool, Tool)


class TestBaseTool:
    """Tests for the BaseTool class."""

    @pytest.mark.asyncio
    async def test_base_tool_execution(self) -> None:
        """BaseTool should execute and return string result."""

        class MyTool(BaseTool):
            @property
            def name(self) -> str:
                return "my-tool"

            @property
            def description(self) -> str:
                return "Test tool"

            async def _execute(self, **kwargs: Any) -> str:
                return f"Result: {kwargs.get('value', 'default')}"

        tool = MyTool()
        result = await tool.execute(value="test")
        assert result == "Result: test"


class TestMemoryProtocol:
    """Tests for the Memory protocol."""

    def test_protocol_is_runtime_checkable(self) -> None:
        """Memory protocol should be runtime checkable."""

        class ValidMemory:
            def add(self, key: str, value: Any) -> None:
                pass

            def get(self, key: str) -> Any | None:
                return None

            def clear(self) -> None:
                pass

        memory = ValidMemory()
        assert isinstance(memory, Memory)


class TestBaseMemory:
    """Tests for the BaseMemory class."""

    def test_base_memory_add_and_get(self) -> None:
        """BaseMemory should store and retrieve values."""
        memory = BaseMemory()
        memory.add("key1", "value1")
        assert memory.get("key1") == "value1"

    def test_base_memory_get_missing_key(self) -> None:
        """BaseMemory should return None for missing keys."""
        memory = BaseMemory()
        assert memory.get("nonexistent") is None

    def test_base_memory_clear(self) -> None:
        """BaseMemory should clear all values."""
        memory = BaseMemory()
        memory.add("key1", "value1")
        memory.add("key2", "value2")
        memory.clear()
        assert len(memory) == 0

    def test_base_memory_contains(self) -> None:
        """BaseMemory should support 'in' operator."""
        memory = BaseMemory()
        memory.add("key1", "value1")
        assert "key1" in memory
        assert "key2" not in memory

    def test_base_memory_keys_values_items(self) -> None:
        """BaseMemory should provide keys, values, and items."""
        memory = BaseMemory()
        memory.add("key1", "value1")
        memory.add("key2", "value2")
        assert set(memory.keys()) == {"key1", "key2"}
        assert set(memory.values()) == {"value1", "value2"}
        assert set(memory.items()) == {("key1", "value1"), ("key2", "value2")}


class TestFrameworkConfig:
    """Tests for the FrameworkConfig class."""

    def test_default_values(self) -> None:
        """FrameworkConfig should have sensible defaults."""
        config = FrameworkConfig()
        assert config.model_name == "gpt-4"
        assert config.temperature == 0.7
        assert config.max_tokens is None
        assert config.timeout == 60.0
        assert config.verbose is False

    def test_custom_values(self) -> None:
        """FrameworkConfig should accept custom values."""
        config = FrameworkConfig(
            model_name="claude-3",
            temperature=0.5,
            max_tokens=1000,
            verbose=True,
        )
        assert config.model_name == "claude-3"
        assert config.temperature == 0.5
        assert config.max_tokens == 1000
        assert config.verbose is True

    def test_to_dict(self) -> None:
        """FrameworkConfig should convert to dictionary."""
        config = FrameworkConfig(model_name="gpt-4")
        data = config.to_dict()
        assert isinstance(data, dict)
        assert data["model_name"] == "gpt-4"

    def test_with_overrides(self) -> None:
        """FrameworkConfig should create new instance with overrides."""
        config = FrameworkConfig(model_name="gpt-4", temperature=0.7)
        new_config = config.with_overrides(temperature=0.5)
        assert config.temperature == 0.7
        assert new_config.temperature == 0.5
        assert new_config.model_name == "gpt-4"
