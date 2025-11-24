import asyncio

from fastapi import WebSocketDisconnect

from backend.src.api.ws import ConnectionManager


class FakeWebSocket:
    def __init__(self) -> None:
        self.accepted = False

    async def accept(self) -> None:
        self.accepted = True

    async def send_json(self, message):
        raise WebSocketDisconnect()

    def __hash__(self) -> int:  # pragma: no cover - hashable for set operations
        return id(self)


def test_connection_manager_handles_disconnect():
    async def _run():
        manager = ConnectionManager()
        ws = FakeWebSocket()
        await manager.connect(ws)
        assert ws in manager.active_connections
        await manager.broadcast({"event": "test"})
        assert ws not in manager.active_connections

    asyncio.run(_run())
