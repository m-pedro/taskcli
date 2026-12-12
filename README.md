# taskcli

A lightweight, zero-dependency Python task manager CLI with local JSON persistence, ANSI color output, priorities, due dates, and search.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Usage

```bash
# Add a task (with optional priority: low|med|high and due date: YYYY-MM-DD)
taskcli add "Write documentation"
taskcli add "Deploy API" -p high -d 2026-12-31

# Edit an existing task's title, priority, or due date
taskcli edit 1 -t "Update README" -p high -d 2026-12-20
taskcli edit 1 --clear-due

# List tasks (all, pending only, filtered by priority, or as JSON)
taskcli list
taskcli list --pending
taskcli list -p high
taskcli list --pending --json

# Search tasks by title (case-insensitive)
taskcli search "api"
taskcli search "api" --pending --json

# Complete, reopen, or delete a task by ID
taskcli done 1
taskcli undo 1
taskcli delete 1

# Bulk-remove completed tasks (or all tasks with --all)
taskcli clear
taskcli clear --all

# Global options: custom JSON file or plain text output (also respects NO_COLOR)
taskcli --db ./my-tasks.json list
taskcli --no-color list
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
│   ├── store.py         # JSON persistence, Task model, validation & search
│   └── cli.py           # Subcommands (add, edit, list, search, done, undo, delete, clear)
└── tests/
    └── test_cli.py      # Unit tests for storage, CLI flags, colors & JSON output
```
