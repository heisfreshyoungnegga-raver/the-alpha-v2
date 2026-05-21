import json
import logging
from typing import Any

import websockets


class WebSocketServer:
    def __init__(self, config: Any) -> None:
        self._host = "127.0.0.1"
        self._port = config.ws_port
        self._server: Any = None
        self._clients: set[Any] = set()
        self._running = False
        self._relay_agent: Any = None
        self._voice_pipeline: Any = None

    def set_relay_agent(self, relay: Any) -> None:
        self._relay_agent = relay

    def set_voice_pipeline(self, voice: Any) -> None:
        self._voice_pipeline = voice

    async def start(self) -> None:
        try:
            self._running = True
            self._server = await websockets.serve(
                self._handle_client,
                self._host,
                self._port,
            )
            logging.info(f"WebSocket server started on ws://{self._host}:{self._port}")
        except OSError:
            logging.warning(f"Port {self._port} in use, WebSocket server not started")
            self._running = False

    async def _handle_client(self, websocket: Any) -> None:
        self._clients.add(websocket)
        try:
            async for message in websocket:
                await self._process_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self._clients.discard(websocket)

    async def _process_message(self, websocket: Any, message: str) -> None:
        try:
            data = json.loads(message)
            msg_type = data.get("type", "")
            if msg_type == "command":
                text = data.get("text", "")
                if self._relay_agent:
                    result = await self._relay_agent.process_command(text)
                    await self._send(websocket, {"type": "response", "data": result})
            elif msg_type == "ping":
                await self._send(websocket, {"type": "pong"})
            elif msg_type == "get_state":
                if self._relay_agent:
                    state = await self._relay_agent.get_state()
                    await self._send(websocket, {"type": "state", "data": state})
            else:
                await self._send(websocket, {"type": "error", "data": f"Unknown type: {msg_type}"})
        except json.JSONDecodeError:
            await self._send(websocket, {"type": "error", "data": "Invalid JSON"})

    async def _send(self, websocket: Any, data: dict[str, Any]) -> None:
        try:
            await websocket.send(json.dumps(data))
        except websockets.exceptions.ConnectionClosed:
            self._clients.discard(websocket)

    async def broadcast(self, event: str, data: dict[str, Any]) -> None:
        message = json.dumps({"type": event, "data": data})
        dead = set()
        for client in self._clients:
            try:
                await client.send(message)
            except websockets.exceptions.ConnectionClosed:
                dead.add(client)
        self._clients -= dead

    async def stop(self) -> None:
        self._running = False
        if self._server:
            self._server.close()
            await self._server.wait_closed()
        for client in self._clients:
            await client.close()
