# code-review Specification

## Purpose

Multi-agent code review system that provides comprehensive, severity-classified feedback on code changes through specialized reviewer agents with cross-review dialogue and consolidated output.

## ADDED Requirements

### Requirement: Code Review Input Resolution

The system SHALL accept PR URLs, branch names, or commit hashes as input and resolve them to a reviewable diff.

#### Scenario: PR URL input

- **WHEN** user provides a GitHub/GitLab PR URL
- **THEN** the system SHALL extract the PR number and repository
- **AND** resolve the source and target branches for diff generation

#### Scenario: Branch name input

- **WHEN** user provides a branch name
- **THEN** the system SHALL find the merge base against the default branch
- **AND** generate a diff from merge base to branch HEAD

#### Scenario: Commit hash input

- **WHEN** user provides a commit hash (full or abbreviated)
- **THEN** the system SHALL generate a diff of that commit against its parent
- **AND** support commit ranges (e.g., `abc123..def456`)

#### Scenario: Invalid input handling

- **WHEN** user provides an unrecognized input format
- **THEN** the system SHALL return a clear error message with supported formats

### Requirement: Merge Base Detection

The system SHALL automatically determine the appropriate base commit for diff comparison.

#### Scenario: Feature branch merge base

- **WHEN** reviewing a feature branch
- **THEN** the system SHALL find the common ancestor with the default branch (main/master)

#### Scenario: Custom base specification

- **WHEN** user specifies `--base <ref>` option
- **THEN** the system SHALL use the specified ref as the comparison base

#### Scenario: Detached HEAD handling

- **WHEN** the repository is in detached HEAD state
- **THEN** the system SHALL use the specified commit's parent as base
- **OR** require explicit `--base` specification

### Requirement: Specialty Reviewer Agents

The system SHALL implement five specialty reviewer sub-agents, each focused on a specific domain.

#### Scenario: Architecture reviewer execution

- **WHEN** the architecture reviewer analyzes code
- **THEN** it SHALL evaluate design patterns, SOLID principles, coupling, cohesion, and module boundaries
- **AND** produce findings with severity classifications

#### Scenario: Complexity reviewer execution

- **WHEN** the complexity reviewer analyzes code
- **THEN** it SHALL evaluate cyclomatic complexity, cognitive load, nesting depth, and function length
- **AND** identify areas with high maintainability risk

#### Scenario: Quality reviewer execution

- **WHEN** the quality reviewer analyzes code
- **THEN** it SHALL evaluate naming conventions, documentation, code style, test coverage, and error handling
- **AND** check adherence to project-specific standards

#### Scenario: Security reviewer execution

- **WHEN** the security reviewer analyzes code
- **THEN** it SHALL check for OWASP Top 10 vulnerabilities, exposed secrets, injection risks, authentication issues, and data exposure
- **AND** flag potential security vulnerabilities with appropriate severity

#### Scenario: Operations reviewer execution

- **WHEN** the operations reviewer analyzes code
- **THEN** it SHALL evaluate logging practices, monitoring hooks, error recovery, deployment considerations, and configuration management
- **AND** identify operational risks and observability gaps

### Requirement: Parallel Review Execution

The system SHALL execute specialty reviewers concurrently to minimize latency.

#### Scenario: Concurrent reviewer execution

- **WHEN** a code review is initiated
- **THEN** all enabled specialty reviewers SHALL execute in parallel
- **AND** results SHALL be aggregated after all reviewers complete

#### Scenario: Reviewer timeout handling

- **WHEN** a specialty reviewer exceeds the configured timeout
- **THEN** the system SHALL cancel that reviewer
- **AND** proceed with available results from other reviewers
- **AND** note the timeout in the final report

#### Scenario: Selective reviewer execution

- **WHEN** user specifies `--reviewers security,quality`
- **THEN** only the specified reviewers SHALL execute
- **AND** other reviewers SHALL be skipped

### Requirement: Severity Classification

The system SHALL classify all findings into four severity levels: critical, high, medium, and low.

#### Scenario: Critical severity classification

- **WHEN** a finding represents a security vulnerability, data loss risk, or blocking issue
- **THEN** it SHALL be classified as critical
- **AND** the review summary SHALL prominently display critical findings

#### Scenario: High severity classification

