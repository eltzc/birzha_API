from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Category, Service, Order, Review, Like
from .serializers import (
    CategorySerializer, ServiceSerializer, OrderSerializer,
    ReviewSerializer, LikeSerializer
)


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if hasattr(obj, 'provider'):
            return obj.provider == request.user
        if hasattr(obj, 'customer'):
            return obj.customer == request.user
        return False


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    # Гостям разрешено читать, правки только авторизованным
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all().select_related('provider', 'category')
    serializer_class = ServiceSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'category__name', 'provider__username']
    ordering_fields = ['price', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        # Исполнитель берётся из переданного provider_id или из request.user
        provider = serializer.validated_data.get('provider') or self.request.user
        serializer.save(provider=provider)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().select_related('customer', 'service', 'service__provider')
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        customer = serializer.validated_data.get('customer') or self.request.user
        serializer.save(customer=customer)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my(self, request):
        orders = self.get_queryset().filter(customer=request.user)
        page = self.paginate_queryset(orders)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(orders, many=True)
        return Response(serializer.data)


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all().select_related('user', 'service', 'service__provider')
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['text', 'service__title', 'service__category__name', 'user__username']
    ordering_fields = ['rating', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        user = serializer.validated_data.get('user') or self.request.user
        serializer.save(user=user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        review = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, review=review)
        if created:
            return Response({'detail': 'Лайк добавлен'}, status=status.HTTP_201_CREATED)
        return Response({'detail': 'Уже лайкнуто'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def unlike(self, request, pk=None):
        review = self.get_object()
        deleted, _ = Like.objects.filter(user=request.user, review=review).delete()
        if deleted:
            return Response({'detail': 'Лайк удалён'}, status=status.HTTP_200_OK)
        return Response({'detail': 'Лайка не было'}, status=status.HTTP_200_OK)


class LikeViewSet(viewsets.ModelViewSet):
    queryset = Like.objects.all().select_related('user', 'review', 'review__service')
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        user = serializer.validated_data.get('user') or self.request.user
        serializer.save(user=user)
