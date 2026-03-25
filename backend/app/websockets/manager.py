import json
import logging
from fastapi import WebSocket
from typing import Optional

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time game updates."""

    def __init__(self):
        # game_id -> {player_id: websocket}
        self.connections: dict[str, dict[str, WebSocket]] = {}

    async def connect(self, websocket: WebSocket, game_id: str, player_id: str):
        await websocket.accept()
        if game_id not in self.connections:
            self.connections[game_id] = {}
        self.connections[game_id][player_id] = websocket
        logger.info(f"Player {player_id} connected to game {game_id}")

    def disconnect(self, game_id: str, player_id: str):
        if game_id in self.connections:
            self.connections[game_id].pop(player_id, None)
            if not self.connections[game_id]:
                del self.connections[game_id]
        logger.info(f"Player {player_id} disconnected from game {game_id}")

    async def send_to_player(self, game_id: str, player_id: str, data: dict):
        ws = self.connections.get(game_id, {}).get(player_id)
        if ws:
            await ws.send_json(data)

    async def broadcast_to_game(self, game_id: str, data: dict, exclude: Optional[str] = None):
        connections = self.connections.get(game_id, {})
        for pid, ws in connections.items():
            if pid != exclude:
                try:
                    await ws.send_json(data)
                except Exception:
                    logger.warning(f"Failed to send to player {pid}")

    async def send_game_state(self, game_id: str, game_state: dict):
        await self.broadcast_to_game(game_id, {
            "type": "game_state",
            "data": game_state,
        })

    async def send_move(self, game_id: str, move_data: dict, player_id: Optional[str] = None):
        await self.broadcast_to_game(game_id, {
            "type": "move",
            "data": move_data,
        }, exclude=player_id)


ws_manager = ConnectionManager()
