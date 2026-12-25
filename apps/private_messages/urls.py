from django.urls import path

from . import views


app_name = "private_messages"

urlpatterns = (
    path("chat_create/<int:user_id>/", views.ChatCreateView.as_view(), name="chat_create"),
    path("<int:pk>/chat_detail/", views.ChatDetailView.as_view(), name="chat_detail"),
    path("chat_list/", views.ChatListView.as_view(), name="chat_list"),
    path("<int:pk>/chat_delete/", views.ChatDeleteView.as_view(), name="chat_delete"),
    path("<int:chat_id>/message_create/", views.MessageCreateView.as_view(), name="message_create"),
    path("<int:pk>/message_edit/", views.MessageUpdateView.as_view(), name="message_edit"),
    path("<int:pk>/message_delete/", views.MessageDeleteView.as_view(), name="message_delete"),

)