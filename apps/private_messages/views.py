from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views import View


# Классы чатов: удалить чат, показать чат с сообщениями, показать все чаты в каждом из которых будет отображаться последнее сообщение
# Классы сообщений: создать и отправить сообщение, отредактировать сообщение, удалить сообщение, показать сообщение в чате
# Добавить счетчик непрочитанных по аналогии с уведомлениями и добавить сообщения в уведомления


class ChatCreateView(LoginRequiredMixin, View):
    pass


class ChatDetailView(LoginRequiredMixin, View):
    pass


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

