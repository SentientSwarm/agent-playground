"""BeeAI code review workflow implementation.

This module implements the multi-agent code review system using BeeAI's
ChatModel for direct LLM calls with parallel execution via asyncio.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewInput,
    ReviewResult,
    ReviewStats,
    Severity,
)
from agent_playground.code_review.prompts import get_reviewer_prompt

# Check if dependencies are available
try:
    from langchain_core.messages import HumanMessage, SystemMessage

    BEEAI_AVAILABLE = True
except ImportError:
    BEEAI_AVAILABLE = False


def _parse_findings_from_response(
    response: str,
    category: ReviewerCategory,
) -> list[Finding]:
    """Parse findings from LLM response.

    Args:
        response: Raw LLM response text.
        category: The reviewer category.

    Returns:
        List of Finding objects.
    """
    findings: list[Finding] = []

    # Try to extract JSON from the response
    try:
        json_str = response
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0]

        data = json.loads(json_str.strip())

        if isinstance(data, list):
            for item in data:
                try:
                    finding = Finding(
                        severity=Severity(item.get("severity", "medium").lower()),
                        category=category,
                        file=item.get("file", "unknown"),
                        line=item.get("line"),
                        title=item.get("title", "Finding"),
                        description=item.get("description", ""),
                        suggestion=item.get("suggestion"),
                        reviewers=[category.value],
                    )
                    findings.append(finding)
                except Exception:
                    continue
    except json.JSONDecodeError:
        # If JSON parsing fails, try to extract structured findings from text
        findings = _parse_text_findings(response, category)

    return findings


def _parse_text_findings(response: str, category: ReviewerCategory) -> list[Finding]:
    """Parse findings from unstructured text response.

    Args:
        response: Raw text response.
        category: The reviewer category.

    Returns:
        List of Finding objects.
    """
    findings: list[Finding] = []
    lines = response.split("\n")
    current_finding: dict[str, Any] = {}

    for line in lines:
        line_lower = line.lower()

        for sev in ["critical", "high", "medium", "low"]:
            if sev in line_lower and (":" in line or "-" in line or "]" in line):
                if current_finding.get("title"):
                    try:
                        findings.append(
                            Finding(
                                severity=Severity(
                                    current_finding.get("severity", "medium")
                                ),
                                category=category,
                                file=current_finding.get("file", "unknown"),
                                line=current_finding.get("line"),
                                title=current_finding.get("title", ""),
                                description=current_finding.get("description", ""),
                                suggestion=current_finding.get("suggestion"),
                                reviewers=[category.value],
                            )
                        )
                    except Exception:
                        pass

                current_finding = {"severity": sev}
                parts = line.split(":", 1)
                if len(parts) > 1:
                    current_finding["title"] = parts[1].strip()[:100]
                break

        if current_finding and not line.startswith("#"):
            if "description" not in current_finding:
                current_finding["description"] = line.strip()
            else:
                current_finding["description"] += " " + line.strip()

    if current_finding.get("title"):
        try:
            findings.append(
                Finding(
                    severity=Severity(current_finding.get("severity", "medium")),
                    category=category,
                    file=current_finding.get("file", "unknown"),
                    line=current_finding.get("line"),
                    title=current_finding.get("title", ""),
                    description=current_finding.get("description", "")[:500],
                    suggestion=current_finding.get("suggestion"),
                    reviewers=[category.value],
                )
            )
        except Exception:
            pass

    return findings


async def _run_single_reviewer(
    llm: Any,
    category: ReviewerCategory,
    diff_content: str,
) -> list[Finding]:
    """Run a single reviewer agent.

    Args:
        llm: The LLM to use.
        category: The reviewer category.
        diff_content: The diff content to review.

    Returns:
        List of findings from this reviewer.
    """
    system_prompt = get_reviewer_prompt(category.value)
    user_message = f"Please review the following code changes:\n\n{diff_content}"

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]

    try:
        response = await llm.ainvoke(messages)
        response_text = response.content
        return _parse_findings_from_response(response_text, category)
    except Exception as e:
        # Log error but don't fail the whole review
        print(f"Reviewer {category.value} failed: {e}")
        return []


async def _run_consolidation(
    llm: Any,
    all_findings: list[Finding],
) -> tuple[str, list[Finding]]:
    """Run the consolidation step.

    Args:
        llm: The LLM to use.
        all_findings: All findings from reviewers.

    Returns:
        Tuple of (summary, consolidated_findings).
    """
    if not all_findings:
        return "No issues found in the code review.", []

    findings_json = json.dumps([f.to_dict() for f in all_findings], indent=2)

    system_prompt = """You are a senior technical lead who consolidates code review findings.
