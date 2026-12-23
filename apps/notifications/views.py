from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.views import View
from django.views.generic import ListView

import json

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Notification
from .services import normalize_notification_updates, update_notifications_read_status


class ReadNotificationListView(LoginRequiredMixin, ListView):
    # атрибуты класса:
    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications' # Задаёт имя переменной со списком в шаблоне

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user,
            is_read=True
        ).order_by('-created_at')


class UnreadNotificationListView(LoginRequiredMixin, ListView):
    # атрибуты класса:
    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications' # Задаёт имя переменной со списком в шаблоне

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user,
            is_read=False
        ).order_by('-created_at')


class NotificationUnreadCountView(LoginRequiredMixin, View):
    http_method_names = ["get"]

    def get(self, request, *args, **kwargs):
        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False,
        ).count()

        return JsonResponse({"unread_count": unread_count})


class NotificationReadBulkView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body) # json.loads() преобразует JSON в Python-объект
            updates = payload.get("updates") if isinstance(payload, dict) else None
            normalized = normalize_notification_updates(updates)
        except (ValueError, TypeError):
            return JsonResponse({"success": False}, status=400)

        try:
            update_notifications_read_status(
                user=request.user,
                updates=normalized,
            )
        except Notification.DoesNotExist:
            return JsonResponse({"success": False}, status=404)

        return JsonResponse({"success": True})


class NotificationReadView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        try:
            update_notifications_read_status(
                user=request.user,
                updates=[(pk, True)],
            )
        except Notification.DoesNotExist:
            return JsonResponse({"success": False}, status=404)

        return JsonResponse({"is_read": True})
