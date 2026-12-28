from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseBadRequest
from django.views import View
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView

from apps.private_messages.forms import MessageForm
from apps.private_messages.models import Chat, MessageImage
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
                'form': MessageForm(),
            },
        )


class ChatListView(LoginRequiredMixin, ListView):
    model = Chat
    template_name = 'users/chats.html'
    context_object_name = 'chats'

    def get_queryset(self):
        return Chat.objects.filter(
            Q(participant_one=self.request.user)
            | Q(participant_two=self.request.user)
        ).select_related(
            'participant_one',
            'participant_two',
        ).order_by('-updated_at', '-pk')


class ChatDeleteView(LoginRequiredMixin, View):
    pass


class MessageCreateView(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        available_chats = Chat.objects.filter(
            Q(participant_one=request.user)
            | Q(participant_two=request.user)
        )

        chat = get_object_or_404(
            available_chats,
            pk=kwargs['chat_id'],
        )

        if chat.participant_one_id == request.user.pk:
            recipient_id = chat.participant_two_id
        else:
            recipient_id = chat.participant_one_id

        if recipient_id is None:
            return HttpResponseBadRequest(
                'Нельзя отправить сообщение удалённому пользователю'
            )

        form = MessageForm(request.POST, request.FILES) # Поскольку файлы находятся в request.FILES, это тоже передавать в форму
        if not form.is_valid():
            return HttpResponseBadRequest('\n'.join(
                error for errors in form.errors.values() for error in errors
            ))

        message = form.save(commit=False)
        message.chat = chat
        message.sender = request.user
        message.recipient_id = recipient_id
        message.save()

        for position, image in enumerate(form.cleaned_data.get('images', [])):
            MessageImage.objects.create(
                message=message,
                image=image,
                position=position,
            )

        chat.save(update_fields=['updated_at'])

        return redirect(
            'private_messages:chat_detail',
            pk=chat.pk,
        )


class MessageUpdateView(LoginRequiredMixin, View):
    pass


class MessageDeleteView(LoginRequiredMixin, View):
    pass

