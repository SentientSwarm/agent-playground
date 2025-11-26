"""CLI configuration handling.

Supports configuration from:
1. CLI flags (highest priority)
2. Environment variables (AGENT_*)
3. Config files (~/.agent-playground/config.toml or ./agent.toml)
4. Framework defaults (lowest priority)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Try to import tomllib (Python 3.11+) or tomli as fallback
try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib  # type: ignore[import-not-found,no-redef]
    except ImportError:
        tomllib = None  # type: ignore[assignment]


def find_config_file() -> Path | None:
    """Find the first available config file.

    Search order:
    1. ./agent.toml (local project config)
    2. ~/.agent-playground/config.toml (user config)

    Returns:
        Path to config file if found, None otherwise.
    """
    local_config = Path("agent.toml")
    if local_config.exists():
        return local_config

    home_config = Path.home() / ".agent-playground" / "config.toml"
    if home_config.exists():
        return home_config

    return None


def load_toml_config(path: Path) -> dict[str, Any]:
    """Load configuration from a TOML file.

    Args:
        path: Path to the TOML configuration file.

    Returns:
        Dictionary of configuration values.

    Raises:
        ImportError: If TOML parsing library is not available.
        FileNotFoundError: If the config file doesn't exist.
    """
    if tomllib is None:
        raise ImportError(
            "TOML parsing requires Python 3.11+ or tomli package. "
            "Install with: uv pip install tomli"
        )

    with open(path, "rb") as f:
        return tomllib.load(f)


class CLIConfig(BaseSettings):
    """CLI configuration settings.

    Configuration can be set via:
    - CLI flags (passed directly)
    - Environment variables (AGENT_DEFAULT_FRAMEWORK, etc.)
    - Config file (agent.toml or ~/.agent-playground/config.toml)
    """

    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_file=".env",
        extra="ignore",
    )

    # Default framework to use
    default_framework: str = Field(
        default="beeai",
        description="Default agent framework to use",
    )

    # Default model for agents
    default_model: str | None = Field(
        default=None,
        description="Default model to use (framework-specific)",
    )

    # Output format
    output_format: str = Field(
        default="rich",
        description="Output format: rich, json, or quiet",
    )

    # Verbose mode
    verbose: bool = Field(
        default=False,
        description="Enable verbose output",
    )

    @classmethod
    def load(cls, config_path: Path | None = None) -> CLIConfig:
        """Load configuration from file and environment.

        Args:
            config_path: Optional explicit path to config file.

        Returns:
            CLIConfig instance with merged configuration.
        """
        file_config: dict[str, Any] = {}

        # Find and load config file
        path = config_path or find_config_file()
        if path and path.exists():
            try:
                file_config = load_toml_config(path)
                # Extract CLI section if present
                if "cli" in file_config:
                    file_config = file_config["cli"]
            except (ImportError, Exception):
                # Silently ignore config file errors, use defaults
                file_config = {}

        # Create config with file values as defaults
        # Environment variables and explicit settings override
        return cls(**file_config)


# Supported frameworks
SUPPORTED_FRAMEWORKS = ["beeai", "langgraph", "openhands", "agno", "agentscope"]


def get_framework_availability() -> dict[str, bool]:
    """Check which frameworks are available (installed).

    Returns:
        Dictionary mapping framework names to availability status.
    """
    availability: dict[str, bool] = {}

    # Check BeeAI
    try:
        import beeai_framework  # noqa: F401

        availability["beeai"] = True
    except ImportError:
        availability["beeai"] = False

    # Check LangGraph
    try:
        import langgraph  # noqa: F401

        availability["langgraph"] = True
    except ImportError:
        availability["langgraph"] = False

    # Check OpenHands
    try:
        import openhands  # noqa: F401

        availability["openhands"] = True
    except ImportError:
        availability["openhands"] = False

    # Check Agno
    try:
        import agno  # noqa: F401

        availability["agno"] = True
    except ImportError:
        availability["agno"] = False

    # Check AgentScope
    try:
        import agentscope  # noqa: F401

        availability["agentscope"] = True
    except ImportError:
        availability["agentscope"] = False

    return availability


def get_install_command(framework: str) -> str:
    """Get the install command for a framework.

    Args:
        framework: Framework name.

    Returns:
        Install command string.
    """
    return f"uv sync --extra {framework}"


def validate_framework(framework: str) -> None:
    """Validate that a framework name is valid and installed.

    Args:
        framework: Framework name to validate.

    Raises:
        ValueError: If the framework name is invalid.
        ImportError: If the framework is not installed.
    """
    if framework not in SUPPORTED_FRAMEWORKS:
        raise ValueError(
            f"Unknown framework '{framework}'. "
            f"Available frameworks: {', '.join(SUPPORTED_FRAMEWORKS)}"
        )

    availability = get_framework_availability()
    if not availability.get(framework, False):
        raise ImportError(
            f"Framework '{framework}' is not installed. "
            f"Install with: {get_install_command(framework)}"
        )
