from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegistrationView,
    CustomTokenObtainPairView,
    UserProfileView,
)

app_name = 'users'

urlpatterns = [
    path('users/register/', UserRegistrationView.as_view(), name='register'),
    path('users/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('users/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('users/profile/', UserProfileView.as_view(), name='profile'),
]

