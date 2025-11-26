# Design: Agent CLI

## Context

Users need a way to interact with agents without writing Python code. The CLI should support running agents, listing available frameworks, comparing outputs across frameworks, and interactive chat sessions.

## Goals / Non-Goals

**Goals:**
- Simple, intuitive command structure
- Support all four frameworks (BeeAI, LangGraph, OpenHands, Agno)
- Configuration via env vars, config files, and CLI flags
- Rich terminal output with colors and formatting
- Interactive chat mode with conversation history

**Non-Goals:**
- GUI or web interface (separate proposal)
- Agent orchestration or workflow management
- Persistent conversation storage (beyond session)

## Decisions

### 1. CLI Structure

```
agent [OPTIONS] COMMAND [ARGS]

Commands:
  run      Run an agent with a single input
  list     List available frameworks and agents
  compare  Run same input across multiple frameworks
  chat     Interactive chat session with an agent
```

### 2. Command Details

**`agent run`**
```bash
agent run "What is Python?" --framework beeai --model gpt-4
agent run -f langgraph -m claude-3-sonnet "Explain recursion"
cat prompt.txt | agent run -f agno  # stdin support
```

**`agent list`**
```bash
agent list                    # List all frameworks
agent list --framework beeai  # List agents in framework
agent list --verbose          # Show configuration details
```

**`agent compare`**
```bash
agent compare "What is 2+2?" --frameworks beeai,langgraph,agno
agent compare "Explain AI" -f beeai -f langgraph --output table
agent compare "Hello" --all-frameworks --output json
```

**`agent chat`**
```bash
agent chat --framework beeai --model gpt-4
agent chat -f langgraph --system "You are a Python expert"
```

### 3. Package Structure

```
agent_playground/cli/
├── __init__.py
├── main.py              # Typer app, entry point
├── commands/
│   ├── __init__.py
│   ├── run.py           # run command
│   ├── list.py          # list command
│   ├── compare.py       # compare command
│   └── chat.py          # chat command
├── config.py            # CLI configuration handling
├── output.py            # Rich output formatting
└── utils.py             # Shared utilities
```

### 4. Dependencies

```toml
[project.optional-dependencies]
cli = [
    "typer[all]>=0.9.0",  # Includes rich for pretty output
]
```

### 5. Entry Point

```toml
[project.scripts]
agent = "agent_playground.cli.main:app"
```

### 6. Configuration Hierarchy

1. CLI flags (highest priority)
2. Environment variables (`AGENT_*`)
3. Config file (`~/.agent-playground/config.toml` or `./agent.toml`)
4. Framework defaults (lowest priority)

### 7. Output Formats

- **Default**: Rich formatted terminal output
- **`--output json`**: JSON for scripting
- **`--output table`**: Tabular comparison view
- **`--quiet`**: Minimal output (just the response)

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| Typer dependency adds weight | Make CLI optional via extras |
| Framework deps needed at runtime | Clear error messages when missing |
| Chat mode complexity | Start simple, iterate |

## Resolved Questions

1. **Should `compare` run frameworks in parallel or sequentially?**
   → Parallel by default, with `--sequential` flag to run one at a time.

2. **Should we support piping output between commands?**
   → Deferred. Piping is possible via stdin support in `run`, but explicit chaining commands are a future enhancement.

3. **What config file format?**
   → TOML (`~/.agent-playground/config.toml` or `./agent.toml`)
