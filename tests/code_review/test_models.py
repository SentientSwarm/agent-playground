"""Tests for code review models."""

from __future__ import annotations

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewResult,
    ReviewStats,
    Severity,
)


class TestSeverity:
    """Tests for Severity enum."""

    def test_severity_values(self) -> None:
        """Test severity values."""
        assert Severity.CRITICAL.value == "critical"
        assert Severity.HIGH.value == "high"
        assert Severity.MEDIUM.value == "medium"
        assert Severity.LOW.value == "low"

    def test_severity_ordering(self) -> None:
        """Test severity ordering (critical < high < medium < low)."""
        assert Severity.CRITICAL < Severity.HIGH
        assert Severity.HIGH < Severity.MEDIUM
        assert Severity.MEDIUM < Severity.LOW


class TestReviewerCategory:
    """Tests for ReviewerCategory enum."""

    def test_category_values(self) -> None:
        """Test reviewer category values."""
        assert ReviewerCategory.ARCHITECTURE.value == "architecture"
        assert ReviewerCategory.COMPLEXITY.value == "complexity"
        assert ReviewerCategory.QUALITY.value == "quality"
        assert ReviewerCategory.SECURITY.value == "security"
        assert ReviewerCategory.OPERATIONS.value == "operations"


class TestFinding:
    """Tests for Finding model."""

    def test_finding_creation(self) -> None:
        """Test creating a finding."""
        finding = Finding(
            severity=Severity.HIGH,
            category=ReviewerCategory.SECURITY,
            file="auth.py",
            line=42,
            title="SQL Injection",
            description="Unsanitized user input in SQL query",
            suggestion="Use parameterized queries",
            reviewers=["security"],
        )

        assert finding.severity == Severity.HIGH
        assert finding.category == ReviewerCategory.SECURITY
        assert finding.file == "auth.py"
        assert finding.line == 42
        assert finding.title == "SQL Injection"

    def test_finding_to_dict(self) -> None:
        """Test converting finding to dictionary."""
        finding = Finding(
            severity=Severity.MEDIUM,
            category=ReviewerCategory.QUALITY,
            file="utils.py",
            title="Missing docstring",
            description="Function lacks documentation",
        )

        d = finding.to_dict()
        assert d["severity"] == "medium"
        assert d["category"] == "quality"
        assert d["file"] == "utils.py"


class TestReviewStats:
    """Tests for ReviewStats model."""

    def test_stats_from_findings(self) -> None:
        """Test creating stats from findings."""
        findings = [
            Finding(
                severity=Severity.CRITICAL,
                category=ReviewerCategory.SECURITY,
                file="a.py",
                title="Issue 1",
                description="Desc",
            ),
            Finding(
                severity=Severity.HIGH,
                category=ReviewerCategory.QUALITY,
                file="b.py",
                title="Issue 2",
                description="Desc",
            ),
            Finding(
                severity=Severity.MEDIUM,
                category=ReviewerCategory.COMPLEXITY,
                file="c.py",
                title="Issue 3",
                description="Desc",
            ),
            Finding(
                severity=Severity.LOW,
                category=ReviewerCategory.ARCHITECTURE,
                file="d.py",
                title="Issue 4",
                description="Desc",
            ),
        ]

        stats = ReviewStats.from_findings(findings, files_count=4)

        assert stats.critical == 1
        assert stats.high == 1
        assert stats.medium == 1
        assert stats.low == 1
        assert stats.total == 4
        assert stats.files_reviewed == 4


class TestReviewResult:
    """Tests for ReviewResult model."""

    def test_review_result_creation(self) -> None:
        """Test creating a review result."""
        result = ReviewResult(
            summary="Review completed",
            input_ref="feature-branch",
            base_ref="main",
            reviewed_files=["a.py", "b.py"],
        )

        assert result.summary == "Review completed"
        assert result.input_ref == "feature-branch"
        assert len(result.findings) == 0

    def test_get_findings_by_severity(self) -> None:
        """Test filtering findings by severity."""
        findings = [
            Finding(
                severity=Severity.HIGH,
                category=ReviewerCategory.SECURITY,
                file="a.py",
                title="Issue 1",
                description="Desc",
            ),
            Finding(
                severity=Severity.HIGH,
                category=ReviewerCategory.QUALITY,
                file="b.py",
                title="Issue 2",
                description="Desc",
            ),
            Finding(
                severity=Severity.LOW,
                category=ReviewerCategory.COMPLEXITY,
                file="c.py",
                title="Issue 3",
                description="Desc",
            ),
        ]

        result = ReviewResult(
            summary="Test",
            input_ref="test",
            base_ref="main",
            findings=findings,
        )

        high_findings = result.get_findings_by_severity(Severity.HIGH)
        assert len(high_findings) == 2

    def test_get_findings_by_category(self) -> None:
        """Test filtering findings by category."""
        findings = [
            Finding(
                severity=Severity.HIGH,
                category=ReviewerCategory.SECURITY,
                file="a.py",
                title="Issue 1",
                description="Desc",
            ),
            Finding(
                severity=Severity.MEDIUM,
                category=ReviewerCategory.SECURITY,
                file="b.py",
                title="Issue 2",
                description="Desc",
            ),
        ]

        result = ReviewResult(
            summary="Test",
            input_ref="test",
            base_ref="main",
            findings=findings,
        )

        security_findings = result.get_findings_by_category(ReviewerCategory.SECURITY)
        assert len(security_findings) == 2
