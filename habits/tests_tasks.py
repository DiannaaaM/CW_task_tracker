from django.test import TestCase
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock
from .models import Habit
from .tasks import send_telegram_notification, check_and_send_habit_reminders
from datetime import time

User = get_user_model()


class TelegramNotificationTest(TestCase):
    """Тесты для отправки уведомлений в Telegram."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            telegram_chat_id='123456789'
        )
        self.habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Пить воду',
            execution_time=60,
            periodicity=1
        )

    @patch('habits.tasks.requests.post')
    @patch('habits.tasks.settings')
    def test_send_telegram_notification_success(self, mock_settings, mock_post):
        """Тест успешной отправки уведомления."""
        mock_settings.TELEGRAM_BOT_TOKEN = 'test_token'
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = send_telegram_notification(self.habit.id)
        self.assertIn('отправлено', result.lower())
        mock_post.assert_called_once()

    @patch('habits.tasks.settings')
    def test_send_telegram_notification_no_chat_id(self, mock_settings):
        """Тест отправки уведомления без Telegram Chat ID."""
        mock_settings.TELEGRAM_BOT_TOKEN = 'test_token'
        self.user.telegram_chat_id = None
        self.user.save()

        result = send_telegram_notification(self.habit.id)
        self.assertIn('не указан', result.lower())

    @patch('habits.tasks.settings')
    def test_send_telegram_notification_no_token(self, mock_settings):
        """Тест отправки уведомления без токена бота."""
        mock_settings.TELEGRAM_BOT_TOKEN = ''

        result = send_telegram_notification(self.habit.id)
        self.assertIn('не настроен', result.lower())

    def test_send_telegram_notification_habit_not_found(self):
        """Тест отправки уведомления для несуществующей привычки."""
        result = send_telegram_notification(99999)
        self.assertIn('не найдена', result.lower())


class HabitRemindersTest(TestCase):
    """Тесты для проверки и отправки напоминаний."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            telegram_chat_id='123456789'
        )

    @patch('habits.tasks.send_telegram_notification.delay')
    @patch('habits.tasks.timezone.now')
    def test_check_and_send_habit_reminders(self, mock_now, mock_send):
        """Тест проверки и отправки напоминаний."""
        from datetime import datetime, time as time_class
        
        # Устанавливаем текущее время на 9:00
        mock_now.return_value = datetime(2024, 1, 1, 9, 0, 0)
        
        # Создаем привычку на 9:00
        habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time_class(9, 0),
            action='Пить воду',
            execution_time=60,
            periodicity=1
        )

        result = check_and_send_habit_reminders()
        self.assertIn('завершена', result.lower())
        # Проверяем, что задача была вызвана
        self.assertTrue(mock_send.called)

