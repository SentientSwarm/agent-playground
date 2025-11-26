# Design: Agent Framework Scaffolding

## Context

Agent Playground needs to support multiple agent frameworks (BeeAI, LangGraph, OpenHands, Agno) with the ability to:
1. Compare equivalent implementations across frameworks
2. Share common abstractions where beneficial
3. Keep framework-specific code isolated
4. Allow optional installation of framework dependencies

## Goals / Non-Goals

**Goals:**
- Consistent module structure across all frameworks
- Shared base interfaces for agents, tools, and memory
- Framework dependencies as optional extras (not required for core install)
- Easy addition of new frameworks in the future
- Clear separation between framework adapters and business logic

**Non-Goals:**
- Creating a unified "super-framework" that abstracts all differences away
- Achieving 100% API compatibility between frameworks
- Supporting every feature of every framework (focus on common patterns)

## Decisions

### 1. Package Structure

```
agent_playground/
├── __init__.py
├── settings.py
└── frameworks/
    ├── __init__.py
    ├── base/
    │   ├── __init__.py
    │   ├── agent.py          # BaseAgent protocol/ABC
    │   ├── tool.py           # BaseTool protocol/ABC
    │   ├── memory.py         # BaseMemory protocol/ABC
    │   └── config.py         # Framework-agnostic config
    ├── beeai/
    │   ├── __init__.py
    │   ├── agent.py
    │   ├── tools.py
    │   └── config.py
    ├── langgraph/
    │   ├── __init__.py
    │   ├── agent.py
    │   ├── tools.py
    │   └── config.py
    ├── openhands/
    │   ├── __init__.py
    │   ├── agent.py
    │   └── config.py
    └── agno/
        ├── __init__.py
        ├── agent.py
        ├── tools.py
        └── config.py
```

**Rationale:** Flat structure within each framework keeps things simple. Base protocols allow type checking across frameworks without tight coupling.

### 2. Optional Dependencies via Extras

```toml
[project.optional-dependencies]
beeai = ["beeai-framework>=0.1.0"]
langgraph = ["langgraph>=0.2.0", "langchain-core>=0.3.0"]
openhands = ["openhands>=0.1.0"]
agno = ["agno>=0.1.0"]
all = ["agent-playground[beeai,langgraph,openhands,agno]"]
```

**Rationale:** Users only install what they need. Core package remains lightweight.

### 3. Base Protocols (Not ABCs)

Use Python `Protocol` classes for base interfaces rather than ABCs:

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Agent(Protocol):
    """Protocol for all agent implementations."""

    async def run(self, input: str) -> str:
        """Execute the agent with given input."""
        ...

    @property
    def name(self) -> str:
        """Agent identifier."""
        ...
```

**Rationale:** Protocols allow structural subtyping - framework classes don't need to explicitly inherit. More flexible for wrapping existing framework classes.

### 4. Lazy Imports

Each framework module SHALL use lazy imports to avoid loading framework dependencies unless explicitly used:

```python
# agent_playground/frameworks/beeai/__init__.py
def get_agent_class():
    from .agent import BeeAIAgent
    return BeeAIAgent
```

**Rationale:** Prevents import errors when a framework isn't installed.

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| Framework APIs change frequently | Pin minimum versions, document tested versions |
| Protocols may not capture all framework nuances | Keep protocols minimal, allow framework-specific extensions |
| Optional deps complicate testing | CI matrix tests each framework separately |
| BeeAI requires Python 3.11+ | Already addressed in pyproject.toml |

## Migration Plan

N/A - This is new scaffolding, no migration needed.

## Resolved Questions

### 1. Example Agents
**Decision:** Include example agents in an `examples/` module within each framework package.

Structure:
```
agent_playground/frameworks/beeai/
├── ...
└── examples/
    ├── __init__.py
    └── simple_chat.py
```

### 2. CLI for Running/Comparing Agents
**Decision:** Defer to a separate proposal. CLI design requires additional specification around:
- Agent discovery and registration
- Configuration file format
- Output comparison format
- Benchmarking capabilities

### 3. Async vs Sync Handling
**Decision:** Leverage each framework's native capabilities rather than forcing compatibility.

- If a framework is natively async, the adapter uses async
- If a framework is natively sync, the adapter uses sync
- Base protocols will define both `run()` (sync) and `arun()` (async) with default implementations that wrap each other
- If an agent pattern requires async but a framework doesn't support it, document the limitation rather than creating a non-functional adapter
- Compatibility matrix will be maintained in documentation
