# Change: Add Agent Framework Scaffolding

## Why

The project's core purpose is to implement and compare agents across multiple frameworks (BeeAI, LangGraph, OpenHands, Agno). Currently, the codebase lacks any structure for framework-specific development. Scaffolding is needed to establish consistent patterns, shared abstractions, and a clear module organization for building agents in each target framework.

## What Changes

- Add framework-specific subpackages under `agent_playground/frameworks/`
- Create base abstractions for cross-framework agent interfaces
- Add configuration management per framework
- Establish consistent patterns for agent implementation, tools, and memory
- Add example agents demonstrating each framework's capabilities

## Impact

- Affected specs: New capability `agent-frameworks`
- Affected code:
  - `agent_playground/frameworks/` (new package)
  - `agent_playground/frameworks/base/` (shared abstractions)
  - `agent_playground/frameworks/beeai/` (BeeAI implementation)
  - `agent_playground/frameworks/langgraph/` (LangGraph implementation)
  - `agent_playground/frameworks/openhands/` (OpenHands implementation)
  - `agent_playground/frameworks/agno/` (Agno implementation)
  - `tests/frameworks/` (corresponding tests)
  - `pyproject.toml` (optional dependencies per framework)
