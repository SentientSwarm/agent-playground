"""OpenHands framework configuration.

This module provides Pydantic-based configuration for OpenHands agents,
supporting environment variable loading with the OPENHANDS_ prefix.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import SettingsConfigDict

from agent_playground.frameworks.base.config import FrameworkConfig


class OpenHandsConfig(FrameworkConfig):
    """Configuration for OpenHands framework agents.

    All settings can be loaded from environment variables with the
    OPENHANDS_ prefix (e.g., OPENHANDS_MODEL_NAME, OPENHANDS_WORKSPACE_DIR).

    Attributes:
        workspace_dir: Directory for agent workspace and file operations.
        sandbox_type: Type of sandbox for code execution.
        max_iterations: Maximum iterations for the agent loop.
        enable_browsing: Enable web browsing capabilities.
        enable_jupyter: Enable Jupyter notebook execution.

    Example:
        >>> config = OpenHandsConfig(
        ...     model_name="gpt-4",
        ...     workspace_dir="/tmp/openhands_workspace",
        ...     sandbox_type="docker",
        ... )
    """

    model_config = SettingsConfigDict(
        env_prefix="OPENHANDS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    workspace_dir: Path = Field(
        default=Path("/tmp/openhands_workspace"),
        description="Directory for agent workspace and file operations",
    )

    sandbox_type: Literal["docker", "local", "e2b"] = Field(
        default="docker",
        description="Type of sandbox for code execution",
    )

    max_iterations: int = Field(
        default=100,
        ge=1,
        description="Maximum iterations for the agent loop",
    )

    enable_browsing: bool = Field(
        default=False,
        description="Enable web browsing capabilities",
    )

    enable_jupyter: bool = Field(
        default=True,
        description="Enable Jupyter notebook execution",
    )

    agent_type: Literal["CodeActAgent", "BrowsingAgent", "DelegatorAgent"] = Field(
        default="CodeActAgent",
        description="Type of OpenHands agent to use",
    )
