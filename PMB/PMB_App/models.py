from django.db import models


class PhoneBase(models.Model):
    """База телефонов для рассылок"""
    phone = models.CharField(max_length=20, unique=True, verbose_name="Номер телефона")
    name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Имя")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    is_blacklisted = models.BooleanField(default=False, verbose_name="В ЧС")
    
    is_tester = models.BooleanField(default=False, verbose_name="Тестовый номер")
    
    is_contact = models.BooleanField(default=False, verbose_name="В Базе контактов")

    class Meta:
        verbose_name = "Телефон"
        verbose_name_plural = "База телефонов"
        ordering = ["-added_at"]

    def __str__(self):
        return f"{self.phone} ({'ЧС' if self.is_blacklisted else 'OK'})"


class Account(models.Model):
    """MTProto аккаунты для отправки сообщений"""
    phone = models.CharField(max_length=20, unique=True, verbose_name="Телефон аккаунта")
    password_2fa = models.CharField(
        max_length=128, blank=True, null=True, verbose_name="Пароль 2FA"
    )
    last_login = models.DateTimeField(blank=True, null=True, verbose_name="Дата последнего входа")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    session_file = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Файл сессии (.session)"
    )

    class Meta:
        verbose_name = "Аккаунт Telegram"
        verbose_name_plural = "Аккаунты Telegram"
        ordering = ["phone"]

    def __str__(self):
        return f"{self.phone} ({'Активен' if self.is_active else 'Неактивен'})"
    

class MailingTask(models.Model):
    """Задания на рассылку сообщений"""
    base = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="mailing_tasks",
        verbose_name="Аккаунт на рассылку",
    )
    message = models.TextField(verbose_name="Сообщение для рассылки")
    start_time = models.DateTimeField(verbose_name="Время и дата начала рассылки")
    
    is_started = models.BooleanField(default=False, verbose_name="Начата")
    is_finished = models.BooleanField(default=False, verbose_name="Выполнена")
    
    is_testing = models.BooleanField(default=False, verbose_name="Тестовая рассылка")

    class Meta:
        verbose_name = "Задание на рассылку"
        verbose_name_plural = "Задания на рассылку"
        ordering = ["-start_time"]

    def __str__(self):
        return f"Рассылка для {self.base.phone} — {self.start_time.strftime('%d.%m %H:%M')}"
