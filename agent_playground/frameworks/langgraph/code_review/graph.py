"""LangGraph code review graph implementation.

This module implements the multi-agent code review system using LangGraph's
native graph-based orchestration with parallel execution.
"""

from __future__ import annotations

import json
import operator
from typing import Annotated, Any, TypedDict

from agent_playground.code_review.models import (
    Finding,
    ReviewerCategory,
    ReviewInput,
    ReviewResult,
    ReviewStats,
    Severity,
)
from agent_playground.code_review.prompts import get_reviewer_prompt

# Check if LangGraph is available
try:
    from langchain_core.messages import HumanMessage, SystemMessage
    from langgraph.graph import END, START, StateGraph

    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False


class ReviewerOutput(TypedDict):
    """Output from a single reviewer."""

    category: str
    findings: list[dict[str, Any]]
    raw_response: str


class CodeReviewState(TypedDict):
    """State for the code review graph.

    Attributes:
        diff_content: The diff content to review.
        review_input: The full review input with file details.
        reviewer_outputs: Accumulated outputs from all reviewers.
        cross_review_feedback: Feedback from cross-review phase.
        consolidated_findings: Final consolidated findings.
        summary: Final review summary.
        quick_mode: Whether to skip cross-review.
    """

    diff_content: str
    review_input: ReviewInput
    reviewer_outputs: Annotated[list[ReviewerOutput], operator.add]
    cross_review_feedback: dict[str, Any]
    consolidated_findings: list[Finding]
    summary: str
    quick_mode: bool


def create_reviewer_node(
    category: ReviewerCategory,
    llm: Any,
) -> Any:
    """Create a reviewer node function for the given category.

    Args:
        category: The reviewer category.
        llm: The LLM to use for reviews.

    Returns:
        A node function for the StateGraph.
    """

    async def reviewer_node(state: CodeReviewState) -> dict[str, Any]:
        """Run the reviewer and return findings."""
        system_prompt = get_reviewer_prompt(category.value)
        user_message = (
            f"Please review the following code changes:\n\n{state['diff_content']}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message),
        ]

        response = await llm.ainvoke(messages)
        response_text = response.content

        # Parse findings from LLM response
        findings = _parse_findings_from_response(response_text, category)

        return {
            "reviewer_outputs": [
                {
                    "category": category.value,
                    "findings": [f.model_dump() for f in findings],
                    "raw_response": response_text,
                }
            ]
        }

    return reviewer_node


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
        # Look for JSON array in the response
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

    # Look for severity markers in the text
    lines = response.split("\n")
    current_finding: dict[str, Any] = {}

    for line in lines:
        line_lower = line.lower()

        # Detect severity
        for sev in ["critical", "high", "medium", "low"]:
            if sev in line_lower and (":" in line or "-" in line or "]" in line):
                # Save previous finding if exists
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

                # Start new finding
                current_finding = {"severity": sev}

                # Try to extract title from the line
                parts = line.split(":", 1)
                if len(parts) > 1:
                    current_finding["title"] = parts[1].strip()[:100]
                break

        # Accumulate description
        if current_finding and not line.startswith("#"):
            if "description" not in current_finding:
                current_finding["description"] = line.strip()
            else:
                current_finding["description"] += " " + line.strip()

    # Don't forget the last finding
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


async def cross_review_node(state: CodeReviewState) -> dict[str, Any]:
    """Cross-review phase where reviewers critique each other's findings.

    This node is skipped in quick mode.
    """
    if state.get("quick_mode", False):
        return {"cross_review_feedback": {}}

    # Collect all findings for cross-review
    all_findings: list[Finding] = []
    for output in state["reviewer_outputs"]:
        for finding_dict in output["findings"]:
            try:
                finding = Finding(**finding_dict)
                all_findings.append(finding)
            except Exception:
                continue

    # For now, return empty feedback (could be enhanced with actual cross-review)
    return {"cross_review_feedback": {"total_findings": len(all_findings)}}


