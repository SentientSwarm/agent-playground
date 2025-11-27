"""Base classes and protocols for code review agents."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewInput,
    ReviewResult,
    ReviewStats,
    Severity,
)
from agent_playground.code_review.prompts import (
    CONSOLIDATOR_PROMPT,
    CROSS_REVIEW_PROMPT,
    format_diff_for_review,
    get_reviewer_prompt,
)

if TYPE_CHECKING:
    pass


@runtime_checkable
class SpecialtyReviewer(Protocol):
    """Protocol for specialty reviewer agents."""

    category: ReviewerCategory

    async def review(self, diff_content: str) -> list[Finding]:
        """Review code and return findings.

        Args:
            diff_content: The formatted diff content to review.

        Returns:
            List of findings from this reviewer.
        """
        ...


@runtime_checkable
class Consolidator(Protocol):
    """Protocol for consolidator agent."""

    async def consolidate(
        self,
        all_findings: list[Finding],
        cross_review_feedback: dict[str, Any],
    ) -> ReviewResult:
        """Consolidate findings from all reviewers.

        Args:
            all_findings: All findings from specialty reviewers.
            cross_review_feedback: Feedback from cross-review phase.

        Returns:
            Consolidated review result.
        """
        ...


class BaseCodeReviewAgent(ABC):
    """Base class for code review orchestration.

    This class provides the common orchestration logic for running
    specialty reviewers, cross-review, and consolidation. Framework-specific
    implementations override the abstract methods.
    """

    DEFAULT_REVIEWERS = [
        ReviewerCategory.ARCHITECTURE,
        ReviewerCategory.COMPLEXITY,
        ReviewerCategory.QUALITY,
        ReviewerCategory.SECURITY,
        ReviewerCategory.OPERATIONS,
    ]

    QUICK_MODE_REVIEWERS = [
        ReviewerCategory.SECURITY,
        ReviewerCategory.QUALITY,
    ]

    def __init__(
        self,
        reviewers: list[ReviewerCategory] | None = None,
        quick_mode: bool = False,
    ) -> None:
        """Initialize the code review agent.

        Args:
            reviewers: Specific reviewers to use. Defaults to all reviewers.
            quick_mode: If True, use quick mode (fewer reviewers, no cross-review).
        """
        self.quick_mode = quick_mode

        if reviewers:
            self._reviewers = reviewers
        elif quick_mode:
            self._reviewers = self.QUICK_MODE_REVIEWERS
        else:
            self._reviewers = self.DEFAULT_REVIEWERS

    @property
    def reviewers(self) -> list[ReviewerCategory]:
        """Get the list of reviewers to use."""
        return self._reviewers

    async def review(self, review_input: ReviewInput) -> ReviewResult:
        """Execute a complete code review.

        Args:
            review_input: The review input containing diff information.

        Returns:
            Complete review result with all findings.
        """
        # Format diff for review
        files_data = [
            {
                "path": f.path,
                "is_new": f.is_new,
                "is_deleted": f.is_deleted,
                "is_renamed": f.is_renamed,
                "old_path": f.old_path,
                "hunks": [{"content": h.content} for h in f.hunks],
            }
            for f in review_input.files
        ]
        diff_content = format_diff_for_review(files_data)

        # Run specialty reviewers in parallel
        all_findings = await self._run_reviewers(diff_content)

        # Run cross-review unless in quick mode
        cross_review_feedback: dict[str, Any] = {}
        if not self.quick_mode and len(self._reviewers) > 1:
            cross_review_feedback = await self._run_cross_review(all_findings)

        # Consolidate findings
        result = await self._consolidate(
            all_findings,
            cross_review_feedback,
            review_input,
        )

        return result

    @abstractmethod
    async def _run_reviewers(self, diff_content: str) -> list[Finding]:
        """Run all specialty reviewers in parallel.

        Args:
            diff_content: The formatted diff content.

        Returns:
            Combined list of findings from all reviewers.
        """
        ...

    @abstractmethod
    async def _run_cross_review(
        self,
        findings: list[Finding],
    ) -> dict[str, Any]:
        """Run cross-review phase where reviewers see each other's findings.

        Args:
            findings: All findings from initial review.

        Returns:
            Cross-review feedback from each reviewer.
        """
        ...

    @abstractmethod
    async def _consolidate(
        self,
        findings: list[Finding],
        cross_review_feedback: dict[str, Any],
        review_input: ReviewInput,
    ) -> ReviewResult:
        """Consolidate all findings into final result.

        Args:
            findings: All findings from reviewers.
            cross_review_feedback: Feedback from cross-review phase.
            review_input: Original review input.

        Returns:
            Consolidated review result.
        """
        ...

    def _parse_findings_from_llm(
        self,
        response: str,
        category: ReviewerCategory,
    ) -> list[Finding]:
        """Parse findings from LLM response.

        Args:
            response: The LLM response (should be JSON).
            category: The reviewer category.

        Returns:
            List of parsed findings.
        """
        try:
            # Try to extract JSON from response
            json_str = response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]

            data = json.loads(json_str.strip())

            if not isinstance(data, list):
                return []

            findings = []
            for item in data:
                try:
                    finding = Finding(
                        severity=Severity(item.get("severity", "medium").lower()),
                        category=category,
                        file=item.get("file", "unknown"),
                        line=item.get("line"),
                        title=item.get("title", "Untitled finding"),
                        description=item.get("description", ""),
                        suggestion=item.get("suggestion"),
                        reviewers=[category.value],
                    )
                    findings.append(finding)
                except Exception:
                    continue

            return findings

        except json.JSONDecodeError:
            return []
        except Exception:
            return []

    def _parse_consolidation_response(
        self,
        response: str,
        review_input: ReviewInput,
        original_findings: list[Finding],
    ) -> ReviewResult:
        """Parse consolidation response from LLM.

        Args:
            response: The LLM response.
            review_input: Original review input.
            original_findings: Findings before consolidation.

        Returns:
            Parsed review result.
        """
        try:
            # Extract JSON
            json_str = response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]

            data = json.loads(json_str.strip())

            summary = data.get("summary", "Code review completed.")
            findings_data = data.get("findings", [])

            findings = []
            for item in findings_data:
                try:
                    finding = Finding(
                        severity=Severity(item.get("severity", "medium").lower()),
                        category=ReviewerCategory(
                            item.get("category", "quality").lower()
                        ),
                        file=item.get("file", "unknown"),
                        line=item.get("line"),
                        title=item.get("title", "Untitled finding"),
                        description=item.get("description", ""),
                        suggestion=item.get("suggestion"),
                        reviewers=item.get("reviewers", []),
                        cross_review_notes=item.get("cross_review_notes", []),
                    )
                    findings.append(finding)
                except Exception:
                    continue

            # Use original findings if parsing failed
            if not findings and original_findings:
                findings = original_findings

            return ReviewResult(
                summary=summary,
                stats=ReviewStats.from_findings(findings, len(review_input.files)),
                findings=findings,
                input_ref=review_input.ref,
                base_ref=review_input.base,
                reviewed_files=[f.path for f in review_input.files],
            )

        except Exception:
            # Fall back to using original findings
            return ReviewResult(
                summary="Code review completed. Unable to consolidate findings automatically.",
                stats=ReviewStats.from_findings(
                    original_findings, len(review_input.files)
                ),
                findings=original_findings,
                input_ref=review_input.ref,
                base_ref=review_input.base,
                reviewed_files=[f.path for f in review_input.files],
            )

    def get_reviewer_system_prompt(self, category: ReviewerCategory) -> str:
        """Get the system prompt for a reviewer category.

        Args:
            category: The reviewer category.

        Returns:
            The system prompt for that reviewer.
        """
        return get_reviewer_prompt(category.value)

    def get_cross_review_prompt(
        self,
        other_findings: list[Finding],
        my_findings: list[Finding],
    ) -> str:
        """Get the cross-review prompt.

        Args:
            other_findings: Findings from other reviewers.
            my_findings: This reviewer's own findings.

        Returns:
            The formatted cross-review prompt.
        """
        return CROSS_REVIEW_PROMPT.format(
            findings=json.dumps([f.to_dict() for f in other_findings], indent=2),
            my_findings=json.dumps([f.to_dict() for f in my_findings], indent=2),
        )

    def get_consolidator_prompt(
        self,
        all_findings: list[Finding],
        cross_review_feedback: dict[str, Any],
    ) -> str:
        """Get the consolidator prompt.

        Args:
            all_findings: All findings from reviewers.
            cross_review_feedback: Feedback from cross-review.

        Returns:
            The formatted consolidator prompt.
        """
        return CONSOLIDATOR_PROMPT.format(
            all_findings=json.dumps([f.to_dict() for f in all_findings], indent=2),
            cross_review_feedback=json.dumps(cross_review_feedback, indent=2),
        )
