import asyncio
import json
import aiohttp
import os
from telethon import TelegramClient, events
from datetime import datetime
from telethon.tl.types import SendMessageTypingAction

# ==== Настройки Telegram API ====
API_ID = 24733634
API_HASH = "553319645d024ed8353cb482a98f23f1"

# ==== Callback URL ====
CALLBACK_URL = "https://aitut.ru/?controller=custom&method=bot&type=callback"

# ==== Папка с сессиями ====
SESSIONS_DIR = "PMB_App/sessions"

# ==== ID канала/чата для уведомлений ====
# Можно использовать @username канала или его numeric ID (например, -100123456789)
ADMIN_CHANNEL_ID = -1003105082221  # 👈 замени на свой ID канала

# ==== Глобальное хранилище клиентов ====
ACTIVE_CLIENTS = {}


# ======= Асинхронная отправка POST =======
async def send_callback(client: TelegramClient, chat_id: int, history: list):
    async with aiohttp.ClientSession() as session:
        payload = {"chat_id": chat_id, "history": history}
        try:
            if not client or not client.is_connected():
                print("⚠️ Клиент неактивен, сообщение не отправлено")
                return

            async with client.action(chat_id, SendMessageTypingAction()):
                async with session.post(CALLBACK_URL, json=payload) as resp:
                    print(f"📤 Callback → {CALLBACK_URL} [{resp.status}]")
                    text = await resp.text()
                    if resp.status != 200:
                        print(f"⚠️ Ответ сервера: {text}")
                        return

                    print(text)
                    data = json.loads(text)

                    sent_msg = await client.send_message(
                        data["chat_id"],
                        data["message"],
                        parse_mode="html"
                    )

                    # Отправляем информацию в канал-лог
                    await notify_admin_channel(
                        client,
                        chat_id,
                        history[-1]["message"],
                        data["message"]
                    )

        except Exception as e:
            print(f"❌ Ошибка при POST: {e}")


# ======= Уведомление в канал =======
async def notify_admin_channel(client: TelegramClient, chat_id: int, user_message: str, bot_reply: str):
    try:
        user = await client.get_entity(chat_id)
        user_info = f"<b>📩 Новое сообщение</b>\n\n"
        user_info += f"<b>ChatID:</b> <code>{chat_id}</code>\n"
        if getattr(user, 'first_name', None):
            user_info += f"<b>Имя:</b> {user.first_name}\n"
        if getattr(user, 'last_name', None):
            user_info += f"<b>Фамилия:</b> {user.last_name}\n"
        if getattr(user, 'username', None):
            user_info += f"<b>Username:</b> @{user.username}\n"

        user_info += f"\n<b>Сообщение:</b> {user_message}"
        user_info += f"\n<b>Ответ бота:</b> {bot_reply}"

        await client.send_message(ADMIN_CHANNEL_ID, user_info, parse_mode="html")

    except Exception as e:
        print(f"⚠️ Ошибка при отправке уведомления в канал: {e}")


# ======= Получение истории =======
async def get_chat_history(client: TelegramClient, chat_id: int, limit: int = 20):
    messages = []
    try:
        async for msg in client.iter_messages(chat_id, limit=limit):
            messages.append({
                "id": msg.id,
                "from_me": msg.out,
                "sender_id": msg.sender_id,
                "date": msg.date.strftime("%Y-%m-%d %H:%M:%S"),
                "message": msg.message or "",
            })
    except Exception as e:
        print(f"⚠️ Ошибка при получении истории: {e}")

    messages.reverse()
    return messages


# ======= Мониторинг конкретного клиента =======
async def monitor_account(phone: str, session_path: str):
    print(f"🟢 Запуск клиента: {phone}")
    client = TelegramClient(session_path, API_ID, API_HASH, connection_retries=None)
    ACTIVE_CLIENTS[phone] = client

    while True:
        try:
            await client.connect()
            if not await client.is_user_authorized():
                print(f"⚠️ {phone} не авторизован.")
                return

            @client.on(events.NewMessage(incoming=True))
            async def handler(event):
                try:
                    if event.is_private:
                        chat_id = event.sender_id
                        print(f"📩 Сообщение от {chat_id}")

                        history = await get_chat_history(client, chat_id)
                        last_message = history[-1]['message']
                        print(last_message)

                        await client.send_read_acknowledge(chat_id)

                        if last_message.strip() == '/start':
                            async with client.action(event.chat_id, SendMessageTypingAction()):
                                await asyncio.sleep(2)
                            reply_text = (
                                'Привет, меня зовут Кривов Владимир!\n'
                                'Хочешь я бесплатно продвину твой сайт?'
                            )
                            await client.send_message(chat_id, reply_text, parse_mode="html")

                            # Уведомление в канал
                            await notify_admin_channel(client, chat_id, last_message, reply_text)
                        else:
                            await send_callback(client, chat_id, history)

                except Exception as e:
                    print(f"❌ Ошибка при обработке сообщения ({phone}): {e}")

            await client.run_until_disconnected()

        except Exception as e:
            print(f"⚠️ Ошибка клиента {phone}: {e}")
            print("🔁 Переподключение через 5 сек...")
            await asyncio.sleep(5)
        finally:
            if client.is_connected():
                await client.disconnect()


# ======= Главная функция =======
async def main():
    print("🚀 Запуск Telegram callback listener...")
    if not os.path.exists(SESSIONS_DIR):
        print(f"⚠️ Папка {SESSIONS_DIR} не найдена.")
        return

    tasks = []
    for file in os.listdir(SESSIONS_DIR):
        if file.endswith(".session"):
            session_path = os.path.join(SESSIONS_DIR, file)
            phone = os.path.splitext(file)[0]
            if phone in ACTIVE_CLIENTS:
                print(f"⚠️ Сессия {phone} уже запущена — пропуск")
                continue
            tasks.append(asyncio.create_task(monitor_account(phone, session_path)))

    if not tasks:
        print("⚠️ Нет активных .session файлов.")
        return

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 Остановка всех клиентов...")
        for phone, client in ACTIVE_CLIENTS.items():
            if client.is_connected():
                asyncio.run(client.disconnect())
