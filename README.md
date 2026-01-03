# Habit Tracker API

Бэкенд-часть SPA веб-приложения для трекера привычек.

## Описание

Приложение позволяет пользователям создавать и отслеживать свои привычки. Каждая привычка описывается как конкретное действие, которое можно уложить в одно предложение: "я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]".

## Технологии

- Django 4.2
- Django REST Framework
- PostgreSQL
- Celery + Redis
- JWT Authentication
- Telegram Bot API

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd CW_task_tracker
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # для Linux/Mac
# или
venv\Scripts\activate  # для Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл `.env` на основе `env.example` и заполните необходимые переменные окружения.

5. Примените миграции:
```bash
python manage.py migrate
```

6. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

## Запуск

1. Запустите Redis (для Celery):
```bash
redis-server
```

2. Запустите Celery worker:
```bash
celery -A config worker -l info
```

3. Запустите Celery beat (для периодических задач):
```bash
celery -A config beat -l info
```

4. Запустите Django сервер:
```bash
python manage.py runserver
```

## API Документация

После запуска сервера документация доступна по адресам:
- Swagger UI: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/

## Эндпоинты

### Аутентификация
- `POST /api/users/register/` - Регистрация пользователя
- `POST /api/users/login/` - Авторизация (получение JWT токенов)
- `POST /api/users/token/refresh/` - Обновление токена
- `GET /api/users/profile/` - Профиль текущего пользователя

### Привычки
- `GET /api/habits/` - Список привычек текущего пользователя (с пагинацией)
- `GET /api/habits/public/` - Список публичных привычек
- `POST /api/habits/` - Создание привычки
- `GET /api/habits/{id}/` - Детали привычки
- `PUT /api/habits/{id}/` - Обновление привычки
- `PATCH /api/habits/{id}/` - Частичное обновление привычки
- `DELETE /api/habits/{id}/` - Удаление привычки

## Тестирование

Запуск тестов (Django test runner):
```bash
python manage.py test
```

Или с использованием pytest:
```bash
pytest
```

Проверка покрытия тестами:
```bash
coverage run --source='.' manage.py test
coverage report
coverage html
```

Или с pytest:
```bash
coverage run -m pytest
coverage report
coverage html
```

## Проверка кода

Проверка кода с помощью Flake8:
```bash
flake8 . --exclude=migrations,venv,env
```

## Модели

### User (Пользователь)
Кастомная модель пользователя на основе `AbstractUser`:
- `email` - Email (уникальный)
- `telegram_chat_id` - Telegram Chat ID для отправки уведомлений (опционально)
- Стандартные поля Django User (username, password, и т.д.)

### Habit (Привычка)
- `user` - Пользователь (создатель привычки)
- `place` - Место выполнения
- `time` - Время выполнения
- `action` - Действие
- `is_pleasant` - Признак приятной привычки
- `related_habit` - Связанная привычка
- `periodicity` - Периодичность (в днях, по умолчанию 1, макс. 7)
- `reward` - Вознаграждение
- `execution_time` - Время на выполнение (в секундах, макс. 120)
- `is_public` - Признак публичности

## Валидаторы

1. Нельзя одновременно выбрать связанную привычку и указать вознаграждение
2. Время выполнения должно быть не больше 120 секунд
3. В связанные привычки могут попадать только приятные привычки
4. У приятной привычки не может быть вознаграждения или связанной привычки
5. Периодичность не может быть больше 7 дней (не реже 1 раза в 7 дней)

## Права доступа

- Каждый пользователь имеет доступ только к своим привычкам (CRUD)
- Пользователь может видеть список публичных привычек без возможности редактирования или удаления

## Интеграция с Telegram

Проект поддерживает отправку напоминаний о привычках через Telegram бота.

### Настройка Telegram бота

1. Создайте бота через [@BotFather](https://t.me/BotFather) в Telegram
2. Получите токен бота и добавьте его в `.env`:
   ```
   TELEGRAM_BOT_TOKEN=your-bot-token-here
   ```
3. Получите Chat ID пользователя (можно через [@userinfobot](https://t.me/userinfobot))
4. Укажите Chat ID в профиле пользователя через API или админ-панель

### Автоматические напоминания

Celery проверяет привычки каждую минуту и отправляет напоминания пользователям, у которых:
- Указан `telegram_chat_id` в профиле
- Время выполнения привычки совпадает с текущим временем (с точностью до 5 минут)

#### Настройка периодической задачи

Периодическую задачу можно настроить двумя способами:

1. **Через админ-панель Django** (рекомендуется):
   - Зайдите в админ-панель: http://localhost:8000/admin/
   - Перейдите в раздел "Periodic Tasks" → "Periodic tasks"
   - Создайте новую задачу:
     - Name: "Check and send habit reminders"
     - Task: "habits.tasks.check_and_send_habit_reminders"
     - Interval Schedule: создайте интервал "Every 1 minute"
     - Enabled: ✓

2. **Программно** (через Django shell):
   ```python
   python manage.py shell
   >>> from habits.celery_tasks import setup_habit_reminders
   >>> setup_habit_reminders()
   ```

