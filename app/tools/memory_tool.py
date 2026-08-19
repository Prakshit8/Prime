from app.services.memory_service import memory_service


class MemoryTool:

    name = "memory"

    description = (
        "Store, search and retrieve persistent user memory."
    )

    def save_memory(
        self,
        key: str,
        value: str,
        category: str = "general",
    ):
        return memory_service.save_memory(
            key,
            value,
            category,
        )

    def search_memory(
        self,
        query: str,
    ):
        return memory_service.search_memories(
            query
        )

    def get_memory(
        self,
        key: str,
    ):
        return memory_service.get_memory(
            key
        )

    def list_memory(self, category: str | None = None):
        return memory_service.list_memories(category)

    def update_memory(self, key: str, value: str | None = None, category: str | None = None):
        return memory_service.update_memory(key, {"value": value, "category": category})

    def delete_memory(self, key: str):
        return memory_service.delete_memory(key)


memory_tool = MemoryTool()
