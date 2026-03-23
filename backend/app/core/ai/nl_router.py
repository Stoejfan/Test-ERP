import json

from app.core.ai.llm import llm_client
from app.core.ai.tools import execute_tool, get_all_tools, get_tool_permission

SYSTEM_PROMPT = """You are an AI assistant for an ERP system. You help users with finance, project management, HR, inventory, CRM, and sales tasks.

When a user asks a question or requests an action, use the available tools to fulfill their request. Always be concise and professional.

If you need to query data, use the appropriate query tool. If you need to create or modify data, use the appropriate action tool. Always confirm destructive actions before proceeding."""


class NLRouter:
    """Routes natural language queries to appropriate module tools."""

    async def process(
        self,
        user_message: str,
        user_id: str,
        user_permissions: set[str],
        db=None,
        conversation_history: list[dict] | None = None,
    ):
        """Process a natural language message and return a response."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_message})

        tools = get_all_tools()

        if not tools:
            # No tools registered, just chat
            async for chunk in llm_client.stream(messages):
                yield chunk
            return

        response = await llm_client.complete(messages, tools=tools)
        message = response.choices[0].message

        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                # Check permission
                required_perm = get_tool_permission(tool_name)
                if required_perm and required_perm not in user_permissions:
                    yield f"Permission denied: you don't have access to {tool_name}."
                    return

                arguments = json.loads(tool_call.function.arguments)
                result = await execute_tool(
                    tool_name, arguments, db=db, user_id=user_id
                )

                # Send tool result back to LLM for natural language response
                messages.append(message.model_dump())
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, default=str),
                    }
                )

            async for chunk in llm_client.stream(messages):
                yield chunk
        else:
            yield message.content or ""


nl_router = NLRouter()