- **WHEN** a finding represents a significant quality or maintainability issue
- **THEN** it SHALL be classified as high

#### Scenario: Medium severity classification

- **WHEN** a finding represents a code smell or minor issue
- **THEN** it SHALL be classified as medium

#### Scenario: Low severity classification

- **WHEN** a finding represents a style preference or optional improvement
- **THEN** it SHALL be classified as low

### Requirement: Cross-Review Feedback Loop

The system SHALL enable reviewers to see and respond to each other's findings.

#### Scenario: Findings sharing

- **WHEN** initial review pass completes
- **THEN** all findings SHALL be shared with all reviewers for cross-review

#### Scenario: Severity adjustment

- **WHEN** a reviewer disagrees with another's severity assessment
- **THEN** they MAY propose an adjustment with justification
- **AND** the consolidator SHALL consider all perspectives

#### Scenario: Context addition

- **WHEN** a reviewer has domain-specific context for another's finding
- **THEN** they MAY add supplementary information
- **AND** this context SHALL be included in the final report

#### Scenario: Related issue identification

- **WHEN** a reviewer identifies that their finding relates to another reviewer's finding
- **THEN** they MAY link the findings
- **AND** the consolidator SHALL group related findings

### Requirement: Consolidator Agent

The system SHALL provide a consolidator agent that merges, deduplicates, and organizes all findings.

#### Scenario: Finding deduplication

- **WHEN** multiple reviewers identify the same issue
- **THEN** the consolidator SHALL merge them into a single finding
- **AND** credit all contributing reviewers

#### Scenario: Severity conflict resolution

- **WHEN** reviewers assign different severities to the same issue
- **THEN** the consolidator SHALL use the highest severity
- **AND** include dissenting perspectives in the finding notes

#### Scenario: File-based organization

- **WHEN** generating the final report
- **THEN** findings SHALL be organized by file path
- **AND** within each file, sorted by line number

#### Scenario: Category-based organization

- **WHEN** user requests `--group-by category`
- **THEN** findings SHALL be organized by review category (security, quality, etc.)
- **AND** within each category, sorted by severity

### Requirement: Review Output Format

The system SHALL produce structured review output in JSON and markdown formats.

#### Scenario: JSON output generation

- **WHEN** review completes
- **THEN** the system SHALL produce a JSON report containing summary, statistics, and detailed findings

#### Scenario: Markdown output generation

- **WHEN** user requests `--format markdown` or uses the default CLI output
- **THEN** the system SHALL produce a human-readable markdown report
- **AND** include severity badges and collapsible sections for large reports

#### Scenario: Statistics summary

- **WHEN** generating any output format
- **THEN** the system SHALL include counts by severity level
- **AND** counts by review category

### Requirement: CLI Integration

The system SHALL provide a `review` command in the agent CLI.

#### Scenario: Basic review command

- **WHEN** user runs `agent review <input>`
- **THEN** the system SHALL review the specified PR/branch/commit
- **AND** output results to stdout

#### Scenario: Framework selection

- **WHEN** user runs `agent review <input> --framework langgraph`
- **THEN** the system SHALL use the LangGraph implementation of the review agents

#### Scenario: Output file specification

- **WHEN** user runs `agent review <input> --output report.json`
- **THEN** the system SHALL write the JSON report to the specified file

#### Scenario: Quick mode

- **WHEN** user runs `agent review <input> --quick`
- **THEN** the system SHALL skip cross-review and use only security and quality reviewers
- **AND** produce results faster with reduced thoroughness

### Requirement: Framework Implementation

Each supported framework SHALL implement the code review agent pattern.

#### Scenario: BeeAI code review implementation

- **WHEN** using the BeeAI framework
- **THEN** the code review agent SHALL use BeeAI's workflow orchestration for parallel review execution

#### Scenario: LangGraph code review implementation

- **WHEN** using the LangGraph framework
- **THEN** the code review agent SHALL use LangGraph's graph-based orchestration with nodes for each reviewer

#### Scenario: Agno code review implementation

- **WHEN** using the Agno framework
- **THEN** the code review agent SHALL use Agno's lightweight agent capabilities

#### Scenario: AgentScope code review implementation

- **WHEN** using the AgentScope framework
- **THEN** the code review agent SHALL use AgentScope's multi-agent orchestration
