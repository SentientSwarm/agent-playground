# Tasks: Add Multi-Agent Code Review System

## 1. Shared Infrastructure

- [ ] 1.1 Add `gitpython` to optional dependencies in `pyproject.toml`
- [ ] 1.2 Create `agent_playground/code_review/__init__.py` module
- [ ] 1.3 Implement `agent_playground/code_review/git_adapter.py`:
  - [ ] 1.3.1 `resolve_input()` - Parse PR URL, branch, or commit hash
  - [ ] 1.3.2 `find_merge_base()` - Determine comparison base
  - [ ] 1.3.3 `get_diff()` - Extract diff with file/line information
- [ ] 1.4 Implement `agent_playground/code_review/models.py`:
  - [ ] 1.4.1 `Severity` enum (critical, high, medium, low)
  - [ ] 1.4.2 `Finding` model (severity, category, file, line, title, description, suggestion, reviewers)
  - [ ] 1.4.3 `ReviewResult` model (summary, stats, findings)
  - [ ] 1.4.4 `ReviewerCategory` enum (architecture, complexity, quality, security, operations)
- [ ] 1.5 Implement `agent_playground/code_review/prompts.py`:
  - [ ] 1.5.1 Base reviewer system prompt template
  - [ ] 1.5.2 Architecture reviewer prompt
  - [ ] 1.5.3 Complexity reviewer prompt
  - [ ] 1.5.4 Quality reviewer prompt
  - [ ] 1.5.5 Security reviewer prompt
  - [ ] 1.5.6 Operations reviewer prompt
  - [ ] 1.5.7 Cross-review prompt template
  - [ ] 1.5.8 Consolidator prompt
- [ ] 1.6 Implement `agent_playground/code_review/output.py`:
  - [ ] 1.6.1 JSON formatter
  - [ ] 1.6.2 Markdown formatter with severity badges

## 2. Base Code Review Agent

- [ ] 2.1 Create `agent_playground/code_review/base.py`:
  - [ ] 2.1.1 `BaseCodeReviewAgent` abstract class
  - [ ] 2.1.2 `SpecialtyReviewer` protocol
  - [ ] 2.1.3 `Consolidator` protocol
- [ ] 2.2 Define orchestration interface:
  - [ ] 2.2.1 `review(input: str, base: str | None = None) -> ReviewResult`
  - [ ] 2.2.2 `configure_reviewers(reviewers: list[ReviewerCategory])`
  - [ ] 2.2.3 `set_quick_mode(enabled: bool)`

## 3. Framework Implementations

### 3.1 BeeAI Implementation

- [ ] 3.1.1 Create `agent_playground/frameworks/beeai/code_review/__init__.py`
- [ ] 3.1.2 Implement `BeeAICodeReviewAgent` with workflow orchestration
- [ ] 3.1.3 Implement specialty reviewer agents using BeeAI agent primitives
- [ ] 3.1.4 Implement cross-review using BeeAI message passing
- [ ] 3.1.5 Implement consolidator agent
- [ ] 3.1.6 Add unit tests for BeeAI code review

### 3.2 LangGraph Implementation

- [ ] 3.2.1 Create `agent_playground/frameworks/langgraph/code_review/__init__.py`
- [ ] 3.2.2 Implement review graph with nodes for each reviewer
- [ ] 3.2.3 Implement parallel branching for concurrent review
- [ ] 3.2.4 Implement cross-review edges
- [ ] 3.2.5 Implement consolidation node
- [ ] 3.2.6 Add unit tests for LangGraph code review

### 3.3 Agno Implementation

- [ ] 3.3.1 Create `agent_playground/frameworks/agno/code_review/__init__.py`
- [ ] 3.3.2 Implement `AgnoCodeReviewAgent`
- [ ] 3.3.3 Implement specialty reviewers using Agno agents
- [ ] 3.3.4 Implement async orchestration for parallel execution
- [ ] 3.3.5 Add unit tests for Agno code review

### 3.4 AgentScope Implementation

- [ ] 3.4.1 Create `agent_playground/frameworks/agentscope/code_review/__init__.py`
- [ ] 3.4.2 Implement `AgentScopeCodeReviewAgent`
- [ ] 3.4.3 Implement specialty reviewers using AgentScope DialogAgents
- [ ] 3.4.4 Implement multi-agent orchestration
- [ ] 3.4.5 Add unit tests for AgentScope code review

### 3.5 OpenHands Implementation

- [ ] 3.5.1 Create `agent_playground/frameworks/openhands/code_review/__init__.py`
- [ ] 3.5.2 Implement `OpenHandsCodeReviewAgent`
- [ ] 3.5.3 Add unit tests for OpenHands code review

## 4. CLI Integration

- [ ] 4.1 Create `agent_playground/cli/commands/review.py`
- [ ] 4.2 Implement `review_command` with arguments:
  - [ ] 4.2.1 Positional `input` (PR/branch/commit)
  - [ ] 4.2.2 `--framework` option
  - [ ] 4.2.3 `--base` option for custom base ref
  - [ ] 4.2.4 `--reviewers` option for selective execution
  - [ ] 4.2.5 `--format` option (rich/json/markdown)
  - [ ] 4.2.6 `--output` option for file output
  - [ ] 4.2.7 `--quick` flag for quick mode
- [ ] 4.3 Register command in `agent_playground/cli/main.py`
- [ ] 4.4 Add CLI tests for review command

## 5. Testing

- [ ] 5.1 Create `tests/code_review/__init__.py`
- [ ] 5.2 Add unit tests for git adapter:
  - [ ] 5.2.1 Test PR URL parsing
  - [ ] 5.2.2 Test branch resolution
  - [ ] 5.2.3 Test commit hash resolution
  - [ ] 5.2.4 Test merge base detection
- [ ] 5.3 Add unit tests for models and severity classification
- [ ] 5.4 Add unit tests for output formatters
- [ ] 5.5 Add integration tests with mock LLM responses
- [ ] 5.6 Add example review output in documentation

## 6. Documentation

- [ ] 6.1 Add code review section to README.md
- [ ] 6.2 Create `docs/code-review.md` with usage examples
- [ ] 6.3 Document reviewer prompt customization
- [ ] 6.4 Add framework comparison for code review orchestration
