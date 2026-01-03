from celery import shared_task
from django.utils import timezone
import requests
from django.conf import settings
from .models import Habit


@shared_task
def send_telegram_notification(habit_id):
    """Отправка уведомления в Telegram о необходимости выполнить привычку."""
    try:
        habit = Habit.objects.get(id=habit_id)
        user = habit.user

        if not user.telegram_chat_id:
            return f"У пользователя {user.username} не указан Telegram Chat ID"

        if not settings.TELEGRAM_BOT_TOKEN:
            return "Не настроен TELEGRAM_BOT_TOKEN"

        message = (
            f"Напоминание о привычке:\n"
            f"Действие: {habit.action}\n"
            f"Место: {habit.place}\n"
            f"Время: {habit.time.strftime('%H:%M')}\n"
            f"Время на выполнение: {habit.execution_time} секунд"
        )

        url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            'chat_id': user.telegram_chat_id,
            'text': message
        }

        response = requests.post(url, json=data)
        response.raise_for_status()
        return f"Уведомление отправлено пользователю {user.username}"

    except Habit.DoesNotExist:
        return f"Привычка с id {habit_id} не найдена"
    except Exception as e:
        return f"Ошибка при отправке уведомления: {str(e)}"


@shared_task
def check_and_send_habit_reminders():
    """Проверка и отправка напоминаний о привычках."""
    now = timezone.now()
    current_time = now.time()
    current_date = now.date()

    # Получаем все активные привычки
    habits = Habit.objects.all()

    for habit in habits:
        # Проверяем, нужно ли отправить напоминание
        habit_time = habit.time
        time_diff = abs(
            (current_time.hour * 60 + current_time.minute) -
            (habit_time.hour * 60 + habit_time.minute)
        )

        # Если разница во времени меньше 5 минут, отправляем напоминание
        if time_diff <= 5:
            # Проверяем периодичность
            # Здесь можно добавить логику проверки последнего выполнения
            # Для упрощения отправляем напоминание, если текущее время совпадает
            send_telegram_notification.delay(habit.id)

    return "Проверка напоминаний завершена"

