"""Output formatters for code review results."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agent_playground.code_review.models import ReviewResult, Severity


def format_json(result: ReviewResult) -> str:
    """Format review result as JSON.

    Args:
        result: The review result to format.

    Returns:
        JSON string representation.
    """
    return json.dumps(result.to_dict(), indent=2)


def format_markdown(result: ReviewResult) -> str:
    """Format review result as Markdown.

    Args:
        result: The review result to format.

    Returns:
        Markdown string representation.
    """
    lines = []

    # Header
    lines.append("# Code Review Report")
    lines.append("")

    # Summary
    lines.append("## Summary")
    lines.append("")
    lines.append(result.summary)
    lines.append("")

    # Statistics
    lines.append("## Statistics")
    lines.append("")
    lines.append(f"- **Files Reviewed**: {result.stats.files_reviewed}")
    lines.append(f"- **Total Findings**: {result.stats.total}")
    lines.append(f"  - Critical: {result.stats.critical}")
    lines.append(f"  - High: {result.stats.high}")
    lines.append(f"  - Medium: {result.stats.medium}")
    lines.append(f"  - Low: {result.stats.low}")
    lines.append("")

    # Findings by file
    if result.findings:
        lines.append("## Findings")
        lines.append("")

        # Group by file - findings_by_file uses object type to work with mypy
        findings_by_file: dict[str, list[object]] = {}
        for finding in result.findings:
            if finding.file not in findings_by_file:
                findings_by_file[finding.file] = []
            findings_by_file[finding.file].append(finding)

        for file_path, file_findings in sorted(findings_by_file.items()):
            lines.append(f"### {file_path}")
            lines.append("")

            # Sort by severity - use getattr for type safety
            sorted_findings = sorted(
                file_findings,
                key=lambda f: getattr(f, "severity", ""),
            )

            for finding in sorted_findings:  # type: ignore[assignment]
                severity = getattr(finding, "severity", "low")
                title = getattr(finding, "title", "")
                severity_badge = _get_severity_badge(severity)  # type: ignore[arg-type]
                lines.append(f"#### {severity_badge} {title}")
                lines.append("")

                line_num = getattr(finding, "line", None)
                if line_num:
                    lines.append(f"**Line {line_num}**")
                    lines.append("")

                description = getattr(finding, "description", "")
                lines.append(description)
                lines.append("")

                suggestion = getattr(finding, "suggestion", None)
                if suggestion:
                    lines.append("**Suggestion:**")
                    lines.append(suggestion)
                    lines.append("")

                reviewers = getattr(finding, "reviewers", None)
                if reviewers:
                    reviewers_str = ", ".join(reviewers)
                    lines.append(f"*Identified by: {reviewers_str}*")
                    lines.append("")

                cross_review_notes = getattr(finding, "cross_review_notes", None)
                if cross_review_notes:
                    lines.append("<details>")
                    lines.append("<summary>Cross-review notes</summary>")
                    lines.append("")
                    for note in cross_review_notes:
                        lines.append(f"- {note}")
                    lines.append("")
                    lines.append("</details>")
                    lines.append("")

    else:
        lines.append("## Findings")
        lines.append("")
        lines.append("No issues found.")
        lines.append("")

    # Reviewed files list
    if result.reviewed_files:
        lines.append("## Reviewed Files")
        lines.append("")
        for file_path in sorted(result.reviewed_files):
            lines.append(f"- `{file_path}`")
        lines.append("")

    # Footer
    lines.append("---")
    lines.append(f"*Reviewed: {result.input_ref} against {result.base_ref}*")

    return "\n".join(lines)


def _get_severity_badge(severity: Severity) -> str:
    """Get a badge/emoji for a severity level.

    Args:
        severity: The severity level.

    Returns:
        A badge string for the severity.
    """
    from agent_playground.code_review.models import Severity

    badges = {
        Severity.CRITICAL: "[CRITICAL]",
        Severity.HIGH: "[HIGH]",
        Severity.MEDIUM: "[MEDIUM]",
        Severity.LOW: "[LOW]",
    }
    return badges.get(severity, "[UNKNOWN]")


def format_rich(result: ReviewResult) -> None:
    """Print review result using Rich formatting.

    Args:
        result: The review result to format.
    """
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table

    console = Console()

    # Header
    console.print()
    console.print(Panel.fit("[bold]Code Review Report[/bold]", style="blue"))
    console.print()

    # Summary
    console.print("[bold]Summary[/bold]")
    console.print(result.summary)
    console.print()

    # Statistics table
    stats_table = Table(title="Review Statistics", show_header=True)
    stats_table.add_column("Metric", style="cyan")
    stats_table.add_column("Count", justify="right")
    stats_table.add_row("Files Reviewed", str(result.stats.files_reviewed))
    stats_table.add_row("Critical", f"[red]{result.stats.critical}[/red]")
    stats_table.add_row("High", f"[yellow]{result.stats.high}[/yellow]")
    stats_table.add_row("Medium", f"[blue]{result.stats.medium}[/blue]")
    stats_table.add_row("Low", f"[dim]{result.stats.low}[/dim]")
    stats_table.add_row("[bold]Total[/bold]", f"[bold]{result.stats.total}[/bold]")
    console.print(stats_table)
    console.print()

    if not result.findings:
        console.print("[green]No issues found.[/green]")
        return

    # Findings
    console.print("[bold]Findings[/bold]")
    console.print()

    for finding in sorted(result.findings, key=lambda f: (f.file, f.severity)):
        severity_style = _get_severity_style(finding.severity)
        console.print(
            f"[{severity_style}][{finding.severity.value.upper()}][/{severity_style}] "
            f"[bold]{finding.title}[/bold]"
        )
        console.print(f"  [dim]{finding.file}:{finding.line or ''}[/dim]")
        console.print(f"  {finding.description}")
        if finding.suggestion:
            console.print(f"  [green]Suggestion:[/green] {finding.suggestion}")
        console.print()


def _get_severity_style(severity: Severity) -> str:
    """Get Rich style for a severity level."""
    from agent_playground.code_review.models import Severity

    styles = {
        Severity.CRITICAL: "bold red",
        Severity.HIGH: "yellow",
        Severity.MEDIUM: "blue",
        Severity.LOW: "dim",
    }
    return styles.get(severity, "white")
