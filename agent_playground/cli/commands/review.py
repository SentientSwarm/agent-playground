"""Review command - run multi-agent code review."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated

import typer
from typer import Argument, Option

from agent_playground.cli.config import validate_framework
from agent_playground.cli.output import (
    print_error,
    print_info,
    print_json,
    print_warning,
)


def review_command(
    input_ref: Annotated[
        str,
        Argument(help="PR URL, branch name, or commit hash to review."),
    ],
    framework: Annotated[
        str,
        Option("--framework", "-f", help="Agent framework to use for review."),
    ] = "beeai",
    base: Annotated[
        str | None,
        Option(
            "--base",
            "-b",
            help="Base reference for comparison (auto-detected if not specified).",
        ),
    ] = None,
    reviewers: Annotated[
        str | None,
        Option(
            "--reviewers",
            "-r",
            help="Comma-separated list of reviewers: architecture,complexity,quality,security,operations",
        ),
    ] = None,
    output_format: Annotated[
        str,
        Option("--format", help="Output format: rich, json, or markdown."),
    ] = "rich",
    output_file: Annotated[
        str | None,
        Option("--output", "-o", help="Write output to file instead of stdout."),
    ] = None,
    quick: Annotated[
        bool,
        Option("--quick", "-q", help="Quick mode: fewer reviewers, no cross-review."),
    ] = False,
    repo_path: Annotated[
        str | None,
        Option(
            "--repo", help="Path to git repository (defaults to current directory)."
        ),
    ] = None,
    api_key: Annotated[
        str | None,
        Option(
            "--api-key",
            envvar="ANTHROPIC_API_KEY",
            help="Anthropic API key for Claude. Uses ANTHROPIC_API_KEY env var if not provided.",
        ),
    ] = None,
    model: Annotated[
        str,
        Option(
            "--model",
            "-m",
            help="Claude model to use for review.",
        ),
    ] = "claude-sonnet-4-5-20250929",
    mock: Annotated[
        bool,
        Option(
            "--mock",
            help="Use mock review instead of real LLM (for testing).",
        ),
    ] = False,
    github_token: Annotated[
        str | None,
        Option(
            "--github-token",
            envvar="GITHUB_TOKEN",
            help="GitHub token for accessing remote repos and PRs. Uses GITHUB_TOKEN env var if not provided.",
        ),
    ] = None,
) -> None:
    """Run a multi-agent code review on the specified input.

    The review analyzes code changes from multiple perspectives:
    - Architecture: design patterns, SOLID principles, coupling
    - Complexity: cyclomatic complexity, cognitive load, maintainability
    - Quality: naming, documentation, code style, error handling
    - Security: OWASP Top 10, secrets, injection, auth issues
    - Operations: logging, monitoring, error recovery, deployment

    Requires ANTHROPIC_API_KEY environment variable or --api-key flag.

    Examples:
        agent review feature-branch
        agent review main..feature-branch --format json
        agent review abc123 --reviewers security,quality --quick
        agent review feature-branch --model claude-sonnet-4-5-20250929
    """
    import asyncio

    from agent_playground.code_review.git_adapter import GitAdapter, GitAdapterError
    from agent_playground.code_review.models import ReviewerCategory
    from agent_playground.code_review.orchestrator import (
        create_claude_orchestrator,
        create_mock_review,
    )
    from agent_playground.code_review.output import (
        format_json,
        format_markdown,
        format_rich,
    )

    # Validate framework (for future framework-specific implementations)
    try:
        validate_framework(framework)
    except ValueError as e:
        print_error(str(e))
        raise typer.Exit(1) from None
    except ImportError as e:
        print_error(str(e))
        raise typer.Exit(1) from None

    # Parse reviewers
    reviewer_categories: list[ReviewerCategory] | None = None
    if reviewers:
        try:
            reviewer_categories = [
                ReviewerCategory(r.strip().lower()) for r in reviewers.split(",")
            ]
        except ValueError as e:
            print_error(f"Invalid reviewer: {e}")
            valid = ", ".join(c.value for c in ReviewerCategory)
            print_error(f"Valid reviewers: {valid}")
            raise typer.Exit(1) from None

    # Check for API key
    effective_api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    use_mock = mock or not effective_api_key

    if use_mock and not mock:
        print_warning(
            "No API key found. Using mock review. "
            "Set ANTHROPIC_API_KEY or use --api-key for real reviews."
        )

    # Initialize git adapter
    try:
        git = GitAdapter(repo_path, github_token=github_token)
        review_input = git.prepare_review_input(input_ref, base)
    except GitAdapterError as e:
        print_error(f"Git error: {e}")
        raise typer.Exit(1) from None

    # Show progress - use human-readable names when available
    ref_display = review_input.ref_name or input_ref
    base_display = review_input.base_name or review_input.base[:7]
    print_info(f"Reviewing {ref_display} against {base_display}")
    print_info(f"Files to review: {len(review_input.files)}")

    if quick:
        print_info("Quick mode enabled")

    if not use_mock:
        print_info(f"Using model: {model}")
        reviewer_names = (
            ", ".join(r.value for r in reviewer_categories)
            if reviewer_categories
            else "all"
        )
        print_info(f"Reviewers: {reviewer_names}")

    # Run the review
    async def run_review() -> object:
        if use_mock:
            return await create_mock_review(review_input)

        # Use framework-specific agent
        if framework == "langgraph":
            from agent_playground.frameworks.langgraph.code_review import (
                get_code_review_agent,
            )

            agent = get_code_review_agent(
                reviewers=reviewer_categories,
                quick_mode=quick,
                model_name=model,
                api_key=effective_api_key,
            )
            return await agent.review(review_input)

        if framework == "beeai":
            from agent_playground.frameworks.beeai.code_review import (
                get_code_review_agent as get_beeai_agent,
            )

            agent = get_beeai_agent(
                reviewers=reviewer_categories,
                quick_mode=quick,
                model_name=model,
                api_key=effective_api_key,
            )
            return await agent.review(review_input)

        # Default: Use Claude-powered orchestrator
        orchestrator = create_claude_orchestrator(
            api_key=effective_api_key,
            model=model,
            reviewers=reviewer_categories,
            quick_mode=quick,
        )

        return await orchestrator.review(review_input)

    try:
        result = asyncio.run(run_review())
    except ValueError as e:
        # API key error
        print_error(str(e))
        raise typer.Exit(1) from None
    except Exception as e:
        print_error(f"Review failed: {e}")
        raise typer.Exit(1) from None

    # Format output
    if output_format == "json":
        output_content = format_json(result)
        if output_file:
            Path(output_file).write_text(output_content)
            print_info(f"Report written to {output_file}")
        else:
            print_json(result.to_dict())
    elif output_format == "markdown":
        output_content = format_markdown(result)
        if output_file:
            Path(output_file).write_text(output_content)
            print_info(f"Report written to {output_file}")
        else:
            print(output_content)
    else:
        # Rich output
        if output_file:
            # Write markdown to file but show rich in terminal
            output_content = format_markdown(result)
            Path(output_file).write_text(output_content)
            print_info(f"Report written to {output_file}")
        format_rich(result)

    # Exit with appropriate code based on findings
    if result.stats.critical > 0:
        raise typer.Exit(2)  # Critical findings
    elif result.stats.high > 0:
        raise typer.Exit(1)  # High severity findings
