import logging
from collections import defaultdict
from collections.abc import Callable, Coroutine
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("erp.events")

AsyncHandler = Callable[["Event"], Coroutine[Any, Any, None]]


@dataclass
class Event:
    event_type: str = ""
    payload: dict[str, Any] = field(default_factory=dict)


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[AsyncHandler]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: AsyncHandler) -> None:
        self._handlers[event_type].append(handler)
        logger.info("Subscribed handler %s to event %s", handler.__name__, event_type)

    async def publish(self, event: Event) -> None:
        handlers = self._handlers.get(event.event_type, [])
        logger.info(
            "Publishing event %s to %d handler(s)", event.event_type, len(handlers)
        )
        for handler in handlers:
            try:
                await handler(event)
            except Exception:
                logger.exception(
                    "Error in handler %s for event %s",
                    handler.__name__,
                    event.event_type,
                )


event_bus = EventBus()
