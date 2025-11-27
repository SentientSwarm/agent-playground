"""Tests for code review output formatters."""

from __future__ import annotations

import json

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewResult,
    ReviewStats,
    Severity,
)
from agent_playground.code_review.output import format_json, format_markdown


class TestFormatJson:
    """Tests for JSON output formatter."""

    def test_format_empty_result(self) -> None:
        """Test formatting an empty result."""
        result = ReviewResult(
            summary="No issues found",
            input_ref="feature",
            base_ref="main",
        )

        output = format_json(result)
        data = json.loads(output)

        assert data["summary"] == "No issues found"
        assert data["stats"]["total"] == 0
        assert len(data["findings"]) == 0

    def test_format_result_with_findings(self) -> None:
        """Test formatting a result with findings."""
        findings = [
            Finding(
                severity=Severity.HIGH,
                category=ReviewerCategory.SECURITY,
                file="auth.py",
                line=10,
                title="Security issue",
                description="Found a vulnerability",
                reviewers=["security"],
            ),
        ]

        result = ReviewResult(
            summary="Found issues",
            stats=ReviewStats.from_findings(findings, 1),
            findings=findings,
            input_ref="feature",
            base_ref="main",
            reviewed_files=["auth.py"],
        )

        output = format_json(result)
        data = json.loads(output)

        assert data["stats"]["high"] == 1
        assert len(data["findings"]) == 1
        assert data["findings"][0]["severity"] == "high"


class TestFormatMarkdown:
    """Tests for Markdown output formatter."""

    def test_format_empty_result(self) -> None:
        """Test formatting an empty result."""
        result = ReviewResult(
            summary="No issues found",
            input_ref="feature",
            base_ref="main",
        )

        output = format_markdown(result)

        assert "# Code Review Report" in output
        assert "No issues found" in output
        assert "Total Findings**: 0" in output

    def test_format_result_with_findings(self) -> None:
        """Test formatting a result with findings."""
        findings = [
            Finding(
                severity=Severity.CRITICAL,
                category=ReviewerCategory.SECURITY,
                file="auth.py",
                line=10,
                title="SQL Injection",
                description="Unsanitized input",
                suggestion="Use parameterized queries",
                reviewers=["security"],
            ),
        ]

        result = ReviewResult(
            summary="Found critical issues",
            stats=ReviewStats.from_findings(findings, 1),
            findings=findings,
            input_ref="feature",
            base_ref="main",
            reviewed_files=["auth.py"],
        )

        output = format_markdown(result)

        assert "# Code Review Report" in output
        assert "Found critical issues" in output
        assert "[CRITICAL]" in output
        assert "SQL Injection" in output
        assert "auth.py" in output
