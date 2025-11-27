"""Data models for code review system."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Severity(str, Enum):
    """Severity levels for review findings."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    def __lt__(self, other: object) -> bool:
        """Compare severities for sorting (critical < high < medium < low)."""
        if not isinstance(other, Severity):
            return NotImplemented
        order = [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW]
        return order.index(self) < order.index(other)


class ReviewerCategory(str, Enum):
    """Categories of specialty reviewers."""

    ARCHITECTURE = "architecture"
    COMPLEXITY = "complexity"
    QUALITY = "quality"
    SECURITY = "security"
    OPERATIONS = "operations"


class Finding(BaseModel):
    """A single review finding."""

    severity: Severity = Field(description="Severity level of the finding")
    category: ReviewerCategory = Field(
        description="Category of the reviewer that found this"
    )
    file: str = Field(description="File path where the issue was found")
    line: int | None = Field(default=None, description="Line number if applicable")
    title: str = Field(description="Brief title of the finding")
    description: str = Field(description="Detailed description of the issue")
    suggestion: str | None = Field(
        default=None, description="Suggested fix or improvement"
    )
    reviewers: list[str] = Field(
        default_factory=list, description="Reviewers who identified this issue"
    )
    cross_review_notes: list[str] = Field(
        default_factory=list, description="Notes from cross-review"
    )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "severity": self.severity.value,
            "category": self.category.value,
            "file": self.file,
            "line": self.line,
            "title": self.title,
            "description": self.description,
            "suggestion": self.suggestion,
            "reviewers": self.reviewers,
            "cross_review_notes": self.cross_review_notes,
        }


class ReviewStats(BaseModel):
    """Statistics about a review."""

    critical: int = Field(default=0, description="Number of critical findings")
    high: int = Field(default=0, description="Number of high severity findings")
    medium: int = Field(default=0, description="Number of medium severity findings")
    low: int = Field(default=0, description="Number of low severity findings")
    total: int = Field(default=0, description="Total number of findings")
    files_reviewed: int = Field(default=0, description="Number of files reviewed")

    @classmethod
    def from_findings(
        cls, findings: list[Finding], files_count: int = 0
    ) -> ReviewStats:
        """Create stats from a list of findings."""
        stats = cls(files_reviewed=files_count)
        for finding in findings:
            if finding.severity == Severity.CRITICAL:
                stats.critical += 1
            elif finding.severity == Severity.HIGH:
                stats.high += 1
            elif finding.severity == Severity.MEDIUM:
                stats.medium += 1
            elif finding.severity == Severity.LOW:
                stats.low += 1
            stats.total += 1
        return stats

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary."""
        return {
            "critical": self.critical,
            "high": self.high,
            "medium": self.medium,
            "low": self.low,
            "total": self.total,
            "files_reviewed": self.files_reviewed,
        }


class ReviewResult(BaseModel):
    """Complete result of a code review."""

    summary: str = Field(description="Executive summary of the review")
    stats: ReviewStats = Field(
        default_factory=ReviewStats, description="Review statistics"
    )
    findings: list[Finding] = Field(
        default_factory=list, description="List of findings"
    )
    input_ref: str = Field(
        description="The input reference (PR/branch/commit) that was reviewed"
    )
    base_ref: str = Field(description="The base reference used for comparison")
    reviewed_files: list[str] = Field(
        default_factory=list, description="List of files that were reviewed"
    )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "summary": self.summary,
            "stats": self.stats.to_dict(),
            "findings": [f.to_dict() for f in self.findings],
            "input_ref": self.input_ref,
            "base_ref": self.base_ref,
            "reviewed_files": self.reviewed_files,
        }

    def get_findings_by_severity(self, severity: Severity) -> list[Finding]:
        """Get findings filtered by severity."""
        return [f for f in self.findings if f.severity == severity]

    def get_findings_by_category(self, category: ReviewerCategory) -> list[Finding]:
        """Get findings filtered by category."""
        return [f for f in self.findings if f.category == category]

    def get_findings_by_file(self, file_path: str) -> list[Finding]:
        """Get findings filtered by file path."""
        return [f for f in self.findings if f.file == file_path]


class DiffHunk(BaseModel):
    """A single diff hunk with context."""

    file_path: str = Field(description="Path to the file")
    old_start: int = Field(description="Starting line in old file")
    old_count: int = Field(description="Number of lines in old file")
    new_start: int = Field(description="Starting line in new file")
    new_count: int = Field(description="Number of lines in new file")
    content: str = Field(description="The diff content")
    is_new_file: bool = Field(default=False, description="Whether this is a new file")
    is_deleted: bool = Field(default=False, description="Whether this file was deleted")
    is_renamed: bool = Field(default=False, description="Whether this file was renamed")
    old_path: str | None = Field(default=None, description="Original path if renamed")


class FileDiff(BaseModel):
    """Diff information for a single file."""

    path: str = Field(description="File path")
    hunks: list[DiffHunk] = Field(default_factory=list, description="Diff hunks")
    additions: int = Field(default=0, description="Number of added lines")
    deletions: int = Field(default=0, description="Number of deleted lines")
    is_new: bool = Field(default=False, description="Whether file is new")
    is_deleted: bool = Field(default=False, description="Whether file was deleted")
    is_renamed: bool = Field(default=False, description="Whether file was renamed")
    old_path: str | None = Field(default=None, description="Original path if renamed")
    content: str | None = Field(
        default=None, description="Full file content if available"
    )


class ReviewInput(BaseModel):
    """Input for a code review."""

    ref: str = Field(description="The reference being reviewed (PR/branch/commit)")
    base: str = Field(description="The base reference for comparison")
    ref_name: str | None = Field(
        default=None,
        description="Human-readable name for ref (branch name, PR title, or short hash)",
    )
    base_name: str | None = Field(
        default=None,
        description="Human-readable name for base (e.g., 'main', 'master')",
    )
    files: list[FileDiff] = Field(default_factory=list, description="Files to review")
    repository_path: str = Field(description="Path to the repository")
