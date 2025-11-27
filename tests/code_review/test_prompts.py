"""Tests for code review prompts."""

from __future__ import annotations

import pytest

from agent_playground.code_review.prompts import (
    format_diff_for_review,
    get_reviewer_prompt,
)


class TestGetReviewerPrompt:
    """Tests for get_reviewer_prompt function."""

    def test_get_architecture_prompt(self) -> None:
        """Test getting architecture reviewer prompt."""
        prompt = get_reviewer_prompt("architecture")
        assert "architecture" in prompt.lower()
        assert "SOLID" in prompt

    def test_get_complexity_prompt(self) -> None:
        """Test getting complexity reviewer prompt."""
        prompt = get_reviewer_prompt("complexity")
        assert "complexity" in prompt.lower()
        assert "Cyclomatic" in prompt

    def test_get_quality_prompt(self) -> None:
        """Test getting quality reviewer prompt."""
        prompt = get_reviewer_prompt("quality")
        assert "quality" in prompt.lower()
        assert "Naming" in prompt

    def test_get_security_prompt(self) -> None:
        """Test getting security reviewer prompt."""
        prompt = get_reviewer_prompt("security")
        assert "security" in prompt.lower()
        assert "OWASP" in prompt

    def test_get_operations_prompt(self) -> None:
        """Test getting operations reviewer prompt."""
        prompt = get_reviewer_prompt("operations")
        assert "operations" in prompt.lower() or "operational" in prompt.lower()
        assert "Logging" in prompt

    def test_unknown_category_raises_error(self) -> None:
        """Test that unknown category raises ValueError."""
        with pytest.raises(ValueError, match="Unknown reviewer category"):
            get_reviewer_prompt("unknown")


class TestFormatDiffForReview:
    """Tests for format_diff_for_review function."""

    def test_format_simple_diff(self) -> None:
        """Test formatting a simple diff."""
        files = [
            {
                "path": "test.py",
                "is_new": False,
                "is_deleted": False,
                "is_renamed": False,
                "hunks": [{"content": "@@ -1,3 +1,4 @@\n+new line"}],
            }
        ]

        output = format_diff_for_review(files)

        assert "## File: test.py" in output
        assert "new line" in output

    def test_format_new_file(self) -> None:
        """Test formatting a new file."""
        files = [
            {
                "path": "new_file.py",
                "is_new": True,
                "hunks": [],
            }
        ]

        output = format_diff_for_review(files)

        assert "## File: new_file.py" in output
        assert "(New file)" in output

    def test_format_deleted_file(self) -> None:
        """Test formatting a deleted file."""
        files = [
            {
                "path": "old_file.py",
                "is_deleted": True,
                "hunks": [],
            }
        ]

        output = format_diff_for_review(files)

        assert "## File: old_file.py" in output
        assert "(Deleted file)" in output

    def test_format_renamed_file(self) -> None:
        """Test formatting a renamed file."""
        files = [
            {
                "path": "new_name.py",
                "is_renamed": True,
                "old_path": "old_name.py",
                "hunks": [],
            }
        ]

        output = format_diff_for_review(files)

        assert "## File: new_name.py" in output
        assert "(Renamed from old_name.py)" in output
