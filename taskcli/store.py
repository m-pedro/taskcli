from dataclasses import asdict, dataclass
from datetime import date
import json
from pathlib import Path
from typing import List

VALID_PRIORITIES = ("low", "med", "high")


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    priority: str = "med"
    due: str | None = None


class TaskStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> List[Task]:
        if not self.path.is_file():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        return [Task(**item) for item in raw]

    def save(self, tasks: List[Task]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(t) for t in tasks]
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def add(self, title: str, priority: str = "med", due: str | None = None) -> Task:
        if priority not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Choose from: {', '.join(VALID_PRIORITIES)}.")
        if due is not None:
            date.fromisoformat(due)  # raises ValueError if not YYYY-MM-DD

        tasks = self.load()
        next_id = max((t.id for t in tasks), default=0) + 1
        task = Task(id=next_id, title=title.strip(), priority=priority, due=due)
        tasks.append(task)
        self.save(tasks)
        return task

    def complete(self, task_id: int) -> Task | None:
        tasks = self.load()
        for task in tasks:
            if task.id == task_id:
                task.done = True
                self.save(tasks)
                return task
        return None

    def delete(self, task_id: int) -> bool:
        tasks = self.load()
        kept = [t for t in tasks if t.id != task_id]
        if len(kept) == len(tasks):
            return False
        self.save(kept)
        return True

    def search(self, query: str, pending_only: bool = False) -> List[Task]:
        needle = query.strip().lower()
        tasks = self.load()
        return [
            t for t in tasks
            if needle in t.title.lower() and (not pending_only or not t.done)
        ]
