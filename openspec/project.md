# Project Context

## Purpose

Agent Playground is a multi-framework laboratory for implementing, comparing, and evolving AI agent patterns. The project serves two primary goals:

1. **Framework Comparison**: Implement equivalent agents across different frameworks to highlight strengths, gaps, and trade-offs in the agentic AI landscape
2. **Pattern Incubation**: Serve as a seeding ground for special-purpose agents that may be tied to one or more frameworks, exploring production-ready patterns

## Tech Stack

### Language & Package Management
- **Language**: Python 3.11+ (required by BeeAI framework)
- **Package Manager**: uv
- **Build System**: setuptools

### Agent Frameworks (Primary Focus)
- **[BeeAI Framework](https://github.com/i-am-bee/beeai-framework)** - Multi-agent orchestration with workflows, tools, RAG, and multi-protocol serving (A2A, MCP)
- **[LangGraph](https://github.com/langchain-ai/langgraph)** - Stateful agent workflows with graph-based orchestration
- **[OpenHands](https://github.com/All-Hands-AI/OpenHands)** - Autonomous software development agents
- **[Agno](https://github.com/agno-agi/agno)** - Lightweight agent framework

### Core Dependencies
- pydantic (>=2.10.2) - Data validation and settings management
- pydantic-settings (>=2.6.1) - Configuration from environment variables

### Development Tools
- pytest + pytest-cov - Testing with coverage
- mypy - Static type checking (strict mode)
- ruff - Linting and formatting
- pre-commit - Git hooks for code quality
- tox-uv - Multi-Python version testing
- deptry - Dependency checking
- MkDocs + mkdocs-material - Documentation

## Project Conventions

### Code Style
- **Formatter**: Ruff (preview mode enabled)
- **Line Length**: 120 characters max
- **Linting Rules**: Comprehensive ruleset including:
  - flake8-bandit (security)
  - flake8-bugbear (common bugs)
  - flake8-comprehensions
  - flake8-simplify
  - isort (import sorting)
  - pyupgrade (modern Python syntax)
- **Type Hints**: Required on all functions (`disallow_untyped_defs = true`)
- **Docstrings**: Google-style format
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Async**: Use async/await patterns (standard in agent frameworks)

### Architecture Patterns
- **Configuration**: Pydantic Settings pattern with environment file support
- **Module Structure**: Framework-specific subpackages under `agent_playground/`
- **Validation**: Use Pydantic validators for input validation
- **Logging**: Standard library logging with configurable levels
- **Pattern Implementation**: Each agentic pattern should be implemented as a standalone, testable module

### Testing Strategy
- **Framework**: pytest
- **Location**: `tests/` directory mirrors `agent_playground/` structure
- **Coverage**: Required, reported via Codecov
- **Test Naming**: `test_<module>.py` containing `test_<function>()` functions
- **CI Matrix**: Tests run against Python 3.11, 3.12, 3.13
- **Assertions**: Use `assert` statements (S101 ignored in tests)
- **Mocking**: Mock LLM calls in unit tests; use integration tests for real API calls

### Git Workflow
- **Main Branch**: `main`
- **Branching**: Feature branches for development (`name-of-your-bugfix-or-feature`)
- **PR Requirements**:
  - Tests must pass
  - Code quality checks (lint, type check, deptry)
  - Documentation builds successfully
- **Commit Messages**: Imperative mood, concise subject line
- **CI/CD**: GitHub Actions on push to main and PRs
- **Releases**: Tag-based releases to PyPI

## Domain Context

### Agentic AI Pattern Categories

Reference patterns from [awesome-agentic-patterns](https://github.com/nibzard/awesome-agentic-patterns):

**Context & Memory**
- Context Window Management, Dynamic Context Injection
- Episodic Memory Retrieval, Filesystem-Based State
- Memory Synthesis from Execution Logs

**Feedback Loops**
- Reflection Loop, Self-Critique Evaluator
- CI Feedback Integration, Spec-As-Test Validation

**Learning & Adaptation**
- Agent Reinforcement Fine-Tuning (RFT)
- Skill Library Evolution, Compounding Engineering

**Orchestration & Control**
- Plan-Then-Execute, Sub-Agent Spawning
- Dual LLM Pattern, Multi-Model Orchestration
- Language Agent Tree Search (LATS), Swarm Migration

**Reliability & Evaluation**
- Structured Output Specification
- CriticGPT-Style Review, Extended Coherence Sessions

**Tool Use & Environment**
- Code-Over-API, Code-Then-Execute
- Progressive Tool Discovery, LLM-Friendly API Design

**UX & Collaboration**
- Human-in-the-Loop Approval, Spectrum of Control
- Verbose Reasoning Transparency

### Multi-Agent Design Patterns

Reference patterns from [Google Cloud Architecture](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system):

| Pattern | Use Case |
|---------|----------|
| Single-agent | Multi-step tasks with tool access |
| Sequential | Fixed-order workflows |
| Parallel | Concurrent sub-tasks for latency reduction |
| Loop | Iterative refinement until termination |
| Review & Critique | Output validation before completion |
| Coordinator | Adaptive routing in structured processes |
| Hierarchical | Open-ended problems requiring planning |
| Swarm | Collaborative debate for complex problems |
| ReAct | Dynamic thought-action-observation loops |
| Human-in-the-Loop | Critical decision checkpoints |

### AI Development Patterns

Reference patterns from [ai-development-patterns](https://github.com/PaulDuvall/ai-development-patterns):

- **Spec-Driven Development** - Executable specifications guide generation
- **Planned Implementation** - Explicit implementation plans before coding
- **Progressive Enhancement** - Small deployable iterations
- **Atomic Decomposition** - Independently implementable tasks
- **Parallel Agents** - Concurrent AI agent execution
- **Constrained Generation** - Prevent over-engineering
- **Observable Development** - Strategic logging for visibility

## Important Constraints

- **Python Version**: Python 3.11+ (BeeAI requirement)
- **Type Safety**: All code must pass mypy strict checks
- **Security**: Code must pass bandit security linting
- **Licensing**: Only use dependencies with permissive licenses (MIT, Apache 2.0, BSD). Avoid GPL, LGPL, BSL, SSPL, or other copyleft/source-available licenses

## External Dependencies

### Infrastructure
- **GitHub**: Repository hosting, Actions for CI/CD
- **PyPI**: Package distribution
- **Codecov**: Coverage reporting

### LLM Providers (via framework integrations)
- OpenAI, Anthropic, Google, Ollama, and other providers supported by frameworks

### Knowledge Sources
- [awesome-agentic-patterns](https://github.com/nibzard/awesome-agentic-patterns) - Pattern catalog
- [ai-development-patterns](https://github.com/PaulDuvall/ai-development-patterns) - Development patterns
- [Google Cloud Agentic AI Guide](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system) - Design patterns

### Potential Integrations
- Vector databases (Chroma, Pinecone, Weaviate)
- Tool providers (web search, code execution, file systems)
- Memory/state persistence backends
