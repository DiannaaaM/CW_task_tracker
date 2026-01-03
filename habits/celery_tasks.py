"""
Настройка периодических задач Celery для отправки напоминаний о привычках.
"""
from celery.schedules import crontab
from django_celery_beat.models import PeriodicTask, IntervalSchedule
from django.utils import timezone


def setup_habit_reminders():
    """
    Настройка периодических задач для проверки и отправки напоминаний.
    Эта функция должна быть вызвана после миграций или при первом запуске.
    """
    # Создаем интервал для проверки каждую минуту
    schedule, created = IntervalSchedule.objects.get_or_create(
        every=1,
        period=IntervalSchedule.MINUTES,
    )

    # Создаем или обновляем периодическую задачу
    task, created = PeriodicTask.objects.get_or_create(
        name='Check and send habit reminders',
        defaults={
            'task': 'habits.tasks.check_and_send_habit_reminders',
            'schedule': schedule,
            'enabled': True,
        }
    )

    if not created:
        task.schedule = schedule
        task.enabled = True
        task.save()

    return task

