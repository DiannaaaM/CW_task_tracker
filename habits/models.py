from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings


class Habit(models.Model):
    """Модель привычки."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='habits',
        verbose_name='Пользователь'
    )
    place = models.CharField(max_length=200, verbose_name='Место')
    time = models.TimeField(verbose_name='Время')
    action = models.CharField(max_length=500, verbose_name='Действие')
    is_pleasant = models.BooleanField(default=False, verbose_name='Признак приятной привычки')
    related_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='related_habits',
        verbose_name='Связанная привычка'
    )
    periodicity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name='Периодичность (в днях)'
    )
    reward = models.CharField(max_length=300, blank=True, null=True, verbose_name='Вознаграждение')
    execution_time = models.PositiveIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name='Время на выполнение (в секундах)'
    )
    is_public = models.BooleanField(default=False, verbose_name='Признак публичности')

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'
        ordering = ['id']

    def clean(self):
        """Валидация модели перед сохранением."""
        errors = {}

        # Проверка 1: Нельзя одновременно выбрать связанную привычку и указать вознаграждение
        if self.related_habit and self.reward:
            errors['related_habit'] = 'Нельзя одновременно выбрать связанную привычку и указать вознаграждение.'
            errors['reward'] = 'Нельзя одновременно выбрать связанную привычку и указать вознаграждение.'

        # Проверка 2: В связанные привычки могут попадать только приятные привычки
        if self.related_habit and not self.related_habit.is_pleasant:
            errors['related_habit'] = 'В связанные привычки могут попадать только приятные привычки.'

        # Проверка 3: У приятной привычки не может быть вознаграждения или связанной привычки
        if self.is_pleasant:
            if self.reward:
                errors['reward'] = 'У приятной привычки не может быть вознаграждения.'
            if self.related_habit:
                errors['related_habit'] = 'У приятной привычки не может быть связанной привычки.'

        # Проверка 4: Периодичность не может быть больше 7 дней
        if self.periodicity > 7:
            errors['periodicity'] = 'Нельзя выполнять привычку реже, чем 1 раз в 7 дней.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """Переопределение save для вызова clean."""
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.action} в {self.time} в {self.place}"

