import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class JsonListStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.write([])

    def read(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            logger.warning("Malformed JSON in %s; resetting to empty list", self.path)
            self.write([])
            return []
        if not isinstance(data, list):
            logger.warning("Unexpected JSON shape in %s; resetting to empty list", self.path)
            self.write([])
            return []
        return [item for item in data if isinstance(item, dict)]

    def write(self, data: list[dict[str, Any]]) -> None:
        self.path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @staticmethod
    def next_id(items: list[dict[str, Any]]) -> int:
        ids = [item.get("id") for item in items if isinstance(item.get("id"), int)]
        return max(ids, default=0) + 1
