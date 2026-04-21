from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

router = DefaultRouter()
router.register(r'documents', views.DocumentViewSet, basename='document')

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', views.get_profile, name='profile'),
    path('auth/profile/', views.update_profile, name='update_profile'),
    
    # Health check
    path('health/', views.health_check, name='health_check'),
    
    # Document routes (from router)
    path('', include(router.urls)),
]
