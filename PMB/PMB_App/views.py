import os
import asyncio
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from telethon import TelegramClient
from PMB_App.models import Account

# ==== Настройки Telegram API ====
API_ID = 24733634
API_HASH = "553319645d024ed8353cb482a98f23f1"
SESSIONS_DIR = "PMB_App/sessions"


# ===== Асинхронная функция =====
async def send_message_async(account_phone: str, chat_id: int, message: str):
    """Асинхронная отправка сообщения по chat_id"""
    session_path = os.path.join(SESSIONS_DIR, f"{account_phone}.session")
    if not os.path.exists(session_path):
        return f"❌ Нет файла сессии для {account_phone}"

    client = TelegramClient(session_path, API_ID, API_HASH)
    await client.connect()

    if not await client.is_user_authorized():
        await client.disconnect()
        return f"⚠️ Аккаунт {account_phone} не авторизован"

    try:
        await client.send_message(chat_id, message, parse_mode="html")
        response_text = f"✅ Сообщение отправлено пользователю с chat_id={chat_id}"
    except Exception as e:
        response_text = f"❌ Ошибка при отправке: {e}"

    await client.disconnect()
    return response_text


# ===== API endpoint =====
class SendMessageAPI(APIView):
    """
    POST /api/send-message/
    Отправка сообщения через Telethon

    Тело запроса (JSON):
    {
        "account_phone": "+79626104244",
        "chat_id": 123456789,
        "message": "Привет 👋"
    }
    """

    def post(self, request):
        account_phone = request.data.get("account_phone")
        chat_id = request.data.get("chat_id")
        message = request.data.get("message")

        if not all([account_phone, chat_id, message]):
            return Response(
                {"error": "Поля account_phone, chat_id и message обязательны"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Проверяем наличие аккаунта
        if not Account.objects.filter(phone=account_phone, is_active=True).exists():
            return Response(
                {"error": f"Аккаунт {account_phone} не найден или неактивен"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Проверяем тип chat_id
        try:
            chat_id = int(chat_id)
        except ValueError:
            return Response(
                {"error": "chat_id должен быть числом"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Запускаем Telethon
        try:
            result = asyncio.run(send_message_async(account_phone, chat_id, message))
        except Exception as e:
            result = f"❌ Ошибка выполнения: {e}"

        return Response({"result": result})
