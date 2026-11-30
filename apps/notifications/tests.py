from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Notification


class NotificationReadTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='reader')
        self.other = get_user_model().objects.create_user(username='other')
        self.notification = Notification.objects.create(
            user=self.user, author=self.other, type='new_post', text='New post', link_to='/posts/',
        )
        self.client.force_login(self.user)

    def test_bulk_applies_selected_read_states(self):
        response = self.client.post(reverse('notifications:read_bulk'), {
            'updates': [{'id': str(self.notification.pk), 'is_read': True}],
        }, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_bulk_rejects_other_users_notifications_without_partial_update(self):
        foreign = Notification.objects.create(
            user=self.other, author=self.user, type='new_post', text='Private', link_to='/posts/',
        )
        response = self.client.post(reverse('notifications:read_bulk'), {
            'updates': [{'id': n.pk, 'is_read': True} for n in (self.notification, foreign)],
        }, content_type='application/json')
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Notification.objects.filter(is_read=True).exists())

    def test_bulk_rejects_invalid_state(self):
        response = self.client.post(reverse('notifications:read_bulk'), {
            'updates': [{'id': self.notification.pk, 'is_read': 'false'}],
        }, content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_open_marks_notification_read(self):
        response = self.client.post(reverse('notifications:read', args=[self.notification.pk]))
        self.assertEqual(response.json(), {'is_read': True})
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_get_cannot_change_read_state(self):
        response = self.client.get(reverse('notifications:read', args=[self.notification.pk]))
        self.assertEqual(response.status_code, 405)
