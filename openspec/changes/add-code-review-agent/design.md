# Design: Multi-Agent Code Review System

## Context

Code review is a complex cognitive task requiring expertise across multiple domains. Traditional single-pass reviews (human or AI) often miss issues due to:
- Cognitive overload when reviewing large changes
- Expertise gaps in specific domains (security, operations, architecture)
- Inconsistent application of standards
- Lack of structured severity assessment

This design implements a **Review & Critique** multi-agent pattern (per Google Cloud Architecture patterns) combined with a **Coordinator** pattern for final consolidation.

### Stakeholders
- Developers submitting code for review
- Tech leads reviewing architecture decisions
- Security teams ensuring compliance
- DevOps teams validating operational readiness

## Goals / Non-Goals

### Goals
- Implement code review as a reference multi-agent pattern across all frameworks
- Provide actionable, severity-classified feedback
- Enable cross-reviewer dialogue to surface nuanced issues
- Support common Git workflows (PR, branch, commit)
- Demonstrate framework comparison for orchestration patterns

### Non-Goals
- Replace human reviewers entirely
- Integrate with specific code review platforms (GitHub, GitLab, etc.) - out of scope for v1
- Implement auto-fix capabilities
- Support non-Git version control systems
- Real-time streaming of review progress (batch output only for v1)

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      CodeReviewAgent                             │
│  (Orchestrator - coordinates the review pipeline)               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐                                               │
│  │ Git Adapter  │ → Resolve input (PR/branch/commit)            │
│  │              │ → Find merge base                              │
│  │              │ → Extract diff                                 │
│  └──────────────┘                                               │
│         │                                                        │
│         ▼                                                        │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │              Specialty Reviewers (Parallel)                  ││
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              ││
│  │  │Architecture│ │ Complexity │ │  Quality   │              ││
│  │  │  Reviewer  │ │  Reviewer  │ │  Reviewer  │              ││
│  │  └────────────┘ └────────────┘ └────────────┘              ││
│  │  ┌────────────┐ ┌────────────┐                              ││
│  │  │  Security  │ │ Operations │                              ││
│  │  │  Reviewer  │ │  Reviewer  │                              ││
│  │  └────────────┘ └────────────┘                              ││
│  └─────────────────────────────────────────────────────────────┘│
│         │                                                        │
│         ▼                                                        │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │           Cross-Review Feedback Loop                         ││
│  │  Each reviewer sees others' findings and can:                ││
│  │  - Agree/Disagree with severity                              ││
│  │  - Add context from their domain                             ││
│  │  - Identify related issues                                   ││
│  └─────────────────────────────────────────────────────────────┘│
│         │                                                        │
│         ▼                                                        │
│  ┌──────────────┐                                               │
│  │ Consolidator │ → Deduplicate findings                        │
│  │    Agent     │ → Resolve severity conflicts                   │
│  │              │ → Organize by file/category                    │
│  │              │ → Generate final report                        │
│  └──────────────┘                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Input Resolution**: Accept PR URL, branch name, or commit hash
2. **Merge Base Detection**: Find common ancestor for diff comparison
3. **Diff Extraction**: Get changed files and hunks
4. **Parallel Review**: Run specialty reviewers concurrently
5. **Cross-Review**: Share findings between reviewers for feedback
6. **Consolidation**: Merge, dedupe, classify, and format output

### Severity Classification

| Level | Description | Example |
|-------|-------------|---------|
| **Critical** | Must fix before merge; security vulnerability, data loss risk | SQL injection, exposed secrets |
| **High** | Should fix before merge; significant quality/maintainability issue | Missing error handling, broken abstraction |
| **Medium** | Consider fixing; code smell or minor issue | Complex function, naming inconsistency |
| **Low** | Optional improvement; style preference or minor enhancement | Documentation gap, alternative approach |

## Decisions

### Decision 1: Parallel vs Sequential Reviewers
**Choice**: Parallel execution with async aggregation
**Rationale**: Reviews are independent; parallel execution reduces latency by ~5x. Cross-review happens after initial pass.
**Alternatives**: Sequential (simpler but slower), Streaming (complex state management)

### Decision 2: Cross-Review Mechanism
**Choice**: Single-round feedback where each reviewer sees all other findings
**Rationale**: Balances thoroughness vs token cost. Multi-round feedback showed diminishing returns in testing.
**Alternatives**: Multi-round iteration (expensive), No cross-review (misses nuanced issues)

### Decision 3: Git Integration Approach
**Choice**: Use `gitpython` library for Git operations
**Rationale**: Pure Python, well-maintained, supports all required operations (diff, merge-base, log)
**Alternatives**: Shell out to `git` CLI (less portable), `dulwich` (lower-level, more complex)

### Decision 4: Framework-Specific Implementation
**Choice**: Shared infrastructure with framework-specific orchestration
**Rationale**: Git operations and severity classification are framework-agnostic. Only agent orchestration differs.
**Structure**:
- `agent_playground/code_review/` - Shared (git, severity, models)
- `agent_playground/frameworks/{framework}/code_review/` - Framework-specific agents

### Decision 5: Review Output Format
**Choice**: Structured JSON with markdown rendering option
**Rationale**: JSON enables programmatic consumption; markdown enables human reading and GitHub comment posting.
**Schema**:
```json
{
  "summary": "...",
  "stats": {"critical": 1, "high": 3, "medium": 5, "low": 2},
  "findings": [
    {
      "severity": "critical",
      "category": "security",
      "file": "auth.py",
      "line": 42,
      "title": "SQL Injection Vulnerability",
      "description": "...",
      "suggestion": "...",
      "reviewers": ["security", "quality"]
    }
  ]
}
```

## Risks / Trade-offs

### Risk: Token Cost
- **Issue**: Multi-agent review with cross-feedback uses significant tokens
- **Mitigation**: Configurable reviewer subset, chunked file processing, severity-based early exit

### Risk: Conflicting Severity Assessments
- **Issue**: Different reviewers may rate same issue differently
- **Mitigation**: Consolidator uses highest severity; includes all reviewer perspectives in output

### Risk: Large Diffs
- **Issue**: PRs with many files may exceed context limits
- **Mitigation**: File-by-file processing with priority queue; summary-only mode for very large changes

### Trade-off: Latency vs Thoroughness
- **Choice**: Default to thorough review; provide `--quick` mode for reduced scope
- **Quick mode**: Skip cross-review, use only security+quality reviewers

## Migration Plan

N/A - This is a new feature with no existing implementation to migrate.

## Open Questions

1. **Caching**: Should we cache reviewer prompts/results for identical file hashes?
2. **Custom Reviewers**: Should users be able to add custom specialty reviewers?
3. **Review History**: Should we store review history for trend analysis?
4. **Inline Comments**: Should output format support GitHub inline comment posting?

These questions are deferred to post-v1 implementation.
