import os
import django
from django.core.management.base import BaseCommand
from PMB_App.models import PhoneBase

# Указываем settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "your_project.settings")  # ← замени на свой settings.py
django.setup()


class Command(BaseCommand):
    help = "Загрузка списка телефонов в базу PhoneBase"

    def add_arguments(self, parser):
        parser.add_argument(
            "file_path",
            type=str,
            help="Путь к .txt файлу со списком телефонов (по одному в строке)",
        )

    def handle(self, *args, **options):
        file_path = options["file_path"]

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"❌ Файл {file_path} не найден."))
            return

        with open(file_path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        phones_to_create = []
        count_total = len(lines)
        count_exists = 0

        for raw_phone in lines:
            # нормализуем номер
            phone = str(raw_phone).strip()
            if not phone.startswith("+"):
                phone = "+7" + phone[1:] if phone.startswith("7") else "+" + phone

            if PhoneBase.objects.filter(phone=phone).exists():
                count_exists += 1
                continue

            phones_to_create.append(
                PhoneBase(
                    phone=phone,
                    name="TEMP",
                    is_blacklisted=False,
                    is_tester=False,
                    is_contact=False,
                )
            )

        if phones_to_create:
            PhoneBase.objects.bulk_create(phones_to_create, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(f"✅ Загружено {len(phones_to_create)} новых номеров"))
        self.stdout.write(self.style.WARNING(f"⚠️ Пропущено (уже в базе): {count_exists}"))
        self.stdout.write(self.style.SUCCESS(f"📱 Всего обработано: {count_total} строк"))
