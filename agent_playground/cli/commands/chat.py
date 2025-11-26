"""Chat command - interactive conversation session with an agent."""

from __future__ import annotations

from typing import Annotated

import typer
from typer import Option

from agent_playground.cli.config import CLIConfig, validate_framework
from agent_playground.cli.output import get_console, print_error
from agent_playground.cli.utils import get_agent, run_agent

# Try to import prompt_toolkit for better input handling
try:
    from prompt_toolkit import prompt as pt_prompt
    from prompt_toolkit.history import InMemoryHistory

    PROMPT_TOOLKIT_AVAILABLE = True
except ImportError:
    PROMPT_TOOLKIT_AVAILABLE = False


def get_user_input(
    prompt_text: str = "You: ", history: list[str] | None = None
) -> str | None:
    """Get input from the user.

    Args:
        prompt_text: The prompt to display.
        history: Optional list of previous inputs for history.

    Returns:
        User input string, or None if EOF/interrupt.
    """
    if PROMPT_TOOLKIT_AVAILABLE and history is not None:
        pt_history = InMemoryHistory()
        for item in history:
            pt_history.append_string(item)
        try:
            return pt_prompt(prompt_text, history=pt_history)
        except (EOFError, KeyboardInterrupt):
            return None
    else:
        try:
            return input(prompt_text)
        except (EOFError, KeyboardInterrupt):
            return None


def chat_command(
    framework: Annotated[
        str,
        Option("--framework", "-f", help="Agent framework to use."),
    ] = "beeai",
    model: Annotated[
        str | None,
        Option("--model", "-m", help="Model to use (framework-specific)."),
    ] = None,
    system: Annotated[
        str | None,
        Option("--system", "-s", help="System prompt for the conversation."),
    ] = None,
    config_file: Annotated[
        str | None,
        Option("--config", "-c", help="Path to config file."),
    ] = None,
) -> None:
    """Start an interactive chat session with an agent.

    Type your messages and press Enter to send. Special commands:
    - /quit or /exit: End the chat session
    - /clear: Clear conversation history
    - /help: Show available commands

    Examples:
        agent chat --framework beeai
        agent chat -f langgraph --model gpt-4
        agent chat -f agno --system "You are a Python expert"
    """
    # Load configuration
    config_path = None
    if config_file:
        from pathlib import Path

        config_path = Path(config_file)

    cli_config = CLIConfig.load(config_path)

    # Use CLI flag or fall back to config default
    if framework == "beeai":  # default value
        framework = cli_config.default_framework

    # Validate framework
    try:
        validate_framework(framework)
    except ValueError as e:
        print_error(str(e))
        raise typer.Exit(1) from None
    except ImportError as e:
        print_error(str(e))
        raise typer.Exit(1) from None

    # Get agent
    try:
        agent = get_agent(framework, model or cli_config.default_model)
    except ImportError as e:
        print_error(str(e))
        raise typer.Exit(1) from None

    # Print welcome message
    console = get_console()
    if console:
        console.print(
            f"\n[bold cyan]Chat Session[/bold cyan] with [green]{framework}[/green]"
        )
        if system:
            console.print(f"[dim]System: {system}[/dim]")
        console.print("[dim]Type /quit to exit, /help for commands[/dim]\n")
    else:
        print(f"\nChat Session with {framework}")
        if system:
            print(f"System: {system}")
        print("Type /quit to exit, /help for commands\n")

    # Conversation history for context
    conversation_history: list[str] = []
    input_history: list[str] = []

    # Build initial context with system prompt
    context_prefix = ""
    if system:
        context_prefix = f"System: {system}\n\n"

    # Main chat loop
    while True:
        # Get user input
        user_input = get_user_input("You: ", input_history)

        if user_input is None:
            # EOF or Ctrl+C
            print_farewell(console)
            break

        user_input = user_input.strip()

        if not user_input:
            continue

        # Handle special commands
        if user_input.startswith("/"):
            command = user_input.lower()
            if command in ("/quit", "/exit", "/q"):
                print_farewell(console)
                break
            elif command == "/clear":
                conversation_history.clear()
                if console:
                    console.print("[dim]Conversation cleared.[/dim]")
                else:
                    print("Conversation cleared.")
                continue
            elif command == "/help":
                print_help(console)
                continue
            elif command == "/history":
                print_history(console, conversation_history)
                continue
            else:
                if console:
                    console.print(f"[yellow]Unknown command: {user_input}[/yellow]")
                else:
                    print(f"Unknown command: {user_input}")
                continue

        # Add to input history
        input_history.append(user_input)

        # Build prompt with conversation context
        full_prompt = build_prompt(context_prefix, conversation_history, user_input)

        # Get response from agent
        try:
            if console:
                console.print("[dim]Agent is thinking...[/dim]", end="\r")

            response = run_agent(agent, full_prompt)

            # Clear the "thinking" message
            if console:
                console.print(" " * 30, end="\r")

            # Display response
            if console:
                console.print(f"[bold green]Agent:[/bold green] {response}\n")
            else:
                print(f"Agent: {response}\n")

            # Update conversation history
            conversation_history.append(f"User: {user_input}")
            conversation_history.append(f"Agent: {response}")

        except Exception as e:
            if console:
                console.print(f"[red]Error: {e}[/red]\n")
            else:
                print(f"Error: {e}\n")


def build_prompt(
    context_prefix: str,
    history: list[str],
    current_input: str,
) -> str:
    """Build the full prompt with context and history.

    Args:
        context_prefix: System prompt prefix.
        history: Conversation history.
        current_input: Current user input.

    Returns:
        Full prompt string.
    """
    parts = []
    if context_prefix:
        parts.append(context_prefix)
    if history:
        parts.append("\n".join(history))
    parts.append(f"User: {current_input}")
    return "\n".join(parts)


def print_farewell(console: object | None) -> None:
    """Print farewell message."""
    if console:
        console.print("\n[cyan]Goodbye![/cyan]")  # type: ignore[union-attr]
    else:
        print("\nGoodbye!")


def print_help(console: object | None) -> None:
    """Print help message."""
    help_text = """
Available commands:
  /quit, /exit, /q  - End the chat session
  /clear            - Clear conversation history
  /history          - Show conversation history
  /help             - Show this help message
"""
    if console:
        console.print(f"[dim]{help_text}[/dim]")  # type: ignore[union-attr]
    else:
        print(help_text)


def print_history(console: object | None, history: list[str]) -> None:
    """Print conversation history."""
    if not history:
        if console:
            console.print("[dim]No conversation history.[/dim]")  # type: ignore[union-attr]
        else:
            print("No conversation history.")
        return

    if console:
        console.print("[bold]Conversation History:[/bold]")  # type: ignore[union-attr]
        for line in history:
            console.print(f"  {line}")  # type: ignore[union-attr]
    else:
        print("Conversation History:")
        for line in history:
            print(f"  {line}")
