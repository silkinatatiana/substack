from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.views import View

from apps.private_messages.models import Chat
from apps.users.forms import User


class ChatCreateView(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        current_user = request.user
        recipient = get_object_or_404(User, pk=kwargs['user_id'])

        if current_user.pk == recipient.pk:
            return HttpResponseBadRequest('Нельзя создать чат с собой')

        first_user, second_user = sorted(
            [current_user, recipient],
            key=lambda user: user.pk,
        )

        chat, created = Chat.objects.get_or_create(
            participant_one=first_user,
            participant_two=second_user,
            defaults={
                'participant_one_name': first_user.get_username(),
                'participant_two_name': second_user.get_username(),
            },
        )

        return redirect('private_messages:chat_detail', pk=chat.pk)


class ChatDetailView(LoginRequiredMixin, View):
    model = Chat


class ChatListView(LoginRequiredMixin, View):
    pass


class ChatDeleteView(LoginRequiredMixin, View):
    pass


class MessageCreateView(LoginRequiredMixin, View):
    pass


class MessageUpdateView(LoginRequiredMixin, View):
    pass


class MessageDeleteView(LoginRequiredMixin, View):
    pass

