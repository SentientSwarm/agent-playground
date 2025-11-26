# agent-cli Specification

## Purpose
TBD - created by archiving change add-agent-cli. Update Purpose after archive.
## Requirements
### Requirement: CLI Entry Point

The system SHALL provide an `agent` command-line interface accessible after installation.

#### Scenario: CLI invocation

- **WHEN** a user runs `agent --help`
- **THEN** the CLI displays available commands and global options

#### Scenario: CLI installation

- **WHEN** a user installs with `pip install agent-playground[cli]`
- **THEN** the `agent` command is available in their PATH

### Requirement: List Command

The system SHALL provide an `agent list` command to display available frameworks and their status.

#### Scenario: List all frameworks

- **WHEN** a user runs `agent list`
- **THEN** the CLI displays all supported frameworks with their availability status (installed/not installed)

#### Scenario: List with verbose output

- **WHEN** a user runs `agent list --verbose`
- **THEN** the CLI displays framework details including default models and configuration

#### Scenario: List as JSON

- **WHEN** a user runs `agent list --json`
- **THEN** the CLI outputs framework information in JSON format

### Requirement: Run Command

The system SHALL provide an `agent run` command to execute a single agent invocation.

#### Scenario: Run with framework

- **WHEN** a user runs `agent run "Hello" --framework beeai`
- **THEN** the CLI executes the BeeAI agent and displays the response

#### Scenario: Run with model override

- **WHEN** a user runs `agent run "Hello" -f langgraph --model gpt-4`
- **THEN** the CLI uses the specified model for the agent

#### Scenario: Run with stdin

- **WHEN** a user pipes input via `echo "Hello" | agent run -f agno`
- **THEN** the CLI reads the prompt from stdin

#### Scenario: Run with JSON output

- **WHEN** a user runs `agent run "Hello" -f beeai --output json`
- **THEN** the CLI outputs the response in JSON format with metadata

#### Scenario: Run with missing framework

- **WHEN** a user runs `agent run "Hello" -f beeai` without beeai installed
- **THEN** the CLI displays an error with installation instructions

### Requirement: Compare Command

The system SHALL provide an `agent compare` command to run the same input across multiple frameworks.

#### Scenario: Compare two frameworks

- **WHEN** a user runs `agent compare "What is AI?" -f beeai -f langgraph`
- **THEN** the CLI executes both frameworks and displays their responses

#### Scenario: Compare all frameworks

- **WHEN** a user runs `agent compare "Hello" --all-frameworks`
- **THEN** the CLI executes all installed frameworks and displays their responses

#### Scenario: Compare with table output

- **WHEN** a user runs `agent compare "Hello" -f beeai -f agno --output table`
- **THEN** the CLI displays responses in a side-by-side table format

#### Scenario: Compare with timing

- **WHEN** a user runs `agent compare "Hello" -f beeai -f langgraph`
- **THEN** the CLI displays execution time for each framework

### Requirement: Chat Command

The system SHALL provide an `agent chat` command for interactive conversation sessions.

#### Scenario: Start chat session

- **WHEN** a user runs `agent chat --framework beeai`
- **THEN** the CLI enters an interactive prompt mode

#### Scenario: Chat with system prompt

- **WHEN** a user runs `agent chat -f langgraph --system "You are a Python expert"`
- **THEN** the agent uses the specified system prompt for the session

#### Scenario: Chat conversation history

- **WHEN** a user sends multiple messages in a chat session
- **THEN** the agent maintains conversation context within the session

#### Scenario: Exit chat

- **WHEN** a user types `/quit` or presses Ctrl+C during chat
- **THEN** the CLI exits gracefully with a farewell message

### Requirement: Configuration

The system SHALL support configuration via CLI flags, environment variables, and config files.

#### Scenario: CLI flag precedence

- **WHEN** a user provides `--model gpt-4` flag
- **THEN** the flag value overrides environment and config file settings

#### Scenario: Environment variable configuration

- **WHEN** `AGENT_DEFAULT_FRAMEWORK=beeai` is set
- **THEN** commands use BeeAI as the default framework

#### Scenario: Config file loading

- **WHEN** `~/.agent-playground/config.toml` exists
- **THEN** the CLI loads default settings from this file

### Requirement: Output Formatting

The system SHALL support multiple output formats for scripting and readability.

#### Scenario: Default rich output

- **WHEN** a user runs a command without output flags
- **THEN** the CLI uses rich formatting with colors and styling

#### Scenario: JSON output

- **WHEN** a user specifies `--output json`
- **THEN** the CLI outputs machine-readable JSON

#### Scenario: Quiet mode

- **WHEN** a user specifies `--quiet`
- **THEN** the CLI outputs only the agent response without decorations

### Requirement: Error Handling

The system SHALL provide helpful error messages for common issues.

#### Scenario: Framework not installed

- **WHEN** a user tries to use a framework that is not installed
- **THEN** the CLI displays an error with the pip install command

#### Scenario: Invalid framework name

- **WHEN** a user specifies an unknown framework
- **THEN** the CLI displays available framework options

#### Scenario: API key missing

- **WHEN** a user runs an agent without required API keys configured
- **THEN** the CLI displays which environment variable to set

