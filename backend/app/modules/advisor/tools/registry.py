"""The set of tools the model may call."""
from app.modules.advisor.tools.base import Tool
from app.modules.advisor.tools.context import ToolContext
from app.modules.advisor.tools.proposal_tools import PROPOSAL_TOOLS
from app.modules.advisor.tools.read_tools import READ_TOOLS


class ToolRegistry:
    def __init__(self, tools: list[Tool]):
        self._tools = {tool.name: tool for tool in tools}

    def schemas(self) -> list[dict]:
        return [tool.schema() for tool in self._tools.values()]

    def execute(self, name: str, arguments: dict, ctx: ToolContext) -> dict:
        tool = self._tools.get(name)
        if tool is None:
            return {"error": f"Unknown tool: {name}"}
        return tool.execute(ctx, arguments)


def default_registry() -> ToolRegistry:
    return ToolRegistry([tool_class() for tool_class in [*READ_TOOLS, *PROPOSAL_TOOLS]])
