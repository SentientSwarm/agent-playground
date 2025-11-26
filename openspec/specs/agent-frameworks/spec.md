# agent-frameworks Specification

## Purpose
TBD - created by archiving change add-framework-scaffolding. Update Purpose after archive.
## Requirements
### Requirement: Framework Package Structure

The system SHALL organize framework implementations under `agent_playground/frameworks/` with a consistent subpackage structure per framework.

#### Scenario: Framework discovery

- **WHEN** a developer imports `agent_playground.frameworks`
- **THEN** they can access `base`, `beeai`, `langgraph`, `openhands`, and `agno` subpackages

#### Scenario: Framework isolation

- **WHEN** only one framework is installed (e.g., `pip install agent-playground[beeai]`)
- **THEN** importing other framework modules SHALL raise `ImportError` with a helpful message about installing the extra

### Requirement: Base Agent Protocol

The system SHALL provide a `Protocol` class defining the common interface for all agent implementations, supporting both sync and async execution patterns.

#### Scenario: Protocol definition

- **WHEN** a developer imports `from agent_playground.frameworks.base import Agent`
- **THEN** they receive a runtime-checkable Protocol with `run(input: str) -> str` sync method, `arun(input: str) -> str` async method, and `name` property

#### Scenario: Protocol compliance check

- **WHEN** a framework-specific agent class implements the required methods
- **THEN** `isinstance(agent, Agent)` SHALL return `True`

#### Scenario: Native async framework

- **WHEN** a framework is natively async (e.g., BeeAI)
- **THEN** the adapter SHALL implement `arun()` natively and `run()` as a sync wrapper

#### Scenario: Native sync framework

- **WHEN** a framework is natively sync
- **THEN** the adapter SHALL implement `run()` natively and `arun()` as an async wrapper

### Requirement: Base Tool Protocol

The system SHALL provide a `Protocol` class defining the common interface for agent tools.

#### Scenario: Tool protocol definition

- **WHEN** a developer imports `from agent_playground.frameworks.base import Tool`
- **THEN** they receive a Protocol with `name`, `description` properties and `execute(**kwargs)` async method

### Requirement: Base Memory Protocol

The system SHALL provide a `Protocol` class defining the common interface for agent memory/state management.

#### Scenario: Memory protocol definition

- **WHEN** a developer imports `from agent_playground.frameworks.base import Memory`
- **THEN** they receive a Protocol with `add(key, value)`, `get(key)`, and `clear()` methods

### Requirement: Framework Configuration

Each framework subpackage SHALL provide a Pydantic-based configuration class extending the base `FrameworkConfig`.

#### Scenario: BeeAI configuration

- **WHEN** a developer imports `from agent_playground.frameworks.beeai import BeeAIConfig`
- **THEN** they can configure BeeAI-specific settings like model provider, tools, and memory backend

#### Scenario: LangGraph configuration

- **WHEN** a developer imports `from agent_playground.frameworks.langgraph import LangGraphConfig`
- **THEN** they can configure LangGraph-specific settings like graph structure and checkpointing

#### Scenario: Environment variable loading

- **WHEN** framework config is instantiated without arguments
- **THEN** it SHALL load values from environment variables with appropriate prefixes (e.g., `BEEAI_`, `LANGGRAPH_`)

### Requirement: Optional Dependencies

Framework dependencies SHALL be declared as optional extras in `pyproject.toml`.

#### Scenario: Minimal installation

- **WHEN** a user runs `pip install agent-playground`
- **THEN** no framework dependencies are installed

#### Scenario: Single framework installation

- **WHEN** a user runs `pip install agent-playground[beeai]`
- **THEN** only BeeAI framework dependencies are installed

#### Scenario: All frameworks installation

- **WHEN** a user runs `pip install agent-playground[all]`
- **THEN** all framework dependencies are installed

### Requirement: Lazy Import Pattern

Framework modules SHALL use lazy imports to prevent ImportError when framework dependencies are not installed.

#### Scenario: Safe import without dependency

- **WHEN** beeai package is not installed
- **AND** a developer imports `agent_playground.frameworks.beeai`
- **THEN** no ImportError occurs at module level

#### Scenario: Error on use without dependency

- **WHEN** beeai package is not installed
- **AND** a developer attempts to instantiate `BeeAIAgent`
- **THEN** an ImportError with installation instructions is raised

### Requirement: BeeAI Framework Adapter

The system SHALL provide a BeeAI adapter implementing the base Agent protocol.

#### Scenario: BeeAI agent creation

- **WHEN** a developer creates a `BeeAIAgent` with valid configuration
- **THEN** the agent wraps the BeeAI framework's agent capabilities

#### Scenario: BeeAI agent execution

- **WHEN** `agent.run("Hello")` is called on a BeeAIAgent
- **THEN** it delegates to the underlying BeeAI framework and returns the response

### Requirement: LangGraph Framework Adapter

The system SHALL provide a LangGraph adapter implementing the base Agent protocol.

#### Scenario: LangGraph agent creation

- **WHEN** a developer creates a `LangGraphAgent` with valid configuration
- **THEN** the agent wraps LangGraph's stateful graph capabilities

#### Scenario: LangGraph agent execution

- **WHEN** `agent.run("Hello")` is called on a LangGraphAgent
- **THEN** it executes the configured graph and returns the final output

### Requirement: OpenHands Framework Adapter

The system SHALL provide an OpenHands adapter implementing the base Agent protocol.

#### Scenario: OpenHands agent creation

- **WHEN** a developer creates an `OpenHandsAgent` with valid configuration
- **THEN** the agent wraps OpenHands' autonomous development capabilities

### Requirement: Agno Framework Adapter

The system SHALL provide an Agno adapter implementing the base Agent protocol.

#### Scenario: Agno agent creation

- **WHEN** a developer creates an `AgnoAgent` with valid configuration
- **THEN** the agent wraps Agno's lightweight agent capabilities

### Requirement: Example Agents

Each framework subpackage SHALL include an `examples/` module with working example agents demonstrating the framework's capabilities.

#### Scenario: Example agent discovery

- **WHEN** a developer imports `from agent_playground.frameworks.beeai.examples import SimpleChatAgent`
- **THEN** they receive a functional example agent configured with sensible defaults

#### Scenario: Example agent execution

- **WHEN** a developer instantiates and runs an example agent
- **THEN** it demonstrates the framework's core capabilities with minimal configuration

### Requirement: Framework Compatibility Documentation

The system SHALL maintain documentation describing each framework's capabilities and limitations.

#### Scenario: Compatibility matrix

- **WHEN** a developer views the framework documentation
- **THEN** they see a matrix showing async/sync support, tool support, memory support, and other capabilities per framework

#### Scenario: Limitation documentation

- **WHEN** an agent pattern cannot be implemented in a framework due to missing capabilities
- **THEN** the documentation SHALL explain the limitation and suggest alternatives

