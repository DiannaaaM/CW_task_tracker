from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Право доступа: пользователь может редактировать только свои привычки.
    Публичные привычки доступны только для чтения.
    """
    def has_object_permission(self, request, view, obj):
        # Разрешаем чтение для всех аутентифицированных пользователей
        if request.method in permissions.SAFE_METHODS:
            return True
        # Разрешаем редактирование только владельцу
        return obj.user == request.user


class IsOwner(permissions.BasePermission):
    """Право доступа: пользователь может видеть только свои привычки."""
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user

