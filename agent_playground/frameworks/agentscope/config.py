"""AgentScope configuration."""

from __future__ import annotations

from pydantic import Field

from agent_playground.frameworks.base.config import FrameworkConfig


class AgentScopeConfig(FrameworkConfig):
    """Configuration for AgentScope agents.

    AgentScope supports multiple model backends and provides
    transparent agent orchestration.

    Attributes:
        model_name: The model to use (e.g., "gpt-4", "claude-3-sonnet").
        model_type: The model type/backend (e.g., "openai", "dashscope").
        api_key: Optional API key (defaults to environment variable).
        use_memory: Whether to enable agent memory.
        retry_count: Number of retries for failed API calls.

    Example:
        >>> config = AgentScopeConfig(
        ...     model_name="gpt-4",
        ...     model_type="openai",
        ... )
    """

    model_type: str = Field(
        default="openai",
        description="Model backend type (openai, dashscope, etc.)",
    )

    api_key: str | None = Field(
        default=None,
        description="API key (defaults to environment variable)",
    )

    use_memory: bool = Field(
        default=True,
        description="Whether to enable agent memory",
    )

    retry_count: int = Field(
        default=3,
        description="Number of retries for failed API calls",
    )
