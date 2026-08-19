from datetime import datetime
from pathlib import Path
from typing import Any

from app.services.json_store import JsonListStore

BASE_DIR = Path(__file__).resolve().parents[2]
FILE = BASE_DIR / "data" / "memory.json"


class MemoryService:

    def __init__(self):
        self.store = JsonListStore(FILE)

    def _load(self):
        return self.store.read()

    def _save(self, data):
        self.store.write(data)

    def save_memory(
        self,
        key,
        value,
        category="general",
    ):

        memories = self._load()

        for memory in memories:

            if memory["key"] == key:

                memory["value"] = value
                memory["category"] = category
                memory["updated_at"] = (
                    datetime.now().isoformat()
                )

                self._save(memories)

                return memory

        memory = {
            "id": self.store.next_id(memories),
            "key": key,
            "value": value,
            "category": category,
            "created_at":
                datetime.now().isoformat(),
            "updated_at":
                datetime.now().isoformat(),
        }

        memories.append(memory)

        self._save(memories)

        return memory

    def get_memory(self, key):

        for memory in self._load():

            if memory["key"] == key:
                return memory

        return None

    def search_memories(self, query):

        query = query.lower()
        terms = {
            term
            for term in query.replace("?", " ").replace(".", " ").split()
            if len(term) > 2
        }

        return [
            memory
            for memory in self._load()
            if query in memory["key"].lower()
            or query in memory["value"].lower()
            or terms.intersection(set(memory["key"].lower().replace("_", " ").split()))
            or terms.intersection(set(memory["value"].lower().split()))
            or terms.intersection(set(memory.get("category", "").lower().split()))
        ]

    def list_memories(self, category: str | None = None):
        memories = self._load()
        if category:
            return [m for m in memories if m.get("category") == category]
        return memories

    def update_memory(self, key: str, updates: dict[str, Any]):
        memories = self._load()
        for memory in memories:
            if memory.get("key") == key:
                for field in ("value", "category"):
                    if field in updates and updates[field] is not None:
                        memory[field] = updates[field]
                memory["updated_at"] = datetime.now().isoformat()
                self._save(memories)
                return memory
        return None

    def delete_memory(self, key: str):
        memories = self._load()
        for index, memory in enumerate(memories):
            if memory.get("key") == key:
                deleted = memories.pop(index)
                self._save(memories)
                return deleted
        return None


memory_service = MemoryService()
