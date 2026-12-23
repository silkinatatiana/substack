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


def normalize_notification_updates(updates):
    if not isinstance(updates, list) or not updates:
        raise ValueError("updates должен быть непустым списком")

    normalized = []

    for update in updates:
        if not isinstance(update, dict):
            raise ValueError("Каждое обновление должно быть словарём")

        if type(update.get("is_read")) is not bool:
            raise ValueError("is_read должен быть bool")

        pk = update.get("id")

        if isinstance(pk, bool) or not isinstance(pk, (str, int)):
            raise ValueError("id должен быть строкой или целым числом")

        normalized.append((int(pk), update["is_read"]))

    return normalized


def update_notifications_read_status(*, user, updates):
    with transaction.atomic():
        ids = {pk for pk, _ in updates}
        owned = Notification.objects.filter(
            user=user,
            pk__in=ids,
        )

        if owned.count() != len(ids):
            raise Notification.DoesNotExist(
                "Не все уведомления найдены у пользователя"
            )

        for pk, read in updates:
            owned.filter(pk=pk).update(is_read=read)