"""BeeAI code review implementation.

This module provides a BeeAI-specific implementation of the code review
agent using BeeAI's AgentWorkflow for multi-agent orchestration.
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

# Check if BeeAI is available
try:
    import beeai_framework  # noqa: F401

    BEEAI_AVAILABLE = True
except ImportError:
    BEEAI_AVAILABLE = False


class BeeAICodeReviewAgent(BaseCodeReviewAgent):
    """BeeAI implementation of code review agent.

    Uses BeeAI's AgentWorkflow for multi-agent orchestration with
    specialized reviewer agents for each category.

    The workflow structure:
    - Multiple reviewer agents (architecture, complexity, quality, security, operations)
    - Each reviewer analyzes the diff and produces findings
    - A consolidator agent combines and deduplicates findings
    """

    def __init__(
        self,
        reviewers: list[ReviewerCategory] | None = None,
        quick_mode: bool = False,
        model_name: str = "claude-sonnet-4-5-20250929",
        api_key: str | None = None,
    ) -> None:
        """Initialize the BeeAI code review agent.

        Args:
            reviewers: Specific reviewers to use.
            quick_mode: If True, use quick mode (fewer reviewers).
            model_name: The model to use for reviews.
            api_key: API key for the LLM provider.

        Raises:
            ImportError: If BeeAI is not installed.
        """
        if not BEEAI_AVAILABLE:
            raise ImportError(
                "BeeAI is not installed. Install it with: uv sync --extra beeai"
            )

        super().__init__(reviewers=reviewers, quick_mode=quick_mode)
        self._model_name = model_name
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self._llm: Any = None

    def _get_llm(self) -> Any:
        """Get the LLM instance (lazy initialization).

        Uses langchain_anthropic directly since BeeAI's LangChain adapter
        has compatibility issues with the Anthropic API.
        """
        if self._llm is None:
            from langchain_anthropic import ChatAnthropic

            self._llm = ChatAnthropic(
                model=self._model_name,
                api_key=self._api_key,
                max_tokens=4096,
                temperature=0.0,
            )
        return self._llm

    async def review(self, review_input: ReviewInput) -> ReviewResult:
        """Run the code review using BeeAI workflow.

        This overrides the base implementation to use the native
        BeeAI AgentWorkflow execution.

        Args:
            review_input: The review input with diff content.

        Returns:
            ReviewResult with all findings.
        """
        from agent_playground.frameworks.beeai.code_review.workflow import (
            run_code_review,
        )

        llm = self._get_llm()
        return await run_code_review(
            llm=llm,
            review_input=review_input,
            reviewers=self._reviewers,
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
) -> BeeAICodeReviewAgent:
    """Get a BeeAI code review agent.

    Args:
        reviewers: Specific reviewers to use.
        quick_mode: If True, use quick mode.
        model_name: The model to use.
        api_key: API key for the LLM provider.

    Returns:
        Configured BeeAI code review agent.
    """
    return BeeAICodeReviewAgent(
        reviewers=reviewers,
        quick_mode=quick_mode,
        model_name=model_name,
        api_key=api_key,
    )


__all__ = ["BeeAICodeReviewAgent", "get_code_review_agent"]
