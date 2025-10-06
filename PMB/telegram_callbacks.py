import asyncio
import json
import aiohttp
import os
from telethon import TelegramClient, events
from datetime import datetime

# ==== Настройки Telegram API ====
API_ID = 24733634
API_HASH = "553319645d024ed8353cb482a98f23f1"

# ==== Настройка callback URL ====
CALLBACK_URL = "https://aitut.ru/?controller=custom&method=bot&type=callback"

# ==== Папка с сессиями аккаунтов ====
SESSIONS_DIR = "PMB_App/sessions"


async def send_callback(chat_id: int, history: list):
    """Отправляет POST-запрос с историей сообщений"""
    async with aiohttp.ClientSession() as session:
        payload = {
            "chat_id": chat_id,
            "history": json.dumps(history, ensure_ascii=False)
        }
        try:
            async with session.post(CALLBACK_URL, data=payload) as resp:
                print(f"📤 Callback → {CALLBACK_URL} [{resp.status}]")
                if resp.status != 200:
                    text = await resp.text()
                    print(f"⚠️ Ответ сервера: {text}")
        except Exception as e:
            print(f"❌ Ошибка при POST: {e}")


async def get_chat_history(client: TelegramClient, chat_id: int, limit: int = 20):
    """Возвращает последние N сообщений из лички в виде списка словарей"""
    messages = []
    async for msg in client.iter_messages(chat_id, limit=limit):
        messages.append({
            "id": msg.id,
            "from_me": msg.out,
            "sender_id": msg.sender_id,
            "date": msg.date.strftime("%Y-%m-%d %H:%M:%S"),
            "message": msg.message or "",
        })
    messages.reverse()
    return messages


async def monitor_account(session_path: str):
    """Мониторинг входящих сообщений на конкретном аккаунте"""
    print(f"🟢 Запуск клиента {session_path}")

    client = TelegramClient(session_path, API_ID, API_HASH)
    await client.start()

    @client.on(events.NewMessage(incoming=True))
    async def handler(event):
        try:
            if event.is_private:
                chat_id = event.sender_id
                print(f"📩 Новое сообщение от {chat_id}")

                # Получаем историю сообщений
                history = await get_chat_history(client, chat_id)

                # Отправляем callback
                await send_callback(chat_id, history)
        except Exception as e:
            print(f"❌ Ошибка при обработке входящего сообщения: {e}")

    await client.run_until_disconnected()


async def main():
    """Запускает всех клиентов из папки sessions"""
    print("🚀 Запуск Telegram callback listener...")
    tasks = []

    if not os.path.exists(SESSIONS_DIR):
        print(f"⚠️ Папка {SESSIONS_DIR} не найдена.")
        return

    for file in os.listdir(SESSIONS_DIR):
        if file.endswith(".session"):
            session_path = os.path.join(SESSIONS_DIR, file)
            tasks.append(asyncio.create_task(monitor_account(session_path)))

    if not tasks:
        print("⚠️ Нет активных .session файлов для мониторинга.")
        return

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
