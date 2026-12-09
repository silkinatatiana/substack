from django.contrib.auth.decorators import login_required
import json

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET, require_POST

from .models import Notification


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'notifications/notification_list.html', {
        'notifications': notifications,
    })


@login_required
@require_GET
def notification_unread_count(request):
    unread_count = Notification.objects.filter(
        user=request.user, is_read=False,
    ).count()
    return JsonResponse({'unread_count': unread_count})


@login_required
@require_POST
def notification_read_bulk(request):
    try:
        payload = json.loads(request.body)
        updates = payload.get('updates') if isinstance(payload, dict) else None
        if not isinstance(updates, list) or not updates:
            raise ValueError
        normalized = []
        for update in updates:
            if not isinstance(update, dict) or type(update.get('is_read')) is not bool:
                raise ValueError
            pk = update.get('id')
            if isinstance(pk, bool) or not isinstance(pk, (str, int)):
                raise ValueError
            normalized.append((int(pk), update['is_read']))
    except (ValueError, TypeError):
        return JsonResponse({'success': False}, status=400)

    with transaction.atomic():
        owned = Notification.objects.filter(user=request.user, pk__in=[pk for pk, _ in normalized])
        if owned.count() != len({pk for pk, _ in normalized}):
            return JsonResponse({'success': False}, status=404)
        for pk, read in normalized:
            owned.filter(pk=pk).update(is_read=read)
    return JsonResponse({'success': True})


@login_required
@require_POST
def notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    Notification.objects.filter(pk=notification.pk).update(is_read=True)
    return JsonResponse({'is_read': True})

# TODO оставить одну ручку и перевести в cbv
