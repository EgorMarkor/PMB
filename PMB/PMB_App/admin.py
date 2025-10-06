import os
import asyncio
from django.contrib import admin, messages
from django import forms
from django.utils import timezone
from unfold.admin import ModelAdmin
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from .models import Account, PhoneBase, MailingTask

# ⚙️ Настройки Telegram API
YOUR_API_ID = 24733634  # ← вставь сюда свой
YOUR_API_HASH = "553319645d024ed8353cb482a98f23f1"  # ← сюда свой API hash

SESSIONS_DIR = os.path.join(os.path.dirname(__file__), "sessions")
os.makedirs(SESSIONS_DIR, exist_ok=True)


class AccountForm(forms.ModelForm):
    auth_code = forms.CharField(
        required=False,
        label="Код подтверждения Telegram",
        help_text="Введите код, отправленный в Telegram",
    )

    class Meta:
        model = Account
        fields = "__all__"


@admin.register(Account)
class AccountAdmin(ModelAdmin):
    form = AccountForm
    list_display = ("phone", "last_login", "is_active", "session_file")
    list_filter = ("is_active",)
    search_fields = ("phone",)
    ordering = ("phone",)
    readonly_fields = ("last_login", "session_file")
    icon = "🔑"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        phone = obj.phone
        password = obj.password_2fa or None
        code = form.cleaned_data.get("auth_code")
        session_path = os.path.join(SESSIONS_DIR, f"{phone}.session")

        # Если уже авторизован — пропускаем
        if obj.session_file:
            return

        async def run_auth():
            client = TelegramClient(session_path, YOUR_API_ID, YOUR_API_HASH)
            await client.connect()

            if not await client.is_user_authorized():
                await client.send_code_request(phone)
                messages.info(
                    request,
                    f"📲 Код подтверждения отправлен на {phone}. Введите его и сохраните снова.",
                )

                if not code:
                    await client.disconnect()
                    return

                try:
                    await client.sign_in(phone, code)
                except SessionPasswordNeededError:
                    if password:
                        await client.sign_in(password=password)
                    else:
                        messages.warning(
                            request,
                            "⚠️ Требуется 2FA-пароль, но он не указан.",
                        )

            obj.session_file = f"{phone}.session"
            obj.last_login = timezone.now()
            obj.is_active = True
            obj.save()

            await client.disconnect()
            messages.success(request, f"✅ Аккаунт {phone} успешно авторизован.")

        try:
            # 🧠 Создаём и запускаем event loop вручную
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(run_auth())
        except Exception as e:
            messages.error(request, f"❌ Ошибка авторизации: {e}")
        finally:
            asyncio.set_event_loop(None)



@admin.register(PhoneBase)
class PhoneBaseAdmin(ModelAdmin):
    list_display = ("phone", "name", "added_at", "is_blacklisted")
    list_filter = ("is_blacklisted", "added_at")
    search_fields = ("phone", "name")
    ordering = ("-added_at",)
    list_per_page = 25
    list_editable = ("is_blacklisted",)
    date_hierarchy = "added_at"
    readonly_fields = ("added_at",)
    icon = "📞"  # иконка для красивого отображения в sidebar


@admin.register(MailingTask)
class MailingTaskAdmin(ModelAdmin):
    list_display = ("base", "short_message", "start_time", "is_started", "is_finished")
    list_filter = ("start_time",)
    search_fields = ("message", "base__phone")
    date_hierarchy = "start_time"
    readonly_fields = ()
    icon = "✉️"

    def short_message(self, obj):
        """Сокращённый вид сообщения"""
        return (obj.message[:60] + "...") if len(obj.message) > 60 else obj.message
    short_message.short_description = "Сообщение"
