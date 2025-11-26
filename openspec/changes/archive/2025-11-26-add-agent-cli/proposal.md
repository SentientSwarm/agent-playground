# Change: Add Agent CLI

## Why

The project lacks a command-line interface for running and interacting with agents. A CLI enables quick experimentation, framework comparison, and interactive development without writing Python code.

## What Changes

- Add `agent` CLI command using Typer
- Implement subcommands: `run`, `list`, `compare`, `chat`
- Add CLI entry point in pyproject.toml
- Support configuration via environment variables and config files

## Impact

- Affected specs: New capability `agent-cli`
- Affected code:
  - `agent_playground/cli/` (new package)
  - `agent_playground/cli/main.py` (CLI entry point)
  - `agent_playground/cli/commands/` (subcommand implementations)
  - `pyproject.toml` (entry point, typer dependency)
  - `tests/cli/` (CLI tests)
