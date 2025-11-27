"""LangGraph code review implementation.

This module provides a LangGraph-specific implementation of the code review
agent using graph-based orchestration with parallel execution.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Any

from agent_playground.code_review.base import BaseCodeReviewAgent
from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewInput,
    ReviewResult,
    ReviewStats,
)

if TYPE_CHECKING:
    pass

# Check if LangGraph is available
try:
    import langgraph  # noqa: F401

    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False


class LangGraphCodeReviewAgent(BaseCodeReviewAgent):
    """LangGraph implementation of code review agent.

    Uses LangGraph's graph-based orchestration with nodes for each
    reviewer and parallel branching for concurrent execution.

    The graph structure:
    - START -> [all reviewer nodes in parallel]
    - [all reviewers] -> cross_review
    - cross_review -> consolidate
    - consolidate -> END
    """

    def __init__(
        self,
        reviewers: list[ReviewerCategory] | None = None,
        quick_mode: bool = False,
        model_name: str = "claude-sonnet-4-5-20250929",
        api_key: str | None = None,
    ) -> None:
        """Initialize the LangGraph code review agent.

        Args:
            reviewers: Specific reviewers to use.
            quick_mode: If True, skip cross-review phase.
            model_name: The model to use for reviews.
            api_key: API key for the LLM provider.

        Raises:
            ImportError: If LangGraph is not installed.
        """
        if not LANGGRAPH_AVAILABLE:
            raise ImportError(
                "LangGraph is not installed. Install it with: uv sync --extra langgraph"
            )

        super().__init__(reviewers=reviewers, quick_mode=quick_mode)
        self._model_name = model_name
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self._graph: Any = None
        self._llm: Any = None

    def _get_llm(self) -> Any:
        """Get the LLM instance (lazy initialization)."""
        if self._llm is None:
            from langchain_anthropic import ChatAnthropic

            self._llm = ChatAnthropic(
                model=self._model_name,
                api_key=self._api_key,
                max_tokens=4096,
                temperature=0.0,
            )
        return self._llm

    def _get_graph(self) -> Any:
        """Get the compiled graph (lazy initialization)."""
        if self._graph is None:
            from agent_playground.frameworks.langgraph.code_review.graph import (
                create_code_review_graph,
            )

            self._graph = create_code_review_graph(
                llm=self._get_llm(),
                reviewers=self._reviewers,
                quick_mode=self.quick_mode,
            )
        return self._graph

    async def review(self, review_input: ReviewInput) -> ReviewResult:
        """Run the code review using LangGraph.

        This overrides the base implementation to use the native
        LangGraph graph execution.

        Args:
            review_input: The review input with diff content.

        Returns:
            ReviewResult with all findings.
        """
        from agent_playground.frameworks.langgraph.code_review.graph import (
            run_code_review,
        )

        graph = self._get_graph()
        return await run_code_review(
            graph=graph,
            review_input=review_input,
            quick_mode=self.quick_mode,
        )

    async def _run_reviewers(self, diff_content: str) -> list[Finding]:
        """Not used - review() handles the full workflow."""
        return []

    async def _run_cross_review(
        self,
        findings: list[Finding],
    ) -> dict[str, Any]:
        """Not used - review() handles the full workflow."""
        return {}

    async def _consolidate(
        self,
        findings: list[Finding],
        cross_review_feedback: dict[str, Any],
        review_input: ReviewInput,
    ) -> ReviewResult:
        """Not used - review() handles the full workflow."""
        return ReviewResult(
            summary="",
            stats=ReviewStats(),
            findings=[],
            input_ref=review_input.ref,
            base_ref=review_input.base,
            reviewed_files=[],
        )


def get_code_review_agent(
    reviewers: list[ReviewerCategory] | None = None,
    quick_mode: bool = False,
    model_name: str = "claude-sonnet-4-5-20250929",
    api_key: str | None = None,
) -> LangGraphCodeReviewAgent:
    """Get a LangGraph code review agent.

    Args:
        reviewers: Specific reviewers to use.
        quick_mode: If True, skip cross-review phase.
        model_name: The model to use.
        api_key: API key for the LLM provider.

    Returns:
        Configured LangGraph code review agent.
    """
    return LangGraphCodeReviewAgent(
        reviewers=reviewers,
        quick_mode=quick_mode,
        model_name=model_name,
        api_key=api_key,
    )


__all__ = ["LangGraphCodeReviewAgent", "get_code_review_agent"]
