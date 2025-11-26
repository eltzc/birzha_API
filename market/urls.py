from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import CategoryViewSet, ServiceViewSet, OrderViewSet, ReviewViewSet, LikeViewSet
from .auth_views import RegisterView

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'services', ServiceViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'reviews', ReviewViewSet)
router.register(r'likes', LikeViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
]
