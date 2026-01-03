from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.core.exceptions import ValidationError
from .models import Habit
from datetime import time

User = get_user_model()


class HabitModelTest(TestCase):
    """Тесты для модели Habit."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_habit_creation(self):
        """Тест создания привычки."""
        habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Пить воду',
            execution_time=60,
            periodicity=1
        )
        self.assertEqual(habit.user, self.user)
        self.assertEqual(habit.place, 'Дома')
        self.assertEqual(habit.action, 'Пить воду')
        self.assertEqual(habit.periodicity, 1)

    def test_habit_str(self):
        """Тест строкового представления привычки."""
        habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Пить воду',
            execution_time=60
        )
        expected_str = f"Пить воду в {time(9, 0)} в Дома"
        self.assertEqual(str(habit), expected_str)


class HabitValidatorsTest(TestCase):
    """Тесты для валидаторов привычек."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Принять ванну',
            is_pleasant=True,
            execution_time=60,
            periodicity=1
        )

    def test_validate_related_habit_and_reward_together(self):
        """Тест: нельзя одновременно выбрать связанную привычку и указать вознаграждение."""
        habit = Habit(
            user=self.user,
            place='Парк',
            time=time(10, 0),
            action='Прогулка',
            related_habit=self.pleasant_habit,
            reward='Десерт',
            execution_time=120,
            periodicity=1
        )
        with self.assertRaises(ValidationError):
            habit.clean()

    def test_validate_related_habit_must_be_pleasant(self):
        """Тест: в связанные привычки могут попадать только приятные привычки."""
        useful_habit = Habit.objects.create(
            user=self.user,
            place='Парк',
            time=time(10, 0),
            action='Прогулка',
            is_pleasant=False,
            execution_time=120,
            periodicity=1
        )
        habit = Habit(
            user=self.user,
            place='Дома',
            time=time(11, 0),
            action='Чтение',
            related_habit=useful_habit,
            execution_time=60,
            periodicity=1
        )
        with self.assertRaises(ValidationError):
            habit.clean()

    def test_validate_pleasant_habit_no_reward(self):
        """Тест: у приятной привычки не может быть вознаграждения."""
        habit = Habit(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Приятная привычка',
            is_pleasant=True,
            reward='Вознаграждение',
            execution_time=60,
            periodicity=1
        )
        with self.assertRaises(ValidationError):
            habit.clean()

    def test_validate_pleasant_habit_no_related_habit(self):
        """Тест: у приятной привычки не может быть связанной привычки."""
        habit = Habit(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Приятная привычка',
            is_pleasant=True,
            related_habit=self.pleasant_habit,
            execution_time=60,
            periodicity=1
        )
        with self.assertRaises(ValidationError):
            habit.clean()

    def test_validate_periodicity_max_7_days(self):
        """Тест: периодичность не может быть больше 7 дней."""
        habit = Habit(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Привычка',
            periodicity=8,
            execution_time=60
        )
        with self.assertRaises(ValidationError):
            habit.clean()

    def test_valid_habit_with_reward(self):
        """Тест: валидная привычка с вознаграждением."""
        habit = Habit(
            user=self.user,
            place='Парк',
            time=time(10, 0),
            action='Прогулка',
            reward='Десерт',
            execution_time=120,
            periodicity=1
        )
        try:
            habit.clean()
        except ValidationError:
            self.fail("habit.clean() raised ValidationError unexpectedly!")

    def test_valid_habit_with_related_habit(self):
        """Тест: валидная привычка со связанной привычкой."""
        habit = Habit(
            user=self.user,
            place='Парк',
            time=time(10, 0),
            action='Прогулка',
            related_habit=self.pleasant_habit,
            execution_time=120,
            periodicity=1
        )
        try:
            habit.clean()
        except ValidationError:
            self.fail("habit.clean() raised ValidationError unexpectedly!")


