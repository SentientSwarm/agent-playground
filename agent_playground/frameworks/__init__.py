"""Agent frameworks package.

This package provides adapters for multiple agent frameworks:
- BeeAI: Multi-agent orchestration with workflows, tools, and RAG
- LangGraph: Stateful agent workflows with graph-based orchestration
- OpenHands: Autonomous software development agents
- Agno: Lightweight agent framework

Each framework is available as an optional dependency:
    pip install agent-playground[beeai]
    pip install agent-playground[langgraph]
    pip install agent-playground[openhands]
    pip install agent-playground[agno]
    pip install agent-playground[all]  # Install all frameworks
"""

from agent_playground.frameworks.base import Agent, FrameworkConfig, Memory, Tool

__all__ = [
    "Agent",
    "FrameworkConfig",
    "Memory",
    "Tool",
]
