from app.services.task_service import task_service


class TasksTool:

    name = "tasks"

    description = (
        "Create, update, complete, delete and "
        "list user tasks."
    )

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "medium",
        due_date: str | None = None,
        due_time: str | None = None,
        category: str = "general",
    ):
        return task_service.create_task(
            title,
            description,
            priority,
            due_date,
            due_time,
            category,
        )

    def list_tasks(self, status: str | None = None, priority: str | None = None):
        return task_service.get_tasks(status, priority)

    def update_task(self, task_id: int, **updates):
        return task_service.update_task(task_id, updates)

    def complete_task(
        self,
        task_id: int,
    ):
        return task_service.complete_task(
            task_id
        )

    def delete_task(
        self,
        task_id: int,
    ):
        return task_service.delete_task(
            task_id
        )


tasks_tool = TasksTool()
