# 📬 Telegram Messaging System (MTProto + Django)

## 🇷🇺 Описание проекта

Проект представляет собой систему рассылки и приёма сообщений в Telegram, построенную на **Python**, **Django** и **MTProto API**.
Архитектура состоит из трёх основных компонентов:

1. **🌐 Веб-морда (Frontend)**
   Интерфейс администратора для управления рассылками, пользователями и сообщениями.
   Отображает статистику, статус подключения и логи работы MTProto-сервиса.

2. **⚙️ MTProto-сервис**
   Низкоуровневый сервис, напрямую взаимодействующий с Telegram через **MTProto** (через библиотеки вроде `Telethon` или `Pyrogram`).
   Отвечает за:

   * Отправку сообщений пользователям/группам
   * Приём входящих сообщений
   * Обновление статусов доставок
   * Поддержание авторизации клиента Telegram

3. **🧩 Django-бэкенд**
   Центральная часть системы, которая:

   * Управляет MTProto-сервисом (через API или очереди сообщений)
   * Хранит данные пользователей, сообщений и логов
   * Отдаёт данные на веб-интерфейс
   * Обеспечивает REST API для внешнего взаимодействия

---

## ⚙️ Технологии

* **Python 3.10+**
* **Django 5.x**
* **Telethon / Pyrogram (MTProto)**
* **PostgreSQL / SQLite**
* **Redis / Celery (по желанию)**
* **Docker / Docker Compose (для деплоя)**
* **HTML / JS / Vue / React (для веб-морды, опционально)**

---

## 🚀 Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/yourusername/telegram-mtproto-django.git
cd telegram-mtproto-django
```

### 2. Установить зависимости

```bash
pip install -r requirements.txt
```

### 3. Настроить переменные окружения

Создайте файл `.env`:

```env
DJANGO_SECRET_KEY=your_secret_key
DATABASE_URL=postgres://user:password@localhost:5432/dbname
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
SESSION_NAME=session_name
```

### 4. Провести миграции

```bash
python manage.py migrate
```

### 5. Запустить сервисы

#### Django backend:

```bash
python manage.py runserver
```

#### MTProto service:

```bash
python mtproto_service.py
```

#### Frontend (если есть отдельный):

```bash
npm install
npm run dev
```

---

## 📡 Архитектура взаимодействия

```
[ Web UI ] ⇄ [ Django Backend / API ] ⇄ [ MTProto Service ] ⇄ [ Telegram ]
```

* Django управляет задачами (запрос на рассылку, получение статистики)
* MTProto-сервис выполняет фактические операции с Telegram
* Web UI отображает состояние и позволяет создавать кампании

---

## 🧠 Возможности

* Массовая рассылка сообщений
* Приём входящих сообщений и ответов
* Поддержка сессий Telegram
* Логи и статистика отправки
* REST API для интеграции с внешними системами

---


## 🧩 Авторизация MTProto

Для первого запуска MTProto-сервиса потребуется ввести код подтверждения, отправленный Telegram на указанный номер.
После этого будет создана сессионная база данных (например, `session_name.session`).

---

## 🧑‍💻 Авторы и лицензия

Автор: Markachev Egor & Krivov Brothers
Лицензия: MIT / Apache 2.0

---

## 🇬🇧 Project Description

This project implements a **Telegram messaging system** based on **Python**, **Django**, and the **MTProto API**.
It allows sending and receiving Telegram messages through an integrated web interface and backend service.

### Components

1. **🌐 Web Interface**
   Admin dashboard for managing campaigns, users, and message logs.

2. **⚙️ MTProto Service**
   Handles all low-level Telegram communications using `Telethon` or `Pyrogram`:

   * Send and receive messages
   * Manage sessions and authentication
   * Report message delivery status

3. **🧩 Django Backend**
   Coordinates communication between the web UI and MTProto service:

   * Stores users, messages, and logs
   * Exposes REST API endpoints
   * Orchestrates task execution

---

### 🧱 Stack

* Python 3.10+
* Django 5.x
* Telethon / Pyrogram
* PostgreSQL / SQLite
* Redis / Celery (optional)
* Docker / Docker Compose
* HTML / JS / Vue / React (optional frontend)

---

### 🚀 Quick Start

```bash
git clone https://github.com/yourusername/telegram-mtproto-django.git
cd telegram-mtproto-django
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
python mtproto_service.py
```

---

### 📡 System Overview

```
[ Web Interface ] ⇄ [ Django Backend / API ] ⇄ [ MTProto Service ] ⇄ [ Telegram ]
```

* Django acts as the central controller
* MTProto handles Telegram message delivery
* Web UI provides user interaction and monitoring

---

### ✉️ Features

* Bulk message delivery
* Two-way communication
* Telegram session management
* Logging and statistics
* API access for external systems

---

### 🧠 Authors & License

Author: Markachev Egor & Krivov Brothers
License: MIT / Apache 2.0