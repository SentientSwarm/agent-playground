"""CLI entry point using Typer."""

from __future__ import annotations

from typing import Annotated

import typer
from typer import Option

from agent_playground.cli.commands import chat, compare, list_cmd, review, run

# Create main app
app = typer.Typer(
    name="agent",
    help="Agent Playground CLI - Run and compare agents across frameworks.",
    no_args_is_help=True,
)

# Register subcommands
app.add_typer(list_cmd.app, name="list")
app.command(name="run")(run.run_command)
app.command(name="compare")(compare.compare_command)
app.command(name="chat")(chat.chat_command)
app.command(name="review")(review.review_command)


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        typer.echo("agent-playground version: 0.0.1")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        Option(
            "--version",
            "-V",
            help="Show version and exit.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Agent Playground CLI - Run and compare agents across frameworks."""
    pass


if __name__ == "__main__":
    app()
