import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import sys
from typing import List

from taskcli.store import Task, TaskStore, VALID_PRIORITIES

DEFAULT_DB = Path.home() / ".taskcli" / "tasks.json"

_GREEN = "32"
_YELLOW = "33"
_RED = "31"
_CYAN = "36"


def _paint(text: str, code: str, use_color: bool) -> str:
    if not use_color:
        return text
    return f"\033[{code}m{text}\033[0m"


def _format_task(task: Task, use_color: bool) -> str:
    mark = "x" if task.done else " "
    prio = task.priority.upper()
    due_part = f" (due: {task.due})" if task.due else ""
    line = f"[{mark}] {task.id}: [{prio}] {task.title}{due_part}"

    if task.done:
        color = _GREEN
    elif task.priority == "high":
        color = _RED
    elif task.priority == "low":
        color = _CYAN
    else:
        color = _YELLOW
    return _paint(line, color, use_color)


def _render_tasks(tasks: List[Task], as_json: bool, use_color: bool) -> int:
    if as_json:
        print(json.dumps([asdict(t) for t in tasks], indent=2))
        return 0
    if not tasks:
        print("No tasks found.")
        return 0
    for t in tasks:
        print(_format_task(t, use_color))
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskcli", description="Manage tasks from the command line.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to tasks JSON file.")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colored output.")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new task.")
    add_p.add_argument("title", help="Task description.")
    add_p.add_argument("-p", "--priority", choices=VALID_PRIORITIES, default="med", help="Task priority.")
    add_p.add_argument("-d", "--due", default=None, help="Optional due date (YYYY-MM-DD).")

    edit_p = sub.add_parser("edit", help="Edit an existing task.")
    edit_p.add_argument("id", type=int, help="Task ID.")
    edit_p.add_argument("-t", "--title", default=None, help="New task title.")
    edit_p.add_argument("-p", "--priority", choices=VALID_PRIORITIES, default=None, help="New priority.")
    edit_p.add_argument("-d", "--due", default=None, help="New due date (YYYY-MM-DD).")
    edit_p.add_argument("--clear-due", action="store_true", help="Remove the due date.")

    list_p = sub.add_parser("list", help="List tasks.")
    list_p.add_argument("--pending", action="store_true", help="Show only incomplete tasks.")
    list_p.add_argument("-p", "--priority", choices=VALID_PRIORITIES, default=None, help="Filter by priority.")
    list_p.add_argument("--json", dest="as_json", action="store_true", help="Output tasks as JSON.")

    search_p = sub.add_parser("search", help="Search tasks by title.")
    search_p.add_argument("query", help="Case-insensitive search text.")
    search_p.add_argument("--pending", action="store_true", help="Show only incomplete matches.")
    search_p.add_argument("--json", dest="as_json", action="store_true", help="Output matches as JSON.")

    done_p = sub.add_parser("done", help="Mark a task as completed.")
    done_p.add_argument("id", type=int, help="Task ID.")

    undo_p = sub.add_parser("undo", help="Reopen a completed task.")
    undo_p.add_argument("id", type=int, help="Task ID.")

    del_p = sub.add_parser("delete", help="Delete a task.")
    del_p.add_argument("id", type=int, help="Task ID.")

    clear_p = sub.add_parser("clear", help="Remove completed tasks (or all with --all).")
    clear_p.add_argument("--all", dest="clear_all", action="store_true", help="Remove all tasks, including pending.")

    return parser


def main(argv: List[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    use_color = not args.no_color and "NO_COLOR" not in os.environ
    store = TaskStore(args.db)

    if args.command == "add":
        try:
            task = store.add(args.title, priority=args.priority, due=args.due)
        except ValueError as exc:
            print(_paint(f"Error: {exc}", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Added [{task.id}] {task.title}", _GREEN, use_color))
        return 0

    if args.command == "edit":
        if not any([args.title is not None, args.priority is not None, args.due is not None, args.clear_due]):
            print(_paint("Error: provide at least one field to update.", _RED, use_color), file=sys.stderr)
            return 1
        try:
            task = store.edit(
                args.id,
                title=args.title,
                priority=args.priority,
                due=args.due,
                clear_due=args.clear_due,
            )
        except ValueError as exc:
            print(_paint(f"Error: {exc}", _RED, use_color), file=sys.stderr)
            return 1
        if task is None:
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Updated [{task.id}] {task.title}", _GREEN, use_color))
        return 0

    if args.command == "list":
        tasks = store.load()
        if args.pending:
            tasks = [t for t in tasks if not t.done]
        if args.priority:
            tasks = [t for t in tasks if t.priority == args.priority]
        return _render_tasks(tasks, args.as_json, use_color)

    if args.command == "search":
        matches = store.search(args.query, pending_only=args.pending)
        return _render_tasks(matches, args.as_json, use_color)

    if args.command == "done":
        task = store.complete(args.id)
        if task is None:
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Completed [{task.id}] {task.title}", _GREEN, use_color))
        return 0

    if args.command == "undo":
        task = store.undo(args.id)
        if task is None:
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Reopened [{task.id}] {task.title}", _YELLOW, use_color))
        return 0

    if args.command == "delete":
        if not store.delete(args.id):
            print(_paint(f"Error: task {args.id} not found.", _RED, use_color), file=sys.stderr)
            return 1
        print(_paint(f"Deleted task {args.id}", _YELLOW, use_color))
        return 0

    if args.command == "clear":
        removed = store.clear(include_pending=args.clear_all)
        print(_paint(f"Cleared {removed} task(s).", _YELLOW, use_color))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
