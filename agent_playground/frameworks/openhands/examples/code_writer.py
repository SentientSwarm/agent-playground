"""Code writer agent example using OpenHands.

This module demonstrates a code-writing agent using the OpenHands framework.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from agent_playground.frameworks.openhands.agent import OpenHandsAgent
from agent_playground.frameworks.openhands.config import OpenHandsConfig


class CodeWriterAgent(OpenHandsAgent):
    """A code-writing agent using OpenHands.

    This example demonstrates autonomous code generation capabilities,
    including writing functions, classes, and complete modules.

    Example:
        >>> from agent_playground.frameworks.openhands.examples import CodeWriterAgent
        >>> agent = CodeWriterAgent(workspace_dir="/tmp/my_project")
        >>> response = await agent.arun("Create a REST API for a todo list app")
    """

    def __init__(
        self,
        workspace_dir: str | Path | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the code writer agent.

        Args:
            workspace_dir: Directory for generated code.
            **kwargs: Additional configuration options passed to OpenHandsConfig.
        """
        config_kwargs: dict[str, Any] = {**kwargs}
        if workspace_dir is not None:
            config_kwargs["workspace_dir"] = Path(workspace_dir)

        config = OpenHandsConfig(**config_kwargs)
        super().__init__(config=config, name="code-writer-agent")

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Generate code based on the task description.

        Args:
            input: Description of the code to generate.
            **kwargs: Additional options.

        Returns:
            Summary of generated code and file paths.
        """
        # Delegate to parent implementation
        return await super()._arun(input, **kwargs)
