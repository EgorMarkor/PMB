from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def index(request):
    return JsonResponse({"status": "ok", "message": "Telegram MTProto API is running 🚀"})

urlpatterns = [
    path("admin/", admin.site.urls),  # админка Django / Unfold
    path("", include("PMB_App.urls")),  # подключаем все маршруты приложения
]
