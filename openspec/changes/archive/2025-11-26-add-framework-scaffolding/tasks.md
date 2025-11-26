# Tasks: Add Framework Scaffolding

## 1. Base Infrastructure

- [x] 1.1 Create `agent_playground/frameworks/` package with `__init__.py`
- [x] 1.2 Create `agent_playground/frameworks/base/` package
- [x] 1.3 Implement `base/agent.py` with Agent protocol (both `run()` sync and `arun()` async methods)
- [x] 1.4 Implement `base/tool.py` with Tool protocol
- [x] 1.5 Implement `base/memory.py` with Memory protocol
- [x] 1.6 Implement `base/config.py` with FrameworkConfig base

## 2. BeeAI Framework

- [x] 2.1 Create `agent_playground/frameworks/beeai/` package
- [x] 2.2 Implement `beeai/config.py` with BeeAI-specific settings
- [x] 2.3 Implement `beeai/agent.py` with BeeAIAgent wrapper
- [x] 2.4 Implement `beeai/tools.py` with tool adapters
- [x] 2.5 Create `beeai/examples/` package with example agent
- [x] 2.6 Add beeai optional dependency to pyproject.toml

## 3. LangGraph Framework

- [x] 3.1 Create `agent_playground/frameworks/langgraph/` package
- [x] 3.2 Implement `langgraph/config.py` with LangGraph settings
- [x] 3.3 Implement `langgraph/agent.py` with LangGraphAgent wrapper
- [x] 3.4 Implement `langgraph/tools.py` with tool adapters
- [x] 3.5 Create `langgraph/examples/` package with example agent
- [x] 3.6 Add langgraph optional dependency to pyproject.toml

## 4. OpenHands Framework

- [x] 4.1 Create `agent_playground/frameworks/openhands/` package
- [x] 4.2 Implement `openhands/config.py` with OpenHands settings
- [x] 4.3 Implement `openhands/agent.py` with OpenHandsAgent wrapper
- [x] 4.4 Create `openhands/examples/` package with example agent
- [x] 4.5 Add openhands optional dependency to pyproject.toml

## 5. Agno Framework

- [x] 5.1 Create `agent_playground/frameworks/agno/` package
- [x] 5.2 Implement `agno/config.py` with Agno settings
- [x] 5.3 Implement `agno/agent.py` with AgnoAgent wrapper
- [x] 5.4 Implement `agno/tools.py` with tool adapters
- [x] 5.5 Create `agno/examples/` package with example agent
- [x] 5.6 Add agno optional dependency to pyproject.toml

## 6. Testing

- [x] 6.1 Create `tests/frameworks/` test package
- [x] 6.2 Add tests for base protocols
- [x] 6.3 Add tests for each framework (with mocked dependencies)
- [x] 6.4 Update CI matrix to test framework extras

## 7. Documentation

- [x] 7.1 Add framework scaffolding section to docs
- [x] 7.2 Document how to add new frameworks
- [x] 7.3 Add usage examples for each framework
- [x] 7.4 Create framework compatibility matrix (async/sync, features supported)
- [x] 7.5 Document any limitations per framework
