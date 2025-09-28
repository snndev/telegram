import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from .models import Chat, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"

        self.chat = await self.get_or_create_chat(self.room_name)
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        # Eski xabarlarni yuborish
        messages = await self.get_messages(self.chat)
        for msg in messages:
            await self.send(text_data=json.dumps({
                "message": msg["text"],
                "audio": msg.get("audio"),
                "username": msg["sender__username"],
                "first_name": msg["sender__first_name"],
                "last_name": msg["sender__last_name"],
                "created_at": msg["created_at"].isoformat() if msg["created_at"] else None,
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message", "").strip()
        audio = data.get("audio")  # Base64 yoki URL

        if not message and not audio:
            return

        user = self.scope["user"] if self.scope["user"].is_authenticated else None
        username = user.username if user else "Anonim"
        first_name = user.first_name if user else "Anonim"
        last_name = user.last_name if user else ""

        # Xabarni saqlash
        created_at = timezone.now()
        if user:
            await self.save_message(self.chat, user, message, audio, created_at)

        # Guruhga yuborish
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "audio": audio,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "created_at": created_at.isoformat(),
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    # ==== DATABASE FUNKSIYALAR ====
    @database_sync_to_async
    def get_or_create_chat(self, room_name):
        chat, _ = Chat.objects.get_or_create(name=room_name)
        return chat

    @database_sync_to_async
    def save_message(self, chat, user, text, audio=None, created_at=None):
        return Message.objects.create(
            chat=chat,
            sender=user,
            text=text,
            audio=audio,
            created_at=created_at or timezone.now()
        )

    @database_sync_to_async
    def get_messages(self, chat):
        return list(
            chat.messages.order_by("created_at").values(
                "sender__username",
                "sender__first_name",
                "sender__last_name",
                "text",
                "audio",
                "created_at",
            )
        )
