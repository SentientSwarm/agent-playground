# Agent Frameworks

Agent Playground provides adapters for multiple agent frameworks, allowing you to compare implementations and leverage the strengths of each framework.

## Installation

Install the base package:

```bash
pip install agent-playground
```

Install with specific framework support:

```bash
# Single framework
pip install agent-playground[beeai]
pip install agent-playground[langgraph]
pip install agent-playground[openhands]
pip install agent-playground[agno]

# All frameworks
pip install agent-playground[all]
```

## Supported Frameworks

| Framework | Description | Async | Tools | Memory |
|-----------|-------------|-------|-------|--------|
| [BeeAI](https://github.com/i-am-bee/beeai-framework) | Multi-agent orchestration with workflows, RAG, and MCP | Native | Yes | Yes |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Stateful agent workflows with graph-based orchestration | Native | Yes | Yes |
| [OpenHands](https://github.com/All-Hands-AI/OpenHands) | Autonomous software development agents | Native | Limited | Yes |
| [Agno](https://github.com/agno-agi/agno) | Lightweight, fast agent framework | Both | Yes | Optional |

## Quick Start

### Using the Base Protocol

All agents implement the `Agent` protocol:

```python
from agent_playground.frameworks.base import Agent

# Check if any agent conforms to the protocol
assert isinstance(my_agent, Agent)

# Execute synchronously
response = my_agent.run("Hello, world!")

# Execute asynchronously
response = await my_agent.arun("Hello, world!")
```

### BeeAI Example

```python
from agent_playground.frameworks.beeai import BeeAIConfig, get_agent_class

# Configure the agent
config = BeeAIConfig(
    model_name="gpt-4",
    backend="openai",
    system_prompt="You are a helpful assistant.",
)

# Create and run the agent
BeeAIAgent = get_agent_class()
agent = BeeAIAgent(config)
response = await agent.arun("What is the capital of France?")
```

### LangGraph Example

```python
from agent_playground.frameworks.langgraph import LangGraphConfig, get_agent_class

# Configure the agent
config = LangGraphConfig(
    model_name="gpt-4",
    llm_provider="openai",
    checkpoint_type="memory",
)

# Create and run the agent
LangGraphAgent = get_agent_class()
agent = LangGraphAgent(config)
response = await agent.arun("Summarize this document...")
```

### OpenHands Example

```python
from agent_playground.frameworks.openhands import OpenHandsConfig, get_agent_class

# Configure the agent
config = OpenHandsConfig(
    model_name="gpt-4",
    workspace_dir="/tmp/workspace",
    sandbox_type="docker",
)

# Create and run the agent
OpenHandsAgent = get_agent_class()
agent = OpenHandsAgent(config)
response = await agent.arun("Create a Python function to sort a list")
```

### Agno Example

```python
from agent_playground.frameworks.agno import AgnoConfig, get_agent_class

# Configure the agent
config = AgnoConfig(
    model_name="gpt-4",
    provider="openai",
    streaming=True,
)

# Create and run the agent
AgnoAgent = get_agent_class()
agent = AgnoAgent(config)
response = await agent.arun("Explain quantum computing")
```

## Configuration

All framework configurations extend `FrameworkConfig` and support:

- Environment variable loading with framework-specific prefixes
- `.env` file support
- Pydantic validation

### Common Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `model_name` | str | "gpt-4" | LLM model to use |
| `temperature` | float | 0.7 | Sampling temperature |
| `max_tokens` | int | None | Max response tokens |
| `timeout` | float | 60.0 | Request timeout (seconds) |
| `verbose` | bool | False | Enable debug output |

### Environment Variables

Each framework uses a prefix for its environment variables:

- BeeAI: `BEEAI_*` (e.g., `BEEAI_MODEL_NAME`)
- LangGraph: `LANGGRAPH_*`
- OpenHands: `OPENHANDS_*`
- Agno: `AGNO_*`

## Adding New Frameworks

To add support for a new framework:

1. Create a new package under `agent_playground/frameworks/<name>/`
2. Implement the following modules:
   - `config.py` - Framework configuration extending `FrameworkConfig`
   - `agent.py` - Agent adapter extending `BaseAgent`
   - `tools.py` - Tool adapter extending `BaseTool` (if applicable)
   - `examples/` - Example agents

3. Add lazy imports in `__init__.py` to avoid dependency errors
4. Add optional dependencies in `pyproject.toml`
5. Add tests in `tests/frameworks/`

### Example Structure

```
agent_playground/frameworks/myframework/
├── __init__.py       # Lazy imports and exports
├── config.py         # MyFrameworkConfig(FrameworkConfig)
├── agent.py          # MyFrameworkAgent(BaseAgent)
├── tools.py          # MyFrameworkTool(BaseTool)
└── examples/
    ├── __init__.py
    └── simple_agent.py
```

## API Reference

::: agent_playground.frameworks.base
    options:
      show_source: true
      members:
        - Agent
        - Tool
        - Memory
        - FrameworkConfig
