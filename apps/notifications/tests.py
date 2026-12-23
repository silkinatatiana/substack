from django.contrib.auth import get_user_model
from django.test import TestCase
from django.template.loader import render_to_string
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

    def test_unread_count_only_includes_current_users_unread_notifications(self):
        Notification.objects.create(
            user=self.user, author=self.other, type='new_post', text='Read post',
            link_to='/posts/', is_read=True,
        )
        Notification.objects.create(
            user=self.other, author=self.user, type='new_post', text='Other user',
            link_to='/posts/',
        )
        url = reverse('notifications:unread_count')
        self.assertEqual(url, '/notifications/unread-count/')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'unread_count': 1})

        self.client.post(reverse('notifications:read', args=[self.notification.pk]))
        self.assertEqual(self.client.get(url).json(), {'unread_count': 0})

    def test_sidebar_counter_uses_unread_count_endpoint(self):
        sidebar = render_to_string('users/includes/sidebar.html', {'user': self.user})
        self.assertIn(f'data-url="{reverse("notifications:unread_count")}"', sidebar)

    def test_unread_count_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('notifications:unread_count'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('users:login')))
