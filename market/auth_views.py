from rest_framework import generics, permissions
from .serializers import RegisterSerializer


class RegisterView(generics.CreateAPIView):
    """Публичная регистрация пользователей через API."""
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
