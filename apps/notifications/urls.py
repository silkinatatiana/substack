from django.urls import path

from . import views

app_name = 'notifications'

urlpatterns = [
    path('unread-count/', views.notification_unread_count, name='unread_count'),
    path('read/', views.notification_read_bulk, name='read_bulk'),
    path('<int:pk>/read/', views.notification_read, name='read'),
    path('', views.notification_list, name='list'),
]
