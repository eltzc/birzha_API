from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Category, Service, Order

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class ServiceSerializer(serializers.ModelSerializer):
    provider = UserSerializer(read_only=True)
    provider_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), write_only=True, source='provider'
    )

    class Meta:
        model = Service
        fields = ['id', 'provider', 'provider_id', 'category', 'title', 'description', 'price', 'created_at']
        read_only_fields = ['id', 'created_at', 'provider']


class OrderSerializer(serializers.ModelSerializer):
    customer = UserSerializer(read_only=True)
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), write_only=True, source='customer'
    )

    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_id', 'service', 'status', 'comment', 'created_at']
        read_only_fields = ['id', 'created_at', 'customer']
