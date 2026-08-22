import json
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message, Room


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.user = self.scope["user"]

        if not self.user.is_authenticated:
            await self.close()
            return

        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.room_group_name = f"chat_{self.room_id}"

        await self.channel_layer.group_add(
            self.room_group_name, self.channel_name
        )
        await self.accept()
        await self.set_user_online(True)

    async def disconnect(self, close_code):
        if hasattr(self, "user") and self.user.is_authenticated:
            await self.set_user_online(False)

        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name, self.channel_name
            )

    async def receive(self, text_data):
        data = json.loads(text_data)

        if data.get("type") == "ping":
            return

        message = data.get("message", "").strip()
        if message:
            msg_data = await self.save_message(message)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "message": msg_data["content"],
                    "username": msg_data["username"],
                    "timestamp": msg_data["timestamp"],
                    "image_url": msg_data["image_url"],
                    "video_url": msg_data["video_url"],
                },
            )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "message": event.get("message", ""),
                    "username": event.get("username", ""),
                    "timestamp": event.get("timestamp", ""),
                    "image_url": event.get("image_url"),
                    "video_url": event.get("video_url"),
                }
            )
        )

    @database_sync_to_async
    def set_user_online(self, is_online):
        if hasattr(self.user, "profile"):
            profile = self.user.profile
            profile.is_online = is_online
            profile.save()

    @database_sync_to_async
    def save_message(self, message):
        room = Room.objects.get(id=self.room_id)
        msg_obj = Message.objects.create(
            sender=self.user, room=room, content=message
        )

        # Image va Video maydonlarini xavfsiz olish (ValueError oldini oladi)
        image_url = None
        if hasattr(msg_obj, 'image') and msg_obj.image:
            try:
                image_url = msg_obj.image.url
            except ValueError:
                image_url = None

        video_url = None
        if hasattr(msg_obj, 'video') and msg_obj.video:
            try:
                video_url = msg_obj.video.url
            except ValueError:
                video_url = None

        return {
            "content": msg_obj.content,
            "username": self.user.username,
            "timestamp": msg_obj.timestamp.strftime("%H:%M"),
            "image_url": image_url,
            "video_url": video_url,
        }


class NotificationConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.user = self.scope["user"]

        if not self.user.is_authenticated:
            await self.close()
            return

        self.user_group_name = f"user_{self.user.id}"

        await self.channel_layer.group_add(
            self.user_group_name, self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "user_group_name"):
            await self.channel_layer.group_discard(
                self.user_group_name, self.channel_name
            )

    async def new_group_created(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "type": "new_group",
                    "group_id": event["group_id"],
                    "group_name": event["group_name"],
                }
            )
        )