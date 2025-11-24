import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.src.api.ws import ConnectionManager

router = APIRouter()

manager = ConnectionManager()


@router.websocket("/trials/{trial_id}/rounds/{round_num}/stream")
async def stream_round(websocket: WebSocket, trial_id: uuid.UUID, round_num: int):
    await manager.connect(websocket)
    try:
        await manager.broadcast(
            {"event": "connected", "trial_id": str(trial_id), "round": round_num}
        )
        while True:
            # Echo back any client pings to keep connection alive for tests
            data = await websocket.receive_text()
            await manager.broadcast(
                {"event": "ping", "trial_id": str(trial_id), "round": round_num, "echo": data}
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)
