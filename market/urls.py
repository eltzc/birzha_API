from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import CategoryViewSet, ServiceViewSet, OrderViewSet

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'services', ServiceViewSet)
router.register(r'orders', OrderViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
