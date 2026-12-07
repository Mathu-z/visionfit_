"""FastAPI endpoints for the VisionFit local vision service."""

from __future__ import annotations

import asyncio
import json
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from backend.vision_service import VisionService


vision_service = VisionService(int(os.getenv("VISIONFIT_CAMERA_INDEX", "0")))


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await asyncio.to_thread(vision_service.shutdown)


app = FastAPI(title="VisionFit Local Coach", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "visionfit",
        "camera_index": str(vision_service.camera_index),
    }


@app.get("/api/video_feed")
async def video_feed() -> StreamingResponse:
    async def stream() -> AsyncIterator[bytes]:
        last_frame: bytes | None = None
        while True:
            frame = vision_service.latest_jpeg()
            if frame is not None and frame is not last_frame:
                last_frame = frame
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
            await asyncio.sleep(0.025)

    return StreamingResponse(
        stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-store", "Pragma": "no-cache"},
    )


@app.websocket("/ws")
async def workout_socket(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        await websocket.send_json({"type": "state", **vision_service.snapshot()})
        while True:
            try:
                raw_message = await asyncio.wait_for(websocket.receive_text(), timeout=0.2)
            except TimeoutError:
                raw_message = ""

            if raw_message:
                try:
                    command = json.loads(raw_message)
                    if not isinstance(command, dict):
                        raise ValueError("Commands must be JSON objects.")
                    outcome = await asyncio.to_thread(vision_service.command, command)
                except (json.JSONDecodeError, ValueError) as error:
                    outcome = {"ok": False, "message": str(error)}
                await websocket.send_json({"type": "command_result", **outcome})

            await websocket.send_json({"type": "state", **vision_service.snapshot()})
    except WebSocketDisconnect:
        pass