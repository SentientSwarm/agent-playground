"""Run command - execute a single agent invocation."""

from __future__ import annotations

from typing import Annotated, Any

import typer
from typer import Argument, Option

from agent_playground.cli.config import CLIConfig, validate_framework
from agent_playground.cli.output import print_error, print_json, print_response
from agent_playground.cli.utils import get_agent, read_stdin, run_agent


def run_command(
    prompt: Annotated[
        str | None,
        Argument(
            help="The prompt to send to the agent. Reads from stdin if not provided."
        ),
    ] = None,
    framework: Annotated[
        str,
        Option("--framework", "-f", help="Agent framework to use."),
    ] = "beeai",
    model: Annotated[
        str | None,
        Option("--model", "-m", help="Model to use (framework-specific)."),
    ] = None,
    output: Annotated[
        str,
        Option("--output", "-o", help="Output format: rich, json, or quiet."),
    ] = "rich",
    config_file: Annotated[
        str | None,
        Option("--config", "-c", help="Path to config file."),
    ] = None,
) -> None:
    """Run an agent with a single input prompt.

    Examples:
        agent run "What is Python?" --framework beeai
        agent run "Explain recursion" -f langgraph --model gpt-4
        echo "Hello" | agent run -f agno
    """
    # Load configuration
    config_path = None
    if config_file:
        from pathlib import Path

        config_path = Path(config_file)

    cli_config = CLIConfig.load(config_path)

    # Use CLI flag or fall back to config default
    if framework == "beeai":  # default value, check if config overrides
        framework = cli_config.default_framework

    # Get prompt from argument or stdin
    input_prompt = prompt
    if input_prompt is None:
        input_prompt = read_stdin()

    if input_prompt is None:
        print_error("No prompt provided. Pass a prompt or pipe input via stdin.")
        raise typer.Exit(1)

    # Validate framework
    try:
        validate_framework(framework)
    except ValueError as e:
        print_error(str(e))
        raise typer.Exit(1) from None
    except ImportError as e:
        print_error(str(e))
        raise typer.Exit(1) from None

    # Get agent and run
    try:
        agent = get_agent(framework, model or cli_config.default_model)
        response = run_agent(agent, input_prompt)
    except ImportError as e:
        print_error(str(e))
        raise typer.Exit(1) from None
    except Exception as e:
        print_error(f"Agent execution failed: {e}")
        raise typer.Exit(1) from None

    # Output response
    if output == "json":
        result: dict[str, Any] = {
            "framework": framework,
            "model": model or cli_config.default_model,
            "prompt": input_prompt,
            "response": response,
        }
        print_json(result)
    elif output == "quiet":
        print(response)
    else:
        print_response(response, framework)
