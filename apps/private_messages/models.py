from django.db import models
from django.urls import reverse

from django.conf import settings

from apps.users.models import TimeStampedModel


class Chat(TimeStampedModel):
    participant_one = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='chats_as_participant_one',
    )

    participant_two = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='chats_as_participant_two',
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(
                participant_one=models.F('participant_two')),
                name='chat_myself'
            ),
            models.UniqueConstraint(
                fields=['participant_one', 'participant_two'],
                name='chat_unique_participants',
            ),
        ]


class Message(TimeStampedModel):
    text = models.TextField(verbose_name='Текст сообщения')
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sent_messages',
        verbose_name='Отправитель',
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='received_messages',
        verbose_name='Получатель',
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('sent', 'Отправлено'),
            ('read', 'Прочитано'),
            ('deleted', 'Удалено'),
        ],
        default='sent',
    )

    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
    )

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        indexes = [
            models.Index(
                fields=['sender', 'recipient', '-created_at'],
                name='msg_sender_recipient_date_idx',
            ),
            models.Index(
                fields=['recipient', 'sender', '-created_at'],
                name='msg_recipient_sender_date_idx',
            ),
            models.Index(
                fields=['chat', '-created_at'],
                name='msg_chat_created_idx',
            ),
        ]

    def get_absolute_url(self):
        return reverse(
            'private_messages:chat_detail',
            kwargs={'pk': self.chat_id},
        )


class MessageImage(TimeStampedModel):
    image = models.ImageField(blank=True, null=True, upload_to='images/messages/', verbose_name='Изображение')
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='images', verbose_name='Сообщение')
    position = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'
        ordering = ['position', 'created_at']

    def __str__(self):
        return f"Изображение для {self.message}"