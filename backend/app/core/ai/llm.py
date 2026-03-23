import litellm
from app.config import get_settings


class LLMClient:
    def __init__(self):
        self.settings = get_settings()
        self.model = self.settings.LITELLM_MODEL

    async def complete(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        stream: bool = False,
    ):
        """Send completion request. Returns response or async generator if stream=True."""
        kwargs = {"model": self.model, "messages": messages, "stream": stream}
        if tools:
            kwargs["tools"] = tools
        response = await litellm.acompletion(**kwargs)
        return response

    async def stream(
        self, messages: list[dict], tools: list[dict] | None = None
    ):
        """Stream completion response."""
        response = await self.complete(messages, tools, stream=True)
        async for chunk in response:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield delta.content


llm_client = LLMClient()
