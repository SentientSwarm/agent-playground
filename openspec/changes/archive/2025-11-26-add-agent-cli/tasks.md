# Tasks: Add Agent CLI

## 1. Infrastructure

- [x] 1.1 Add typer to optional dependencies in pyproject.toml
- [x] 1.2 Create `agent_playground/cli/` package structure
- [x] 1.3 Add CLI entry point to pyproject.toml
- [x] 1.4 Create `cli/config.py` for configuration handling
- [x] 1.5 Create `cli/output.py` for rich formatting utilities

## 2. List Command

- [x] 2.1 Implement `agent list` command
- [x] 2.2 Add framework listing with availability status
- [x] 2.3 Add `--verbose` flag for detailed config display
- [x] 2.4 Add `--json` output format

## 3. Run Command

- [x] 3.1 Implement `agent run` command
- [x] 3.2 Add `--framework` option with validation
- [x] 3.3 Add `--model` option for model selection
- [x] 3.4 Support stdin input piping
- [x] 3.5 Add `--output` format options (text, json)
- [x] 3.6 Add `--config` flag for custom config file

## 4. Compare Command

- [x] 4.1 Implement `agent compare` command
- [x] 4.2 Add multi-framework selection (`-f` repeatable)
- [x] 4.3 Add `--all-frameworks` flag
- [x] 4.4 Implement parallel execution (default)
- [x] 4.5 Add `--sequential` flag option
- [x] 4.6 Add table output format for comparison
- [x] 4.7 Add timing/performance metrics

## 5. Chat Command

- [x] 5.1 Implement `agent chat` command
- [x] 5.2 Add interactive prompt loop
- [x] 5.3 Add conversation history within session
- [x] 5.4 Add `--system` flag for system prompt
- [x] 5.5 Handle graceful exit (Ctrl+C, /quit)
- [x] 5.6 Add rich formatting for chat display

## 6. Testing

- [x] 6.1 Create `tests/cli/` test package
- [x] 6.2 Add tests for list command
- [x] 6.3 Add tests for run command
- [x] 6.4 Add tests for compare command
- [x] 6.5 Add tests for chat command (mocked input)
- [ ] 6.6 Add integration tests with real frameworks (deferred)

## 7. Documentation

- [ ] 7.1 Add CLI documentation to docs/ (deferred)
- [ ] 7.2 Add usage examples for each command (deferred)
- [ ] 7.3 Document configuration options (deferred)
- [ ] 7.4 Add CLI to README quick start (deferred)
