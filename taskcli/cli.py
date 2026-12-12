import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import sys
from typing import List

from taskcli.store import TaskStore

DEFAULT_DB = Path.home() / ".taskcli" / "tasks.json"

_GREEN = "32"
_YELLOW = "33"
_RED = "31"


def _paint(text: str, code: str, use_color: bool) -> str:
    if not use_color:
        return text
    return f"\033[{code}m{text}\033[0m"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskcli", description="Manage tasks from the command line.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to tasks JSON file.")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colored output.")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new task.")
    add_p.add_argument("title", help="Task description.")

    list_p = sub.add_parser("list", help="List tasks.")
    list_p.add_argument("--pending", action="store_true", help="Show only incomplete tasks.")
    list_p.add_argument("--json", dest="as_json", action="store_true", help="Output tasks as JSON.")

    done_p = sub.add_parser("done", help="Mark a task as completed.")
    done_p.add_argument("id", type=int, help="Task ID.")

    del_p = sub.add_parser("delete", help="Delete a task.")
    del_p.add_argument("id", type=int, help="Task ID.")

    return parser


def main(argv: List[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    use_color = not args.no_color and "NO_COLOR" not in os.environ
    store = TaskStore(args.db)

    if args.command == "add":
        task = store.add(args.title)
        print(_paint(f"Added [{task.id}] {task.title}", _GREEN, use_color))
        return 0

    if args.command == "list":
        tasks = store.load()
        if args.pending:
            tasks = [t for t in tasks if not t.done]
        if args.as_json:
            print(json.dumps([asdict(t) for t in tasks], indent=2))
            return 0
        if not tasks:
            print("No tasks found.")
            return 0
        for t in tasks:
            mark = "x" if t.done else " "
            color = _GREEN if t.done else _YELLOW
            print(_paint(f"[{mark}] {t.id}: {t.title}", color, use_color))
        return 0

    if args.command == "done":
        task = store.complete(args.id)
        if task is None:
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Completed [{task.id}] {task.title}", _GREEN, use_color))
        return 0

    if args.command == "delete":
        if not store.delete(args.id):
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Deleted task {args.id}", _YELLOW, use_color))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
