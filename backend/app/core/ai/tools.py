import inspect
from typing import Any, Callable, get_type_hints

from pydantic import BaseModel

_tool_registry: dict[str, dict] = {}


def ai_tool(
    name: str,
    description: str,
    module: str,
    permission: str | None = None,
):
    """Decorator to register a function as an AI-callable tool."""

    def decorator(func: Callable):
        # Build JSON schema from function signature for LLM function calling
        hints = get_type_hints(func)
        params = inspect.signature(func).parameters
        properties = {}
        required = []
        for param_name, param in params.items():
            if param_name in ("db", "user_id"):  # Skip injected params
                continue
            param_type = hints.get(param_name, str)
            prop = _python_type_to_json_schema(param_type)
            properties[param_name] = prop
            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        _tool_registry[name] = {
            "name": name,
            "description": description,
            "module": module,
            "permission": permission,
            "function": func,
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required,
                    },
                },
            },
        }
        return func

    return decorator


def _python_type_to_json_schema(python_type) -> dict:
    """Convert Python type hints to JSON schema."""
    origin = getattr(python_type, "__origin__", None)
    if python_type is str:
        return {"type": "string"}
    elif python_type is int:
        return {"type": "integer"}
    elif python_type is float:
        return {"type": "number"}
    elif python_type is bool:
        return {"type": "boolean"}
    elif origin is list:
        args = getattr(python_type, "__args__", (str,))
        return {"type": "array", "items": _python_type_to_json_schema(args[0])}
    return {"type": "string"}


def get_all_tools() -> list[dict]:
    """Get all registered tool schemas for LLM function calling."""
    return [tool["schema"] for tool in _tool_registry.values()]


def get_tools_for_module(module: str) -> list[dict]:
    """Get tool schemas for a specific module."""
    return [
        t["schema"] for t in _tool_registry.values() if t["module"] == module
    ]


async def execute_tool(
    name: str,
    arguments: dict,
    db=None,
    user_id: str | None = None,
) -> Any:
    """Execute a registered tool by name."""
    tool = _tool_registry.get(name)
    if not tool:
        raise ValueError(f"Unknown tool: {name}")
    func = tool["function"]
    # Inject db and user_id if the function expects them
    sig = inspect.signature(func)
    if "db" in sig.parameters and db is not None:
        arguments["db"] = db
    if "user_id" in sig.parameters and user_id is not None:
        arguments["user_id"] = user_id
    result = (
        await func(**arguments)
        if inspect.iscoroutinefunction(func)
        else func(**arguments)
    )
    return result


def get_tool_permission(name: str) -> str | None:
    """Get the required permission for a tool."""
    tool = _tool_registry.get(name)
    return tool["permission"] if tool else None
