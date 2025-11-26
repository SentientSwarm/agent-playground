"""Example: AgentScope Dialog Agent.

This example demonstrates how to create a simple dialog agent
using AgentScope.

Usage:
    from agent_playground.frameworks.agentscope.examples.dialog_agent import run_example

    asyncio.run(run_example())
"""

from __future__ import annotations


async def run_example() -> None:
    """Run the AgentScope dialog agent example."""
    from agent_playground.frameworks.agentscope import AgentScopeConfig, get_agent_class

    # Create configuration
    config = AgentScopeConfig(
        model_name="gpt-4",
        model_type="openai",
        temperature=0.7,
    )

    # Create agent
    AgentScopeAgent = get_agent_class()
    agent = AgentScopeAgent(config=config, name="dialog-agent")

    # Run a simple conversation
    response = await agent.arun("Hello! Can you introduce yourself?")
    print(f"Agent: {response}")

    response = await agent.arun("What can you help me with?")
    print(f"Agent: {response}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(run_example())
