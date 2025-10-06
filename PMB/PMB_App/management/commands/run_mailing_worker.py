import asyncio
import os
import random
import time
import django
from django.core.management.base import BaseCommand
from django.utils import timezone as dj_timezone
from asgiref.sync import sync_to_async
from telethon import TelegramClient
from telethon.tl.functions.contacts import ImportContactsRequest
from telethon.tl.types import InputPhoneContact
from telethon.errors import FloodWaitError

# === Настройка Django ===
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "your_project.settings")  # ← замени на свой settings.py
django.setup()

from PMB_App.models import MailingTask, Account, PhoneBase

# === Настройки Telegram API ===
API_ID = 24733634
API_HASH = "553319645d024ed8353cb482a98f23f1"


# ============================================
# Асинхронная рассылка сообщений через Telethon
# ============================================
async def send_message_to_phones(account: Account, message: str, is_testing: bool = False):
    """Отправка сообщений по номерам в базе"""
    session_path = f"PMB_App/sessions/{account.phone}.session"

    if not os.path.exists(session_path):
        print(f"[{account.phone}] ❌ Нет файла сессии. Пропуск.")
        return

    client = TelegramClient(session_path, API_ID, API_HASH)
    await client.connect()

    if not await client.is_user_authorized():
        print(f"[{account.phone}] ⚠️ Аккаунт не авторизован.")
        await client.disconnect()
        return

    # ORM-запрос — полностью внутри sync_to_async
    @sync_to_async
    def get_phones():
        qs = PhoneBase.objects.filter(is_blacklisted=False)
        if is_testing:
            qs = qs.filter(is_tester=True)
        else:
            qs = qs.filter(is_tester=False)
        return list(qs.values_list("phone", flat=True))

    phones = await get_phones()

    print(f"[{account.phone}] 🚀 {'Тестовая' if is_testing else 'Обычная'} рассылка ({len(phones)} номеров)")

    sent, failed = 0, 0

    for raw_phone in phones:
        try:
            phone_number = str(raw_phone).strip()
            if not phone_number.startswith("+"):
                phone_number = "+" + phone_number

            print(f"📞 Добавляем контакт {phone_number}")

            result = await client(ImportContactsRequest([
                InputPhoneContact(client_id=0, phone=phone_number, first_name="Temp", last_name="")
            ]))

            sleep_time = random.uniform(5, 12)
            print(f"⏳ Ждём {sleep_time} сек перед отправкой...")
            time.sleep(sleep_time)

            if result.users:
                user = result.users[0]
                try:
                    await client.send_message(user.id, message, parse_mode="html")
                except FloodWaitError as e:
                    print(f"🚫 Flood wait: ждём {e.seconds} сек...")
                    await asyncio.sleep(e.seconds)
                sent += 1
                print(f"✅ Сообщение отправлено → {phone_number}")
            else:
                failed += 1
                print(f"⚠️ Пользователь {phone_number} не найден.")
            sleep_time = random.uniform(5, 12)
            time.sleep(sleep_time)
        except Exception as e:
            failed += 1
            print(f"❌ Ошибка при {raw_phone}: {e}")

    await client.disconnect()
    print(f"[{account.phone}] 📤 Готово. Успешно: {sent}, Ошибок: {failed}")


# ============================================
# Обработка задач рассылки
# ============================================
async def process_task(task: MailingTask):
    """Запуск отдельной рассылки"""

    @sync_to_async
    def get_account():
        return task.base

    account = await get_account()

    print(f"\n🚀 Старт задачи #{task.id} ({'ТЕСТ' if task.is_testing else 'ОБЫЧНАЯ'}) | Аккаунт: {account.phone}")

    await sync_to_async(task.__class__.objects.filter(pk=task.pk).update)(is_started=True)

    await send_message_to_phones(account, task.message, task.is_testing)

    await sync_to_async(task.__class__.objects.filter(pk=task.pk).update)(is_finished=True)

    print(f"✅ Задача #{task.id} завершена.")


# ============================================
# Основной цикл наблюдения
# ============================================
async def task_watcher():
    """Асинхронный цикл проверки новых задач"""
    print("📡 Мониторинг заданий на рассылку запущен...")

    while True:
        now = dj_timezone.now()

        @sync_to_async
        def get_pending_tasks():
            return list(
                MailingTask.objects.filter(
                    is_started=False,
                    is_finished=False,
                    start_time__lte=now,
                )
            )

        pending_tasks = await get_pending_tasks()

        for task in pending_tasks:
            asyncio.create_task(process_task(task))

        await asyncio.sleep(1)


# ============================================
# Django management команда
# ============================================
class Command(BaseCommand):
    """Django management-команда для запуска рассылки"""
    help = "Асинхронный воркер рассылки Telegram сообщений"

    def handle(self, *args, **options):
        print("🚀 Запуск Telegram mailing worker...")
        try:
            asyncio.run(task_watcher())
        except KeyboardInterrupt:
            print("\n🛑 Остановлено пользователем.")
        except Exception as e:
            print(f"❌ Ошибка выполнения: {e}")
