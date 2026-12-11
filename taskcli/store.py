from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import List


@dataclass
class Task:
    id: int
    title: str
    done: bool = False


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

    def add(self, title: str) -> Task:
        tasks = self.load()
        next_id = max((t.id for t in tasks), default=0) + 1
        task = Task(id=next_id, title=title.strip())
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
