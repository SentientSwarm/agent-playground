"""Code Review Multi-Agent System.

This module provides a multi-agent code review system that analyzes
code changes from multiple perspectives (architecture, complexity,
quality, security, operations) and produces severity-classified feedback.

Example:
    >>> from agent_playground.code_review import CodeReviewOrchestrator
    >>> orchestrator = CodeReviewOrchestrator()
    >>> result = await orchestrator.review("feature-branch")
    >>> print(result.summary)
"""

from __future__ import annotations

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewResult,
    Severity,
)

__all__ = [
    "Finding",
    "ReviewResult",
    "ReviewerCategory",
    "Severity",
]