Your task is to:
1. Remove duplicate findings that identify the same issue
2. Rank findings by severity (critical > high > medium > low)
3. Generate a concise executive summary

Output format:
```json
{
  "summary": "Brief executive summary of the review",
  "findings": [
    {
      "severity": "high",
      "category": "security",
      "file": "path/to/file.py",
      "line": 42,
      "title": "Issue title",
      "description": "Detailed description",
      "suggestion": "How to fix it",
      "reviewers": ["security"]
    }
  ]
}
```"""

    user_message = f"Consolidate the following findings:\n\n{findings_json}"

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]

    try:
        response = await llm.ainvoke(messages)
        response_text = response.content

        # Parse consolidated response
        json_str = response_text
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0]

        data = json.loads(json_str.strip())
        summary = data.get("summary", "Code review completed.")

        consolidated = []
        for item in data.get("findings", []):
            try:
                category_str = item.get("category", "quality").lower()
                finding = Finding(
                    severity=Severity(item.get("severity", "medium").lower()),
                    category=ReviewerCategory(category_str),
                    file=item.get("file", "unknown"),
                    line=item.get("line"),
                    title=item.get("title", "Finding"),
                    description=item.get("description", ""),
                    suggestion=item.get("suggestion"),
                    reviewers=item.get("reviewers", [category_str]),
                )
                consolidated.append(finding)
            except Exception:
                continue

        return summary, consolidated if consolidated else all_findings

    except Exception:
        # Fall back to original findings
        return (
            _generate_summary(all_findings, ReviewStats.from_findings(all_findings, 0)),
            all_findings,
        )


def _generate_summary(findings: list[Finding], stats: ReviewStats) -> str:
    """Generate a human-readable summary of the review."""
    if not findings:
        return "No issues found in the code review."

    parts = [f"Code review identified {stats.total} findings"]

    severity_parts = []
    if stats.critical > 0:
        severity_parts.append(f"{stats.critical} critical")
    if stats.high > 0:
        severity_parts.append(f"{stats.high} high")
    if stats.medium > 0:
        severity_parts.append(f"{stats.medium} medium")
    if stats.low > 0:
        severity_parts.append(f"{stats.low} low")

    if severity_parts:
        parts.append(f"({', '.join(severity_parts)} severity)")

    categories = set(f.category.value for f in findings)
    if categories:
        parts.append(f"across {', '.join(sorted(categories))} areas.")

    return " ".join(parts)


async def run_code_review(
    llm: Any,
    review_input: ReviewInput,
    reviewers: list[ReviewerCategory] | None = None,
    quick_mode: bool = False,
) -> ReviewResult:
    """Run the code review using BeeAI with parallel reviewer execution.

    Args:
        llm: The LLM to use for reviews.
        review_input: The review input with diff content.
        reviewers: Specific reviewers to use.
        quick_mode: If True, skip cross-review.

    Returns:
        ReviewResult with all findings.
    """
    if not BEEAI_AVAILABLE:
        raise ImportError("BeeAI is not installed. Install with: uv sync --extra beeai")

    # Default reviewers
    if reviewers is None:
        if quick_mode:
            reviewers = [ReviewerCategory.SECURITY, ReviewerCategory.QUALITY]
        else:
            reviewers = list(ReviewerCategory)

    # Format diff content
    diff_parts = []
    for file_diff in review_input.files:
        diff_parts.append(f"## File: {file_diff.path}")
        for hunk in file_diff.hunks:
            diff_parts.append(hunk.content)
    diff_content = "\n".join(diff_parts)

    # Run all reviewers in parallel
    tasks = [
        _run_single_reviewer(llm, category, diff_content) for category in reviewers
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Collect all findings
    all_findings: list[Finding] = []
    for result in results:
        if isinstance(result, list):
            all_findings.extend(result)

    # Run consolidation (unless quick mode with few findings)
    if not quick_mode or len(all_findings) > 10:
        summary, all_findings = await _run_consolidation(llm, all_findings)
    else:
        summary = _generate_summary(
            all_findings,
            ReviewStats.from_findings(all_findings, len(review_input.files)),
        )

    # Sort by severity
    severity_order = {
        Severity.CRITICAL: 0,
        Severity.HIGH: 1,
        Severity.MEDIUM: 2,
        Severity.LOW: 3,
    }
    all_findings.sort(key=lambda f: severity_order.get(f.severity, 4))

    return ReviewResult(
        summary=summary,
        stats=ReviewStats.from_findings(all_findings, len(review_input.files)),
        findings=all_findings,
        input_ref=review_input.ref,
        base_ref=review_input.base,
        reviewed_files=[f.path for f in review_input.files],
    )
