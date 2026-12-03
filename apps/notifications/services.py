import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.urls import reverse

from .models import Notification

logger = logging.getLogger(__name__)


def send_notification(notification):
    channel_layer = get_channel_layer()

    try:
        async_to_sync(channel_layer.group_send)(
            f'notifications.{notification.user_id}',
            {
                'type': 'notification.created',
                'notification': {
                    'id': str(notification.pk),
                    'type': notification.type,
                    'text': notification.text,
                    'link_to': notification.link_to,
                    'read_url': reverse('notifications:read', args=[notification.pk]),
                    'is_read': notification.is_read,
                    'created_at': (
                        notification.created_at.isoformat()
                    ),
                },
            },
        )
    except Exception:
        logger.exception(
            'Failed to send notification %s',
            notification.pk,
        )
    else:
        logger.info(
            'Notification %s sent to channel layer',
            notification.pk,
        )


def create_notification(
    user_to,
    user_from,
    notification_type,
    text,
    link,
    post=None,
):
    notification = Notification.objects.create(
        user=user_to,
        author=user_from,
        type=notification_type,
        text=text,
        link_to=link,
        post=post,
    )

    transaction.on_commit(
        lambda: send_notification(notification)
    )

    return notification