async def consolidation_node(state: CodeReviewState) -> dict[str, Any]:
    """Consolidate all findings into the final review result."""
    all_findings: list[Finding] = []

    # Collect findings from all reviewers
    for output in state["reviewer_outputs"]:
        for finding_dict in output["findings"]:
            try:
                # Reconstruct Finding with proper types
                finding = Finding(
                    severity=Severity(finding_dict.get("severity", "medium")),
                    category=ReviewerCategory(finding_dict.get("category", "quality")),
                    file=finding_dict.get("file", "unknown"),
                    line=finding_dict.get("line"),
                    title=finding_dict.get("title", ""),
                    description=finding_dict.get("description", ""),
                    suggestion=finding_dict.get("suggestion"),
                    reviewers=finding_dict.get("reviewers", []),
                    cross_review_notes=finding_dict.get("cross_review_notes", []),
                )
                all_findings.append(finding)
            except Exception:
                continue

    # Sort by severity (critical first)
    severity_order = {
        Severity.CRITICAL: 0,
        Severity.HIGH: 1,
        Severity.MEDIUM: 2,
        Severity.LOW: 3,
    }
    all_findings.sort(key=lambda f: severity_order.get(f.severity, 4))

    # Generate summary
    stats = ReviewStats.from_findings(all_findings, len(state["review_input"].files))
    summary = _generate_summary(all_findings, stats)

    return {
        "consolidated_findings": all_findings,
        "summary": summary,
    }


def _generate_summary(findings: list[Finding], stats: ReviewStats) -> str:
    """Generate a human-readable summary of the review.

    Args:
        findings: List of all findings.
        stats: Review statistics.

    Returns:
        Summary string.
    """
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

    # Group by category
    categories = set(f.category.value for f in findings)
    if categories:
        parts.append(f"across {', '.join(sorted(categories))} areas.")

    return " ".join(parts)


def create_code_review_graph(
    llm: Any,
    reviewers: list[ReviewerCategory] | None = None,
    quick_mode: bool = False,
) -> Any:
    """Create the LangGraph code review graph.

    Args:
        llm: The LLM to use for reviews (ChatAnthropic or similar).
        reviewers: Specific reviewers to use. Defaults to all.
        quick_mode: If True, skip cross-review phase.

    Returns:
        Compiled LangGraph.
    """
    if not LANGGRAPH_AVAILABLE:
        raise ImportError(
            "LangGraph is not installed. Install with: uv sync --extra langgraph"
        )

    # Default to all reviewers
    if reviewers is None:
        reviewers = list(ReviewerCategory)

    # Build the graph
    builder = StateGraph(CodeReviewState)

    # Add reviewer nodes
    reviewer_node_names = []
    for category in reviewers:
        node_name = f"reviewer_{category.value}"
        reviewer_node_names.append(node_name)
        builder.add_node(node_name, create_reviewer_node(category, llm))

    # Add cross-review and consolidation nodes
    builder.add_node("cross_review", cross_review_node)
    builder.add_node("consolidate", consolidation_node)

    # Connect START to all reviewers in parallel
    for node_name in reviewer_node_names:
        builder.add_edge(START, node_name)

    # Connect all reviewers to cross-review
    for node_name in reviewer_node_names:
        builder.add_edge(node_name, "cross_review")

    # Connect cross-review to consolidation
    builder.add_edge("cross_review", "consolidate")

    # Connect consolidation to END
    builder.add_edge("consolidate", END)

    return builder.compile()


async def run_code_review(
    graph: Any,
    review_input: ReviewInput,
    quick_mode: bool = False,
) -> ReviewResult:
    """Run the code review graph.

    Args:
        graph: The compiled LangGraph.
        review_input: The review input with diff content.
        quick_mode: If True, skip cross-review.

    Returns:
        ReviewResult with all findings.
    """
    # Format diff content for review
    diff_parts = []
    for file_diff in review_input.files:
        diff_parts.append(f"## File: {file_diff.path}")
        for hunk in file_diff.hunks:
            diff_parts.append(hunk.content)
    diff_content = "\n".join(diff_parts)

    # Initial state
    initial_state: CodeReviewState = {
        "diff_content": diff_content,
        "review_input": review_input,
        "reviewer_outputs": [],
        "cross_review_feedback": {},
        "consolidated_findings": [],
        "summary": "",
        "quick_mode": quick_mode,
    }

    # Run the graph
    result = await graph.ainvoke(initial_state)

    # Build ReviewResult
    return ReviewResult(
        summary=result["summary"],
        stats=ReviewStats.from_findings(
            result["consolidated_findings"],
            len(review_input.files),
        ),
        findings=result["consolidated_findings"],
        input_ref=review_input.ref,
        base_ref=review_input.base,
        reviewed_files=[f.path for f in review_input.files],
    )
