from django.urls import path
from .views import SendMessageAPI

urlpatterns = [
    path("api/send-message/", SendMessageAPI.as_view(), name="send_message_api"),
]
