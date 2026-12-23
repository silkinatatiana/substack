from django.urls import path

from . import views

app_name = 'notifications'

urlpatterns = [
    path("unread-count/", views.NotificationUnreadCountView.as_view(), name="unread_count"),
    path("read/", views.NotificationReadBulkView.as_view(), name="read_bulk"),
    path("<int:pk>/read/", views.NotificationReadView.as_view(), name="read"),
    path('unread_list', views.UnreadNotificationListView.as_view(), name='unread_list'), # as_view() — метод, который создаёт вызываемый обработчик для URL. При каждом запросе он создаёт новый экземпляр выбранного класса.
    path('read_list', views.ReadNotificationListView.as_view(), name='read_list'),
]
