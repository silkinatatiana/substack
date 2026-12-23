from channels.generic.websocket import AsyncJsonWebsocketConsumer


class NotificationConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        user = self.scope['user']

        if not user.is_authenticated:
            await self.close()
            return

        self.group_name = f'notifications.{user.pk}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )
        print('WEBCOKET')
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            print('CLOSE')
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name,
            )

    async def notification_created(self, event):
        await self.send_json({
            'type': 'notification.created',
            'notification': event['notification'],
        })