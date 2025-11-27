"""Code review orchestrator - default implementation.

This module provides a default implementation of the code review
orchestrator that works with any LLM provider through a simple interface.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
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


# Type alias for LLM call function
LLMCallFunc = Callable[[str, str], str]
AsyncLLMCallFunc = Callable[[str, str], Any]  # Returns awaitable


class CodeReviewOrchestrator(BaseCodeReviewAgent):
    """Default code review orchestrator.

    Uses a simple callback interface to call the LLM, making it
    framework-agnostic.
    """

    def __init__(
        self,
        llm_call: AsyncLLMCallFunc | None = None,
        reviewers: list[ReviewerCategory] | None = None,
        quick_mode: bool = False,
    ) -> None:
        """Initialize the orchestrator.

        Args:
            llm_call: Async function to call the LLM. Takes (system_prompt, user_message)
                     and returns the response string.
            reviewers: Specific reviewers to use.
            quick_mode: If True, use quick mode.
        """
        super().__init__(reviewers=reviewers, quick_mode=quick_mode)
        self._llm_call = llm_call

    async def _call_llm(self, system_prompt: str, user_message: str) -> str:
        """Call the LLM with the given prompts.

        Args:
            system_prompt: The system prompt.
            user_message: The user message.

        Returns:
            The LLM response.
        """
        if self._llm_call is None:
            # Return a placeholder if no LLM is configured
            return "[]"

        result = self._llm_call(system_prompt, user_message)
        if asyncio.iscoroutine(result):
            return await result  # type: ignore[no-any-return]
        return result  # type: ignore[no-any-return]

    async def _run_reviewers(self, diff_content: str) -> list[Finding]:
        """Run all specialty reviewers in parallel."""
        tasks = []
        for category in self._reviewers:
            tasks.append(self._run_single_reviewer(category, diff_content))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        all_findings: list[Finding] = []
        for result in results:
            if isinstance(result, list):
                all_findings.extend(result)
            # Silently ignore exceptions from individual reviewers

        return all_findings

    async def _run_single_reviewer(
        self,
        category: ReviewerCategory,
        diff_content: str,
    ) -> list[Finding]:
        """Run a single reviewer.

        Args:
            category: The reviewer category.
            diff_content: The diff content to review.

        Returns:
            List of findings from this reviewer.
        """
        system_prompt = self.get_reviewer_system_prompt(category)
        user_message = f"Please review the following code changes:\n\n{diff_content}"

        response = await self._call_llm(system_prompt, user_message)
        return self._parse_findings_from_llm(response, category)

    async def _run_cross_review(
        self,
        findings: list[Finding],
    ) -> dict[str, Any]:
        """Run cross-review phase."""
        if not findings:
            return {}

        # Group findings by category
        by_category: dict[ReviewerCategory, list[Finding]] = {}
        for finding in findings:
            if finding.category not in by_category:
                by_category[finding.category] = []
            by_category[finding.category].append(finding)

        # Each reviewer reviews others' findings
        tasks = []
        for category in self._reviewers:
            if category in by_category:
                my_findings = by_category[category]
                other_findings = [f for f in findings if f.category != category]
                if other_findings:
                    tasks.append(
                        self._run_single_cross_review(
                            category, other_findings, my_findings
                        )
                    )

        results = await asyncio.gather(*tasks, return_exceptions=True)

        feedback: dict[str, Any] = {}
        for i, result in enumerate(results):
            if isinstance(result, dict):
                feedback[self._reviewers[i].value] = result

        return feedback

    async def _run_single_cross_review(
        self,
        category: ReviewerCategory,
        other_findings: list[Finding],
        my_findings: list[Finding],
    ) -> dict[str, Any]:
        """Run cross-review for a single reviewer.

        Args:
            category: The reviewer category.
            other_findings: Findings from other reviewers.
            my_findings: This reviewer's findings.

        Returns:
            Cross-review feedback.
        """
        system_prompt = self.get_reviewer_system_prompt(category)
        user_message = self.get_cross_review_prompt(other_findings, my_findings)

        response = await self._call_llm(system_prompt, user_message)

        # Try to parse the response
        try:
            import json

            json_str = response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]

            return json.loads(json_str.strip())  # type: ignore[no-any-return]
        except Exception:
            return {}

    async def _consolidate(
        self,
        findings: list[Finding],
        cross_review_feedback: dict[str, Any],
        review_input: ReviewInput,
    ) -> ReviewResult:
        """Consolidate all findings."""
        if not findings:
            return ReviewResult(
                summary="No issues found in the code review.",
                stats=ReviewStats(files_reviewed=len(review_input.files)),
                findings=[],
                input_ref=review_input.ref,
                base_ref=review_input.base,
                reviewed_files=[f.path for f in review_input.files],
            )

        consolidator_prompt = self.get_consolidator_prompt(
            findings, cross_review_feedback
        )

        response = await self._call_llm(
            "You are a senior code reviewer consolidating feedback.",
            consolidator_prompt,
        )

        return self._parse_consolidation_response(response, review_input, findings)


def create_claude_orchestrator(
    api_key: str | None = None,
    model: str = "claude-sonnet-4-5-20250929",
    reviewers: list[ReviewerCategory] | None = None,
    quick_mode: bool = False,
) -> CodeReviewOrchestrator:
    """Create a code review orchestrator powered by Claude.

    Args:
        api_key: Anthropic API key. Uses ANTHROPIC_API_KEY env var if not provided.
        model: Model to use. Defaults to Claude Sonnet 4.5.
        reviewers: Specific reviewers to use.
        quick_mode: If True, use quick mode.

    Returns:
        Configured orchestrator with Claude as the LLM backend.
    """
    from agent_playground.code_review.llm import create_claude_caller

    claude = create_claude_caller(api_key=api_key, model=model)

    return CodeReviewOrchestrator(
        llm_call=claude.call,
        reviewers=reviewers,
        quick_mode=quick_mode,
    )


async def create_mock_review(review_input: ReviewInput) -> ReviewResult:
    """Create a mock review result for testing.

    Args:
        review_input: The review input.

    Returns:
        A mock review result.
    """
    findings = []

    # Add some mock findings based on files
    for file_diff in review_input.files[:3]:  # Limit to first 3 files
        if file_diff.path.endswith(".py"):
            findings.append(
                Finding(
                    severity="medium",  # type: ignore[arg-type]
                    category=ReviewerCategory.QUALITY,
                    file=file_diff.path,
                    line=1,
                    title="Consider adding docstring",
                    description="This file could benefit from a module-level docstring.",
                    suggestion="Add a docstring at the top of the file explaining its purpose.",
                    reviewers=["quality"],
                )
            )

    return ReviewResult(
        summary=f"Reviewed {len(review_input.files)} files with {len(findings)} findings.",
        stats=ReviewStats.from_findings(findings, len(review_input.files)),
        findings=findings,
        input_ref=review_input.ref,
        base_ref=review_input.base,
        reviewed_files=[f.path for f in review_input.files],
    )
