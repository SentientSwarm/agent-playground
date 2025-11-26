"""Rich output formatting utilities for the CLI."""

from __future__ import annotations

import json
import sys
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    pass

# Try to import rich (optional dependency)
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text

    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    Console = None  # type: ignore[assignment,misc]
    Panel = None  # type: ignore[assignment,misc]
    Table = None  # type: ignore[assignment,misc]
    Text = None  # type: ignore[assignment,misc]


def get_console() -> Any:
    """Get a Rich console instance.

    Returns:
        Rich Console instance, or None if rich is not available.
    """
    if RICH_AVAILABLE:
        return Console()
    return None


def print_error(message: str) -> None:
    """Print an error message.

    Args:
        message: Error message to display.
    """
    if RICH_AVAILABLE:
        console = Console(stderr=True)
        console.print(f"[red]Error:[/red] {message}")
    else:
        print(f"Error: {message}", file=sys.stderr)


def print_warning(message: str) -> None:
    """Print a warning message.

    Args:
        message: Warning message to display.
    """
    if RICH_AVAILABLE:
        console = Console(stderr=True)
        console.print(f"[yellow]Warning:[/yellow] {message}")
    else:
        print(f"Warning: {message}", file=sys.stderr)


def print_success(message: str) -> None:
    """Print a success message.

    Args:
        message: Success message to display.
    """
    if RICH_AVAILABLE:
        console = Console()
        console.print(f"[green]✓[/green] {message}")
    else:
        print(f"✓ {message}")


def print_info(message: str) -> None:
    """Print an info message.

    Args:
        message: Info message to display.
    """
    if RICH_AVAILABLE:
        console = Console()
        console.print(f"[blue]i[/blue] {message}")
    else:
        print(f"i {message}")


def print_json(data: Any) -> None:
    """Print data as formatted JSON.

    Args:
        data: Data to print as JSON.
    """
    if RICH_AVAILABLE:
        console = Console()
        console.print_json(json.dumps(data, indent=2, default=str))
    else:
        print(json.dumps(data, indent=2, default=str))


def print_response(response: str, framework: str | None = None) -> None:
    """Print an agent response with formatting.

    Args:
        response: The agent response text.
        framework: Optional framework name for the header.
    """
    if RICH_AVAILABLE:
        console = Console()
        title = f"Response from {framework}" if framework else "Response"
        console.print(Panel(response, title=title, border_style="green"))
    else:
        if framework:
            print(f"--- Response from {framework} ---")
        print(response)
        if framework:
            print("-" * 40)


def create_framework_table(frameworks: list[dict[str, Any]]) -> Any:
    """Create a table showing framework information.

    Args:
        frameworks: List of framework info dictionaries.

    Returns:
        Rich Table object, or None if rich is not available.
    """
    if not RICH_AVAILABLE:
        return None

    table = Table(title="Available Frameworks")
    table.add_column("Framework", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Install Command", style="dim")

    for fw in frameworks:
        status = (
            "[green]✓ Installed[/green]"
            if fw["available"]
            else "[red]✗ Not Installed[/red]"
        )
        install_cmd = "" if fw["available"] else fw["install_cmd"]
        table.add_row(fw["name"], status, install_cmd)

    return table


def create_comparison_table(results: list[dict[str, Any]]) -> Any:
    """Create a table comparing framework responses.

    Args:
        results: List of result dictionaries with framework, response, time.

    Returns:
        Rich Table object, or None if rich is not available.
    """
    if not RICH_AVAILABLE:
        return None

    table = Table(title="Framework Comparison")
    table.add_column("Framework", style="cyan", width=15)
    table.add_column("Response", style="white", overflow="fold")
    table.add_column("Time (s)", style="yellow", justify="right", width=10)

    for result in results:
        framework = result.get("framework", "Unknown")
        response = result.get("response", "")
        elapsed = result.get("elapsed_time", 0)
        time_str = f"{elapsed:.2f}" if elapsed else "N/A"

        # Truncate long responses for table display
        if len(response) > 200:
            response = response[:197] + "..."

        table.add_row(framework, response, time_str)

    return table


def print_quiet(message: str) -> None:
    """Print a message without any formatting.

    Args:
        message: Message to print.
    """
    print(message)
