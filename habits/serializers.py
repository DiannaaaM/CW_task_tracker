from rest_framework import serializers
from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для привычки."""
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Habit
        fields = (
            'id', 'user', 'place', 'time', 'action', 'is_pleasant',
            'related_habit', 'periodicity', 'reward', 'execution_time', 'is_public'
        )
        read_only_fields = ('id', 'user')

    def validate(self, attrs):
        """Валидация полей привычки."""
        # Получаем все значения для валидации
        validated_data = {}
        
        # Если это обновление, берем существующие значения
        if self.instance:
            for field in Habit._meta.fields:
                if field.name not in ['id', 'user']:
                    validated_data[field.name] = getattr(self.instance, field.name, None)
        
        # Обновляем переданными значениями
        validated_data.update(attrs)
        
        # Устанавливаем пользователя
        if not self.instance:
            validated_data['user'] = self.context['request'].user
        else:
            validated_data['user'] = self.instance.user
        
        # Создаем временный объект для валидации
        habit = Habit(**validated_data)
        
        # Вызываем валидацию модели
        try:
            habit.clean()
        except Exception as e:
            if hasattr(e, 'error_dict'):
                raise serializers.ValidationError(e.error_dict)
            raise serializers.ValidationError(str(e))
        return attrs

    def validate_execution_time(self, value):
        """Валидация времени выполнения."""
        if value > 120:
            raise serializers.ValidationError("Время выполнения должно быть не больше 120 секунд.")
        return value

    def validate_periodicity(self, value):
        """Валидация периодичности."""
        if value > 7:
            raise serializers.ValidationError("Нельзя выполнять привычку реже, чем 1 раз в 7 дней.")
        if value < 1:
            raise serializers.ValidationError("Периодичность должна быть не менее 1 дня.")
        return value

