"""Base configuration for agent frameworks.

This module provides a Pydantic-based configuration class that all
framework-specific configurations should extend.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class FrameworkConfig(BaseSettings):
    """Base configuration class for all framework adapters.

    This class provides common configuration options and environment
    variable loading. Framework-specific configurations should extend
    this class and add their own settings.

    Attributes:
        model_name: The name/identifier of the LLM model to use.
        temperature: Sampling temperature for generation (0.0-2.0).
        max_tokens: Maximum tokens in the generated response.
        timeout: Request timeout in seconds.
        verbose: Enable verbose/debug output.

    Example:
        >>> class MyFrameworkConfig(FrameworkConfig):
        ...     model_config = SettingsConfigDict(
        ...         env_prefix="MY_FRAMEWORK_",
        ...         env_file=".env",
        ...     )
        ...     custom_option: str = "default"
        ...
        >>> config = MyFrameworkConfig(model_name="gpt-4")
        >>> config.model_name
        'gpt-4'
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    model_name: str = Field(
        default="gpt-4",
        description="The name/identifier of the LLM model to use",
    )

    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="Sampling temperature for generation",
    )

    max_tokens: int | None = Field(
        default=None,
        ge=1,
        description="Maximum tokens in the generated response",
    )

    timeout: float = Field(
        default=60.0,
        ge=0.0,
        description="Request timeout in seconds",
    )

    verbose: bool = Field(
        default=False,
        description="Enable verbose/debug output",
    )

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to a dictionary.

        Returns:
            Dictionary representation of the configuration.
        """
        return self.model_dump()

    def with_overrides(self, **kwargs: Any) -> FrameworkConfig:
        """Create a new configuration with overridden values.

        Args:
            **kwargs: Values to override.

        Returns:
            New configuration instance with overridden values.
        """
        return self.__class__(**{**self.to_dict(), **kwargs})
