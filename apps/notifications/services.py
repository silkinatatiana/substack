from .models import Notification


def create_notification(user_to, user_from, notification_type, text, link, post=None):
    return Notification.objects.create(
        user=user_to,
        author=user_from,
        type=notification_type,
        text=text,
        link_to=link,
        post=post,
    )