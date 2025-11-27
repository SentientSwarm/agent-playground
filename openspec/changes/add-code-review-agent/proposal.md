# Change: Add Multi-Agent Code Review System

## Why

Code review is a critical software engineering task that benefits from diverse perspectives. Human reviewers often miss issues due to cognitive load or expertise gaps. An AI-powered multi-agent code review system can provide comprehensive, consistent, and fast feedback across multiple dimensions (architecture, security, quality, complexity, operations) while maintaining a structured severity classification.

## What Changes

- **NEW** `code-review` capability with multi-agent orchestration pattern
- Add `CodeReviewAgent` to each framework adapter (BeeAI, LangGraph, OpenHands, Agno, AgentScope)
- Implement specialty reviewer sub-agents:
  - Architecture reviewer (design patterns, SOLID principles, coupling)
  - Complexity reviewer (cyclomatic complexity, cognitive load, maintainability)
  - Quality reviewer (code standards, naming, documentation, test coverage)
  - Security reviewer (OWASP Top 10, secrets, injection, auth issues)
  - Operations reviewer (logging, monitoring, error handling, deployment concerns)
- Add cross-review feedback loop where reviewers see and respond to each other's findings
- Add consolidator agent to organize, deduplicate, and prioritize final output
- Support input from PR URL, branch name, or commit hash
- Automatic merge base detection for diff generation

## Impact

- Affected specs: `agent-frameworks` (MODIFIED), `code-review` (NEW)
- Affected code:
  - `agent_playground/frameworks/*/code_review/` - New code review modules per framework
  - `agent_playground/code_review/` - Shared code review infrastructure
  - `agent_playground/cli/commands/review.py` - New CLI command
- New dependencies: Git integration library (gitpython or similar)
- **BREAKING**: None - purely additive feature

## Success Criteria

1. Can review a PR/branch/commit with a single command
2. Produces categorized feedback (critical/high/medium/low)
3. Demonstrates multi-agent pattern implementation across all supported frameworks
4. Cross-reviewer feedback improves quality over single-pass review
5. Consolidated output is actionable and well-organized
