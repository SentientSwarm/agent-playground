"""List command - display available frameworks and their status."""

from __future__ import annotations

from typing import Annotated, Any

import typer
from typer import Option

from agent_playground.cli.config import (
    SUPPORTED_FRAMEWORKS,
    get_framework_availability,
    get_install_command,
)
from agent_playground.cli.output import (
    create_framework_table,
    get_console,
    print_json,
)

app = typer.Typer(
    help="List available frameworks and agents.",
    no_args_is_help=False,
)


def get_framework_info(verbose: bool = False) -> list[dict[str, Any]]:
    """Get information about all frameworks.

    Args:
        verbose: Include additional configuration details.

    Returns:
        List of framework information dictionaries.
    """
    availability = get_framework_availability()
    frameworks = []

    for name in SUPPORTED_FRAMEWORKS:
        info: dict[str, Any] = {
            "name": name,
            "available": availability.get(name, False),
            "install_cmd": get_install_command(name),
        }

        if verbose and availability.get(name, False):
            # Get framework config defaults
            info["config"] = get_framework_config(name)

        frameworks.append(info)

    return frameworks


def get_framework_config(name: str) -> dict[str, Any]:
    """Get default configuration for a framework.

    Args:
        name: Framework name.

    Returns:
        Configuration dictionary.
    """
    try:
        if name == "beeai":
            from agent_playground.frameworks.beeai import BeeAIConfig

            config = BeeAIConfig()
            return {
                "model_name": config.model_name,
                "temperature": config.temperature,
                "backend": config.backend,
            }
        elif name == "langgraph":
            from agent_playground.frameworks.langgraph import LangGraphConfig

            config = LangGraphConfig()
            return {
                "model_name": config.model_name,
                "temperature": config.temperature,
                "checkpoint_enabled": config.checkpoint_enabled,
            }
        elif name == "openhands":
            from agent_playground.frameworks.openhands import OpenHandsConfig

            config = OpenHandsConfig()
            return {
                "model_name": config.model_name,
                "temperature": config.temperature,
                "sandbox_type": config.sandbox_type,
            }
        elif name == "agno":
            from agent_playground.frameworks.agno import AgnoConfig

            config = AgnoConfig()
            return {
                "model_name": config.model_name,
                "temperature": config.temperature,
                "provider": config.provider,
            }
    except ImportError:
        pass

    return {}


@app.callback(invoke_without_command=True)
def list_frameworks(
    verbose: Annotated[
        bool,
        Option("--verbose", "-v", help="Show detailed configuration information."),
    ] = False,
    json_output: Annotated[
        bool,
        Option("--json", "-j", help="Output in JSON format."),
    ] = False,
) -> None:
    """List all available agent frameworks and their installation status."""
    frameworks = get_framework_info(verbose=verbose)

    if json_output:
        print_json(frameworks)
        return

    console = get_console()
    if console:
        table = create_framework_table(frameworks)
        if table:
            console.print(table)

        if verbose:
            console.print()
            for fw in frameworks:
                if fw["available"] and "config" in fw:
                    console.print(f"[cyan]{fw['name']}[/cyan] configuration:")
                    for key, value in fw["config"].items():
                        console.print(f"  {key}: {value}")
                    console.print()
    else:
        # Fallback to plain text output
        print("Available Frameworks:")
        print("-" * 40)
        for fw in frameworks:
            status = "✓ Installed" if fw["available"] else "✗ Not Installed"
            print(f"  {fw['name']}: {status}")
            if not fw["available"]:
                print(f"    Install: {fw['install_cmd']}")
            if verbose and fw["available"] and "config" in fw:
                print("    Config:")
                for key, value in fw["config"].items():
                    print(f"      {key}: {value}")
