"""Compare command - run same input across multiple frameworks."""

from __future__ import annotations

import asyncio
import time
from typing import Annotated, Any

import typer
from typer import Argument, Option

from agent_playground.cli.config import (
    SUPPORTED_FRAMEWORKS,
    get_framework_availability,
    validate_framework,
)
from agent_playground.cli.output import (
    create_comparison_table,
    get_console,
    print_error,
    print_json,
    print_response,
)
from agent_playground.cli.utils import get_agent, run_agent_async


async def run_framework_async(
    framework: str,
    prompt: str,
    model: str | None = None,
) -> dict[str, Any]:
    """Run a single framework asynchronously and return results.

    Args:
        framework: Framework name.
        prompt: Input prompt.
        model: Optional model override.

    Returns:
        Result dictionary with framework, response, and timing.
    """
    start_time = time.time()
    try:
        agent = get_agent(framework, model)
        response = await run_agent_async(agent, prompt)
    except Exception as e:
        elapsed = time.time() - start_time
        return {
            "framework": framework,
            "response": None,
            "elapsed_time": elapsed,
            "success": False,
            "error": str(e),
        }
    else:
        elapsed = time.time() - start_time
        return {
            "framework": framework,
            "response": response,
            "elapsed_time": elapsed,
            "success": True,
            "error": None,
        }


def run_framework_sync(
    framework: str,
    prompt: str,
    model: str | None = None,
) -> dict[str, Any]:
    """Run a single framework synchronously and return results.

    Args:
        framework: Framework name.
        prompt: Input prompt.
        model: Optional model override.

    Returns:
        Result dictionary with framework, response, and timing.
    """
    start_time = time.time()
    try:
        agent = get_agent(framework, model)
        response = agent.run(prompt)
    except Exception as e:
        elapsed = time.time() - start_time
        return {
            "framework": framework,
            "response": None,
            "elapsed_time": elapsed,
            "success": False,
            "error": str(e),
        }
    else:
        elapsed = time.time() - start_time
        return {
            "framework": framework,
            "response": response,
            "elapsed_time": elapsed,
            "success": True,
            "error": None,
        }


async def run_parallel(
    frameworks: list[str],
    prompt: str,
    model: str | None = None,
) -> list[dict[str, Any]]:
    """Run multiple frameworks in parallel.

    Args:
        frameworks: List of framework names.
        prompt: Input prompt.
        model: Optional model override.

    Returns:
        List of result dictionaries.
    """
    tasks = [run_framework_async(fw, prompt, model) for fw in frameworks]
    return await asyncio.gather(*tasks)


def run_sequential(
    frameworks: list[str],
    prompt: str,
    model: str | None = None,
) -> list[dict[str, Any]]:
    """Run multiple frameworks sequentially.

    Args:
        frameworks: List of framework names.
        prompt: Input prompt.
        model: Optional model override.

    Returns:
        List of result dictionaries.
    """
    return [run_framework_sync(fw, prompt, model) for fw in frameworks]


def compare_command(
    prompt: Annotated[
        str,
        Argument(help="The prompt to send to all frameworks."),
    ],
    framework: Annotated[
        list[str] | None,
        Option("--framework", "-f", help="Framework to include (repeatable)."),
    ] = None,
    all_frameworks: Annotated[
        bool,
        Option("--all-frameworks", "-a", help="Run on all installed frameworks."),
    ] = False,
    model: Annotated[
        str | None,
        Option("--model", "-m", help="Model to use for all frameworks."),
    ] = None,
    output: Annotated[
        str,
        Option("--output", "-o", help="Output format: rich, json, table, or quiet."),
    ] = "table",
    sequential: Annotated[
        bool,
        Option(
            "--sequential",
            "-s",
            help="Run frameworks sequentially instead of parallel.",
        ),
    ] = False,
) -> None:
    """Compare agent responses across multiple frameworks.

    Examples:
        agent compare "What is AI?" -f beeai -f langgraph
        agent compare "Hello" --all-frameworks --output json
        agent compare "Explain Python" -f beeai -f agno --sequential
    """
    # Determine which frameworks to use
    frameworks_to_run: list[str] = []

    if all_frameworks:
        availability = get_framework_availability()
        frameworks_to_run = [
            fw for fw in SUPPORTED_FRAMEWORKS if availability.get(fw, False)
        ]
        if not frameworks_to_run:
            print_error("No frameworks are installed. Install at least one framework.")
            raise typer.Exit(1)
    elif framework:
        frameworks_to_run = list(framework)
    else:
        print_error("Specify frameworks with -f or use --all-frameworks.")
        raise typer.Exit(1)

    # Validate all frameworks
    for fw in frameworks_to_run:
        try:
            validate_framework(fw)
        except ValueError as e:
            print_error(str(e))
            raise typer.Exit(1) from None
        except ImportError as e:
            print_error(str(e))
            raise typer.Exit(1) from None

    # Run frameworks
    if sequential:
        results = run_sequential(frameworks_to_run, prompt, model)
    else:
        # Run in parallel using asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        results = loop.run_until_complete(
            run_parallel(frameworks_to_run, prompt, model)
        )

    # Output results
    if output == "json":
        print_json(
            {
                "prompt": prompt,
                "model": model,
                "parallel": not sequential,
                "results": results,
            }
        )
    elif output == "table":
        console = get_console()
        if console:
            table = create_comparison_table(results)
            if table:
                console.print(table)
        else:
            # Fallback to plain text
            for result in results:
                print(
                    f"\n--- {result['framework']} ({result['elapsed_time']:.2f}s) ---"
                )
                if result["success"]:
                    print(result["response"])
                else:
                    print(f"Error: {result['error']}")
    elif output == "quiet":
        for result in results:
            if result["success"]:
                print(f"{result['framework']}: {result['response']}")
    else:
        # Rich output - show each response in a panel
        for result in results:
            if result["success"]:
                print_response(
                    result["response"],
                    f"{result['framework']} ({result['elapsed_time']:.2f}s)",
                )
            else:
                print_error(f"{result['framework']}: {result['error']}")
