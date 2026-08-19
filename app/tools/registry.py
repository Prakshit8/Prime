from typing import Any, Callable


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, dict[str, Any]] = {}

    def register(
        self,
        name: str,
        description: str,
        function: Callable,
    ):

        if not name:
            raise ValueError(
                "Tool name cannot be empty."
            )

        if not callable(function):
            raise ValueError(
                f"Tool '{name}' is not callable."
            )

        self._tools[name] = {
            "description": description,
            "function": function,
        }

    def get(self, name: str):
        return self._tools.get(name)

    def list_tools(self):
        return {
            name: {
                "description": data["description"]
            }
            for name, data in self._tools.items()
        }

    def execute(
        self,
        name: str,
        **kwargs,
    ):

        tool = self.get(name)

        if not tool:
            raise ValueError(
                f"Tool '{name}' is not registered."
            )

        return tool["function"](**kwargs)


tool_registry = ToolRegistry()