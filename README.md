# taskcli

A lightweight, zero-dependency Python task manager CLI with local JSON persistence. An exercise for the reader.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Usage

```bash
# Add a task
taskcli add "Write documentation"

# List all tasks (or only pending ones)
taskcli list
taskcli list --pending

# Mark a task as done by ID
taskcli done 1

# Delete a task by ID
taskcli delete 1

# Use a custom JSON file instead of ~/.taskcli/tasks.json
taskcli --db ./my-tasks.json list
```

## Running Tests

```bash
python -m pip install pytest
python -m pytest -v
```

## Project Structure

```text
taskcli/
├── pyproject.toml       # Package metadata & `taskcli` console script
├── taskcli/
│   ├── __init__.py
│   ├── store.py         # JSON persistence & Task data model
│   └── cli.py           # Subcommand parser (add, list, done, delete)
└── tests/
    └── test_cli.py      # Unit tests for storage and CLI commands
```
