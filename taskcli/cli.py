import argparse
from pathlib import Path
import sys
from typing import List

from taskcli.store import TaskStore

DEFAULT_DB = Path.home() / ".taskcli" / "tasks.json"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskcli", description="Manage tasks from the command line.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to tasks JSON file.")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new task.")
    add_p.add_argument("title", help="Task description.")

    list_p = sub.add_parser("list", help="List tasks.")
    list_p.add_argument("--pending", action="store_true", help="Show only incomplete tasks.")

    done_p = sub.add_parser("done", help="Mark a task as completed.")
    done_p.add_argument("id", type=int, help="Task ID.")

    del_p = sub.add_parser("delete", help="Delete a task.")
    del_p.add_argument("id", type=int, help="Task ID.")

    return parser


def main(argv: List[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    store = TaskStore(args.db)

    if args.command == "add":
        task = store.add(args.title)
        print(f"Added [{task.id}] {task.title}")
        return 0

    if args.command == "list":
        tasks = store.load()
        if args.pending:
            tasks = [t for t in tasks if not t.done]
        if not tasks:
            print("No tasks found.")
            return 0
        for t in tasks:
            mark = "x" if t.done else " "
            print(f"[{mark}] {t.id}: {t.title}")
        return 0

    if args.command == "done":
        task = store.complete(args.id)
        if task is None:
            print(f"Error: task {args.id} not found.", file=sys.stderr)
            return 1
        print(f"Completed [{task.id}] {task.title}")
        return 0

    if args.command == "delete":
        if not store.delete(args.id):
            print(f"Error: task {args.id} not found.", file=sys.stderr)
            return 1
        print(f"Deleted task {args.id}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
