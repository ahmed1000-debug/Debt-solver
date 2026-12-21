"""Common shape of an AI tool: a name, validated arguments, and a JSON result."""
from abc import ABC, abstractmethod

from pydantic import BaseModel, ValidationError

from app.core.errors import AppError
from app.modules.advisor.tools.context import ToolContext
from app.modules.finance import FinanceError

_SCHEMA_KEYS = ("type", "description", "properties", "required", "items", "enum")


def clean_schema(schema: dict) -> dict:
    """Reduce a pydantic JSON schema to the plain subset every LLM provider accepts."""
    if "anyOf" in schema:  # Optional[X] becomes X
        options = [o for o in schema["anyOf"] if o.get("type") != "null"]
        schema = {**{k: v for k, v in schema.items() if k != "anyOf"}, **options[0]}
    cleaned = {k: v for k, v in schema.items() if k in _SCHEMA_KEYS}
    if "properties" in cleaned:
        cleaned["properties"] = {n: clean_schema(p) for n, p in cleaned["properties"].items()}
    if "items" in cleaned:
        cleaned["items"] = clean_schema(cleaned["items"])
    return cleaned


class NoArgs(BaseModel):
    """Arguments of a tool that takes none."""


class Tool(ABC):
    name: str
    description: str
    Args: type[BaseModel] = NoArgs

    def schema(self) -> dict:
        parameters = clean_schema(self.Args.model_json_schema())
        parameters.setdefault("properties", {})
        return {"type": "function", "function": {
            "name": self.name, "description": self.description, "parameters": parameters}}

    def execute(self, ctx: ToolContext, raw_arguments: dict) -> dict:
        """Run the tool; problems are returned as {"error": ...} so the model can adapt."""
        try:
            return self.run(ctx, self.Args.model_validate(raw_arguments))
        except ValidationError as error:
            first = error.errors()[0]
            where = ".".join(str(p) for p in first["loc"])
            return {"error": f"Invalid {where or 'arguments'}: {first['msg']}"}
        except AppError as error:
            return {"error": error.message}
        except FinanceError as error:
            return {"error": str(error)}

    @abstractmethod
    def run(self, ctx: ToolContext, args: BaseModel) -> dict:
        """Do the work and return a JSON-serializable dict."""