class HabitViewSetTest(TestCase):
    """Тесты для ViewSet привычек."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        self.habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(9, 0),
            action='Пить воду',
            execution_time=60,
            periodicity=1
        )
        self.public_habit = Habit.objects.create(
            user=self.other_user,
            place='Парк',
            time=time(10, 0),
            action='Прогулка',
            execution_time=120,
            periodicity=1,
            is_public=True
        )

    def test_list_habits_authenticated(self):
        """Тест получения списка привычек аутентифицированным пользователем."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/habits/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['action'], 'Пить воду')

    def test_list_habits_unauthenticated(self):
        """Тест получения списка привычек неаутентифицированным пользователем."""
        response = self.client.get('/api/habits/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_public_habits(self):
        """Тест получения списка публичных привычек."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/habits/public/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['action'], 'Прогулка')

    def test_create_habit(self):
        """Тест создания привычки."""
        self.client.force_authenticate(user=self.user)
        data = {
            'place': 'Офис',
            'time': '14:00:00',
            'action': 'Разминка',
            'execution_time': 90,
            'periodicity': 1
        }
        response = self.client.post('/api/habits/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['action'], 'Разминка')
        self.assertEqual(Habit.objects.count(), 3)

    def test_create_habit_invalid_execution_time(self):
        """Тест создания привычки с невалидным временем выполнения."""
        self.client.force_authenticate(user=self.user)
        data = {
            'place': 'Офис',
            'time': '14:00:00',
            'action': 'Разминка',
            'execution_time': 150,  # Больше 120 секунд
            'periodicity': 1
        }
        response = self.client.post('/api/habits/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_habit_with_reward_and_related_habit(self):
        """Тест создания привычки с вознаграждением и связанной привычкой одновременно."""
        self.client.force_authenticate(user=self.user)
        pleasant_habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time=time(20, 0),
            action='Принять ванну',
            is_pleasant=True,
            execution_time=60,
            periodicity=1
        )
        data = {
            'place': 'Парк',
            'time': '18:00:00',
            'action': 'Прогулка',
            'related_habit': pleasant_habit.id,
            'reward': 'Десерт',
            'execution_time': 120,
            'periodicity': 1
        }
        response = self.client.post('/api/habits/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_habit_owner(self):
        """Тест получения привычки владельцем."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['action'], 'Пить воду')

    def test_retrieve_habit_other_user(self):
        """Тест получения чужой привычки."""
        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_habit_owner(self):
        """Тест обновления привычки владельцем."""
        self.client.force_authenticate(user=self.user)
        data = {
            'place': 'Офис',
            'time': '14:00:00',
            'action': 'Пить воду (обновлено)',
            'execution_time': 60,
            'periodicity': 1
        }
        response = self.client.put(f'/api/habits/{self.habit.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, 'Пить воду (обновлено)')

    def test_update_habit_other_user(self):
        """Тест обновления чужой привычки."""
        self.client.force_authenticate(user=self.other_user)
        data = {
            'place': 'Офис',
            'time': '14:00:00',
            'action': 'Пить воду (изменено)',
            'execution_time': 60,
            'periodicity': 1
        }
        response = self.client.put(f'/api/habits/{self.habit.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_habit_owner(self):
        """Тест удаления привычки владельцем."""
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 1)

    def test_delete_habit_other_user(self):
        """Тест удаления чужой привычки."""
        self.client.force_authenticate(user=self.other_user)
        response = self.client.delete(f'/api/habits/{self.habit.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_pagination(self):
        """Тест пагинации."""
        self.client.force_authenticate(user=self.user)
        # Создаем еще 5 привычек
        for i in range(5):
            Habit.objects.create(
                user=self.user,
                place=f'Место {i}',
                time=time(9 + i, 0),
                action=f'Действие {i}',
                execution_time=60,
                periodicity=1
            )
        response = self.client.get('/api/habits/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIn('next', response.data)
        self.assertIn('previous', response.data)
        self.assertIn('count', response.data)

