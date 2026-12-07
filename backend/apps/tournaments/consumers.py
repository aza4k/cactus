import json
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import TournamentLobby, TournamentMessage
from .views import serialize_lobby


class TournamentLobbyConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            await self.close(code=4401)
            return

        self.code = self.scope["url_route"]["kwargs"]["code"].upper()
        allowed = await self._is_participant(user)
        if not allowed:
            await self.close(code=4403)
            return

        self.group_name = f"lobby_{self.code}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        state = await self._get_lobby_state(user)
        if state:
            await self.send(text_data=json.dumps({"type": "lobby_snapshot", "lobby": state}))

    async def disconnect(self, _close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            return
        try:
            payload = json.loads(text_data)
        except (ValueError, TypeError):
            return
        if not isinstance(payload, dict):
            return

        if payload.get("action") == "chat":
            content = str(payload.get("content", "")).strip()
            if content:
                ok = await self._append_chat(user, content)
                if ok:
                    await self.channel_layer.group_send(
                        self.group_name,
                        {"type": "broadcast_lobby", "lobby": {"code": self.code, "refresh_needed": True}},
                    )

    async def broadcast_lobby(self, event):
        await self.send(text_data=json.dumps({"type": "lobby_update", "lobby": event["lobby"]}))

    @database_sync_to_async
    def _is_participant(self, user) -> bool:
        lobby = TournamentLobby.objects.filter(code=self.code).first()
        if not lobby:
            return False
        uname = user.display_name or user.username
        return lobby.participants.filter(user=user).exists() or lobby.participants.filter(username=uname).exists()

    @database_sync_to_async
    def _get_lobby_state(self, user):
        lobby = TournamentLobby.objects.filter(code=self.code).first()
        if not lobby:
            return None
        uname = user.display_name or user.username
        lang = getattr(user, "language", "ru") or "ru"
        return serialize_lobby(lobby, viewer_username=uname, lang=lang)

    @database_sync_to_async
    def _append_chat(self, user, content: str) -> bool:
        lobby = TournamentLobby.objects.filter(code=self.code).first()
        if not lobby:
            return False
        sender = user.display_name or user.username
        if not lobby.participants.filter(username=sender).exists():
            return False
        TournamentMessage.objects.create(lobby=lobby, sender_name=sender, content=content[:300])
        return True
