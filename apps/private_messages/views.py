from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseBadRequest
from django.views import View
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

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

    def get(self, request, *args, **kwargs):
        available_chats = self.model.objects.filter(
            Q(participant_one=request.user)
            | Q(participant_two=request.user)
        )

        chat = get_object_or_404(
            available_chats,
            pk=kwargs['pk'],
        )

        chat_messages = (
            chat.messages
            .select_related('sender')
            .order_by('created_at', 'pk')
        )

        return render(
            request,
            'private_messages/chat_detail.html',
            {
                'chat': chat,
                'chat_messages': chat_messages,
            },
        )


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

