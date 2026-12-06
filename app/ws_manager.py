from fastapi import WebSocket
from collections import defaultdict
import asyncio

class WSManager:
    def __init__(self):
        self.chats: dict[int, set[WebSocket]] = defaultdict(set)
        self.user_of: dict[WebSocket, int] = {}
        self.lock = asyncio.Lock()

    async def connect(self, chat_id: int, ws: WebSocket, user_id: int):
        await ws.accept()
        async with self.lock:
            self.chats[chat_id].add(ws)
            self.user_of[ws] = user_id

    def disconnect(self, chat_id: int, ws: WebSocket):
        self.chats[chat_id].discard(ws)
        self.user_of.pop(ws, None)

    async def broadcast(self, chat_id: int, payload: dict, exclude_user: int | None = None):
        dead = []
        for ws in list(self.chats[chat_id]):
            if exclude_user and self.user_of.get(ws) == exclude_user:
                continue
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(chat_id, ws)

manager = WSManager()
