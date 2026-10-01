"""Fictional in-memory task visibility boundary."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Task:
    id: str
    owner_id: str
    title: str
    archived: bool = False

def list_tasks(tasks: list[Task], user_id: str) -> list[Task]:
    """Return only the user's active tasks, preserving input order."""
    return [task for task in tasks if task.owner_id == user_id and not task.archived]
