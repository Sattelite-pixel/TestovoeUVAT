import asyncio
import json
from collections import defaultdict
from typing import Any

from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse

router = APIRouter()

_subscribers: dict[str, list[asyncio.Queue[dict[str, Any]]]] = defaultdict(list)


def subscribe(session_id: str) -> asyncio.Queue[dict[str, Any]]:
    queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
    _subscribers[session_id].append(queue)
    return queue


def unsubscribe(session_id: str, queue: asyncio.Queue[dict[str, Any]]) -> None:
    subs = _subscribers.get(session_id, [])
    if queue in subs:
        subs.remove(queue)
    if not subs and session_id in _subscribers:
        del _subscribers[session_id]


async def publish(session_id: str, event: str, data: dict[str, Any]) -> None:
    for queue in list(_subscribers.get(session_id, [])):
        await queue.put({"event": event, "data": data})


@router.get("/events")
async def sse_events(session_id: str):
    queue = subscribe(session_id)

    async def event_generator():
        try:
            yield {
                "event": "connected",
                "data": json.dumps({"session_id": session_id}),
            }
            while True:
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield {
                        "event": message["event"],
                        "data": json.dumps(message["data"], default=str),
                    }
                except asyncio.TimeoutError:
                    yield {"event": "ping", "data": "{}"}
        finally:
            unsubscribe(session_id, queue)

    return EventSourceResponse(event_generator())
