from datetime import datetime
from pathlib import Path
from typing import Any

from app.services.json_store import JsonListStore

BASE_DIR = Path(__file__).resolve().parents[2]
FILE = BASE_DIR / "data" / "tasks.json"


class TaskService:

    def __init__(self):
        self.store = JsonListStore(FILE)

    def _load(self):
        return self.store.read()

    def _save(self, data):
        self.store.write(data)

    def create_task(
        self,
        title,
        description="",
        priority="medium",
        due_date=None,
        due_time=None,
        category="general",
    ):

        tasks = self._load()

        task = {
            "id": self.store.next_id(tasks),
            "title": title,
            "description": description,
            "priority": priority,
            "category": category,
            "due_date": due_date,
            "due_time": due_time,
            "completed": False,
            "created_at":
                datetime.now().isoformat(),
            "completed_at": None,
        }

        tasks.append(task)
        self._save(tasks)

        return task

    def get_tasks(self, status: str | None = None, priority: str | None = None):
        tasks = self._load()
        if status == "pending":
            tasks = [task for task in tasks if not task.get("completed")]
        elif status == "completed":
            tasks = [task for task in tasks if task.get("completed")]
        if priority:
            tasks = [task for task in tasks if task.get("priority") == priority]
        return tasks

    def update_task(self, task_id: int, updates: dict[str, Any]):
        tasks = self._load()
        for task in tasks:
            if int(task["id"]) == int(task_id):
                for field in ("title", "description", "priority", "category", "due_date", "due_time"):
                    if field in updates and updates[field] is not None:
                        task[field] = updates[field]
                task["updated_at"] = datetime.now().isoformat()
                self._save(tasks)
                return task
        return None

    def complete_task(self, task_id):

        tasks = self._load()

        for task in tasks:

            if int(task["id"]) == int(task_id):

                task["completed"] = True
                task["completed_at"] = (
                    datetime.now().isoformat()
                )

                self._save(tasks)

                return task

        return None

    def delete_task(self, task_id):

        tasks = self._load()

        for index, task in enumerate(tasks):

            if int(task["id"]) == int(task_id):

                deleted = tasks.pop(index)

                self._save(tasks)

                return deleted

        return None


task_service = TaskService()
